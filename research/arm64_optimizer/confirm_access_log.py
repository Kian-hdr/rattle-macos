#!/usr/bin/env python3
"""Add three randomized paired access-log runs to an existing benchmark result."""
import argparse, json, random, statistics, sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--benchmark-repo',type=Path,required=True)
p.add_argument('--fixtures',type=Path,required=True)
p.add_argument('--worker-results',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();sys.path.insert(0,str(a.benchmark_repo.resolve()))
from lib import measurement as m
root=a.worker_results.resolve();out=a.output.resolve();out.mkdir(exist_ok=False,parents=True)
source=a.fixtures/'long_run/access_log_long.jsonl';expected=a.fixtures/'long_run/access_log_long.expected.jsonl';m.TIMEOUT_SECONDS=120;rows=[]
for rep in range(3):
 order=['baseline','candidate'];random.Random(86320+rep).shuffle(order)
 for name in order:
  path=out/f'{name}_{rep}.jsonl';m.warm_file(source)
  r=m.run_worker(root/name,source,path,path.with_suffix('.stdout'),path.with_suffix('.stderr'))
  r.update(m.compare_output(path,expected,4096));r.update(program=name,repeat=rep,valid=r.get('exit_code')==0 and r.get('correct') and r.get('resource_accounting_supported'))
  rows.append(r);print(name,rep,r['valid'],r['cpu_seconds'],flush=True)
  (out/'records.json').write_text(json.dumps(rows,indent=2)+'\n')
old=json.loads((root/'records.json').read_text());prev=[r for r in old if r.get('category')=='long' and r.get('workload')=='access_log' and r.get('program') in ('baseline','candidate')];summary={}
for name in ('baseline','candidate'):
 values=[r['cpu_seconds'] for r in rows if r['program']==name and r['valid']]
 combined=values+[r['cpu_seconds'] for r in prev if r['program']==name and r['valid']]
 summary[name]={'new_median_cpu_s':statistics.median(values),'combined_five_median_cpu_s':statistics.median(combined),'new_samples':values,'combined_samples':combined,'valid':len(combined)}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
raise SystemExit(0 if all(r['valid'] for r in rows) else 1)
