#!/usr/bin/env python3
"""Run matched-source optimizer measurements on the prior frozen benchmark inputs."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--baseline-port', type=Path, required=True)
p.add_argument('--candidate-port', type=Path, required=True)
p.add_argument('--regalloc-port', type=Path, help='Independent register-allocation stage')
p.add_argument('--benchmark-repo', type=Path, required=True)
p.add_argument('--fixtures', type=Path, required=True)
p.add_argument('--source', type=Path, required=True)
p.add_argument('--fused-source', type=Path)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--large-reps', type=int, default=3)
p.add_argument('--long-reps', type=int, default=2)
a = p.parse_args()
sys.path.insert(0, str(a.benchmark_repo.resolve()))
from lib import measurement as m

out = a.output.resolve()
out.mkdir(parents=True, exist_ok=False)
programs = {}
metadata = []

def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build(name, source, port=None):
    binary = out / name
    env = os.environ.copy()
    if port is None:
        rust_source = out / (name + '.rs')
        raw = source.read_text()
        assert raw.startswith('#![dialect(Rust)]\n')
        rust_source.write_text(raw.replace('#![dialect(Rust)]\n', '', 1))
        cmd = ['rustc', '+1.99.1', '--edition=2024', '-C', 'opt-level=3', '-C', 'codegen-units=1', '-C', 'lto=thin', str(rust_source), '-o', str(binary)]
    else:
        env.update(RATTLE_PORT_ROOT=str(port.resolve()), RATTLE_BIN=str((port/'build/rattle').resolve()))
        cmd = [str(HERE/'build-worker.sh'), str(source.resolve()), str(binary)]
    start = time.perf_counter()
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    (out/(name+'_build.log')).write_text(proc.stdout+proc.stderr)
    record = {'program': name, 'source_sha256': hash_file(source), 'seconds': time.perf_counter()-start, 'exit_code': proc.returncode}
    if proc.returncode == 0:
        record.update(executable_bytes=binary.stat().st_size, sha256=hash_file(binary))
        programs[name]=binary
    metadata.append(record)
    print(json.dumps(record), flush=True)
    proc.check_returncode()

build('baseline', a.source, a.baseline_port)
if a.regalloc_port:
    build('regalloc', a.source, a.regalloc_port)
build('candidate', a.source, a.candidate_port)
build('rust_same_source', a.source)
if a.fused_source:
    build('baseline_fused', a.fused_source, a.baseline_port)
    build('candidate_fused', a.fused_source, a.candidate_port)
(out/'builds.json').write_text(json.dumps(metadata,indent=2)+'\n')

records=[]
for name,binary in programs.items():
    for case in ('validation','formatting','fee_validation','numeric_holdout','deep_holdout'):
        source=a.fixtures/(case+'.jsonl')
        expected=a.fixtures/(case+('.expected.jsonl' if case=='deep_holdout' else '.maintenance.expected.jsonl'))
        if not source.exists() or not expected.exists():
            if case=='deep_holdout':continue
            raise RuntimeError('Missing fixture '+case)
        path=out/f'{name}_{case}.jsonl'
        r=m.run_worker(binary,source,path,path.with_suffix('.stdout'),path.with_suffix('.stderr'))
        c=m.compare_output(path,expected)
        valid=r.get('exit_code')==0 and c['correct']
        records.append({'program':name,'fixture':case,'category':'validation',**r,**c,'valid':valid})
        print(name,case,valid,flush=True)
(out/'validation.json').write_text(json.dumps(records,indent=2)+'\n')
if not all(r['valid'] for r in records):raise RuntimeError('Validation mismatch; stop before performance credit')

man=json.loads((a.benchmark_repo/'data/long_manifest.json').read_text())
for scale,reps in [('large',a.large_reps),('long',a.long_reps)]:
    if not reps:continue
    # Long measurements keep the matched-source compiler comparison and combined candidate.
    names=[n for n in programs if scale=='large' or n in ('baseline','regalloc','candidate','rust_same_source','candidate_fused')]
    rows=[]
    for kind in ('invoice','access_log','telemetry'):
        if scale=='large':rows.append((kind,a.fixtures/(kind+'_large.jsonl'),a.fixtures/(kind+'_large.maintenance.expected.jsonl'),512))
        else:
            d=next(r for r in man if r['kind']==kind)
            rows.append((kind,a.fixtures/'long_run'/(kind+'_long.jsonl'),a.fixtures/'long_run'/(kind+'_long.expected.jsonl'),d['requests']))
    m.TIMEOUT_SECONDS=120 if scale=='long' else 30
    for rep in range(reps):
        schedule=[(name,*row) for name in names for row in rows]
        random.Random(8630+rep).shuffle(schedule)
        for name,kind,source,expected,count in schedule:
            path=out/f'{scale}_{name}_{kind}_{rep}.jsonl';m.warm_file(source)
            r=m.run_worker(programs[name],source,path,path.with_suffix('.stdout'),path.with_suffix('.stderr'))
            r.update(m.compare_output(path,expected,count))
            r.update(program=name,workload=kind,category=scale,repetition=rep,valid=r.get('exit_code')==0 and bool(r.get('correct')) and not r.get('timed_out') and r.get('resource_accounting_supported'))
            records.append(r);print(scale,name,kind,rep,r['valid'],round(r.get('cpu_seconds',0),4),flush=True)
            (out/'records.json').write_text(json.dumps(records,indent=2)+'\n')
summary={}
for scale in ('large','long'):
    summary[scale]={}
    for name in programs:
        per={}
        for kind in ('invoice','access_log','telemetry'):
            vals=[r for r in records if r.get('category')==scale and r.get('program')==name and r.get('workload')==kind]
            good=[r for r in vals if r['valid']]
            if vals:per[kind]={'valid':len(good),'planned':len(vals),'median_cpu_s':statistics.median(r['cpu_seconds'] for r in good) if good else None,'median_rss_mib':statistics.median(r['peak_rss_mib'] for r in good) if good else None}
        if per:summary[scale][name]=per
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary),flush=True)
