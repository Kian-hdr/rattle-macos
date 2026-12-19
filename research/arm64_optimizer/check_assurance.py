#!/usr/bin/env python3
"""Repeat the existing native theorem/verdict and mutation checks with a candidate compiler."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--candidate-port',type=Path,required=True)
p.add_argument('--upstream',type=Path,required=True)
p.add_argument('--authorization-baseline',type=Path,required=True)
p.add_argument('--authorization-maintenance',type=Path,required=True)
p.add_argument('--decimal-proof',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(); port=a.candidate_port.resolve(); out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
records=[]
def run(label,cmd,cwd,expected=0,diagnostic=None):
    start=time.perf_counter();r=subprocess.run([str(x) for x in cmd],cwd=cwd,text=True,capture_output=True,timeout=180)
    log=r.stdout+r.stderr;(out/(label+'.log')).write_text(log)
    ok=r.returncode==expected and (diagnostic is None or diagnostic in log)
    rec={'label':label,'seconds':time.perf_counter()-start,'exit_code':r.returncode,'expected_exit_code':expected,'ok':ok}
    records.append(rec);print(json.dumps(rec),flush=True);return rec

def copy_case(src,name):
    dst=out/name;dst.mkdir()
    for relative in ('src','specs','macos','tests','scripts','model'):
        source=src/relative
        if source.exists():shutil.copytree(source,dst/relative,symlinks=True)
    (dst/'port').symlink_to(port,target_is_directory=True)
    (dst/'upstream').symlink_to(a.upstream.resolve(),target_is_directory=True)
    return dst

for name,source in [('authorization_baseline',a.authorization_baseline),('authorization_maintenance',a.authorization_maintenance)]:
    case=copy_case(source,name)
    run(name+'_proof',[sys.executable,case/'scripts/prove-macos.py'],case,diagnostic='native scenario harness exited 0')
    run(name+'_mutation',[sys.executable,case/'scripts/prove-macos.py','--mutation'],case,expected=1,diagnostic='the goal does not follow')
    run(name+'_model',[case/'scripts/check-model.sh'],case,diagnostic='0 rejected, 0 with holes')

# Existing eight-digit, proof-preserving microbenchmark. Both sources and proof
# terms are retained verbatim; only the local port route in the driver changes.
source=a.decimal_proof.resolve();decimal=out/'decimal_group';decimal.mkdir()
for kind in ('reference','optimized'):
    dst=decimal/kind;dst.mkdir()
    for name in ('main.rt','Lib.antt','Invariants.antt'):
        shutil.copy2(source/kind/name,dst/name)
old=(source/'prove.py').read_text();lines=[]
for line in old.splitlines():
    if line.startswith('port=pathlib.Path('):line=f'port=pathlib.Path({str(port)!r})'
    lines.append(line)
(decimal/'prove.py').write_text('\n'.join(lines)+'\n')
for kind in ('reference','optimized'):
    run('decimal_'+kind+'_proof',[sys.executable,decimal/'prove.py',kind],decimal)
    run('decimal_'+kind+'_native',[decimal/kind/'build/kernel'],decimal)
run('decimal_optimized_mutation',[sys.executable,decimal/'prove.py','optimized','--mutation'],decimal,expected=1,diagnostic='the goal does not follow')
(out/'summary.json').write_text(json.dumps({'records':records,'passed':sum(r['ok'] for r in records),'total':len(records)},indent=2)+'\n')
raise SystemExit(0 if all(r['ok'] for r in records) else 1)
