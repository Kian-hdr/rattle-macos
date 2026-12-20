#!/usr/bin/env python3
"""Measure the already-proved matched arithmetic kernels strictly sequentially."""
import argparse, hashlib, json, os, random, statistics, subprocess, time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--baseline-proof',type=Path,required=True)
p.add_argument('--candidate-proof',type=Path,required=True)
p.add_argument('--regalloc-proof',type=Path)
p.add_argument('--rust-reference',type=Path,help='Same-source Rust executable for the reference kernel')
p.add_argument('--rust-optimized',type=Path,help='Same-source Rust executable for the optimized kernel')
p.add_argument('--pressure',action='append',default=[],metavar='NAME=PATH',help='Verified pressure or matched Rust executable')
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
programs={}
stages=[('baseline',a.baseline_proof),('candidate',a.candidate_proof)]
if a.regalloc_proof:
 stages.insert(1,('regalloc',a.regalloc_proof))
for source,folder in stages:
 for kind in ('reference','optimized'):
  programs[source+'_'+kind]=folder/kind/'build/kernel'
programs['rust_optimized_same_source']=a.rust_optimized or a.baseline_proof/'optimized/kernel-rust'
if a.rust_reference:
 programs['rust_reference_same_source']=a.rust_reference
for item in a.pressure:
 name, path=item.split('=',1)
 programs['pressure_'+name]=Path(path)
records=[]
for rep in range(5):
 order=list(programs);random.Random(86310+rep).shuffle(order)
 for name in order:
  binary=programs[name];start=time.perf_counter();proc=subprocess.Popen([str(binary)]);_,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
  r={'program':name,'repetition':rep,'exit_code':proc.returncode,'wall_seconds':time.perf_counter()-start,'cpu_seconds':usage.ru_utime+usage.ru_stime,'rss_mib':usage.ru_maxrss/1048576};records.append(r);print(json.dumps(r),flush=True);assert proc.returncode==0
(a.output/'records.json').write_text(json.dumps(records,indent=2)+'\n')
summary={}
for name,binary in programs.items():
 rows=[r for r in records if r['program']==name]
 summary[name]={'median_cpu_s':statistics.median(r['cpu_seconds'] for r in rows),'median_wall_s':statistics.median(r['wall_seconds'] for r in rows),'median_rss_mib':statistics.median(r['rss_mib'] for r in rows),'sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'executable_bytes':binary.stat().st_size,'valid':sum(r['exit_code']==0 for r in rows)}
(a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
