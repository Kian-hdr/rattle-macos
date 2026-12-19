#!/usr/bin/env python3
"""Differentially exercise native frame, calls, aliases and narrow stores."""
import argparse, json, os, pathlib, subprocess, time
root=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--baseline-port',type=pathlib.Path,required=True);p.add_argument('--candidate-port',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=True);source=root/'fixtures/frame_stress.rt';builder=root/'build-worker.sh'
for name,port in [('baseline',a.baseline_port),('candidate',a.candidate_port)]:
 env=os.environ.copy();env.update(RATTLE_PORT_ROOT=str(port.resolve()),RATTLE_BIN=str((port/'build/rattle').resolve()))
 start=time.perf_counter();p=subprocess.run([str(builder),str(source),str(a.output/name)],env=env,capture_output=True,text=True);(a.output/(name+'_build.log')).write_text(p.stdout+p.stderr);print('build',name,p.returncode,round(time.perf_counter()-start,3),flush=True);p.check_returncode()
rs=a.output/'same_source.rs';rs.write_text(source.read_text().replace('#![dialect(Rust)]\n','',1));subprocess.run(['rustc','+1.99.1','--edition=2024','-C','opt-level=3',str(rs),'-o',str(a.output/'rust')],check=True)
records=[]
for seed in list(range(64))+[101,251,65535,9999999,10000018,10000019]:
 results={}
 for name in ('baseline','candidate','rust'):
  proc=subprocess.run([str(a.output/name),str(seed)],capture_output=True,text=True,timeout=10);results[name]={'exit_code':proc.returncode,'output':proc.stdout.strip(),'stderr':proc.stderr.strip()}
 ok=all(v['exit_code']==0 for v in results.values()) and len({v['output'] for v in results.values()})==1
 records.append({'seed':seed,'ok':ok,'results':results})
 if not ok:print('mismatch',json.dumps(records[-1]),flush=True)
(a.output/'fixture_results.json').write_text(json.dumps(records,indent=2)+'\n');print(f'{sum(x["ok"] for x in records)}/{len(records)} matching cases',flush=True);raise SystemExit(0 if all(x['ok'] for x in records) else 1)
