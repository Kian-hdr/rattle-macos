#!/usr/bin/env python3
"""Compare the scalar pressure fixture on the baseline, candidate and Rust."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--baseline-port', type=Path, required=True)
parser.add_argument('--candidate-port', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
source = here / 'fixtures/scalar_pressure.rt'
builder = here.parent / 'arm64_optimizer/build-worker.sh'
for name, port in [('baseline', args.baseline_port), ('candidate', args.candidate_port)]:
    env = os.environ.copy()
    env.update(RATTLE_PORT_ROOT=str(port.resolve()), RATTLE_BIN=str((port / 'build/rattle').resolve()))
    result = subprocess.run([str(builder), str(source), str(out / name)], env=env, capture_output=True, text=True)
    (out / (name + '_build.log')).write_text(result.stdout + result.stderr)
    print(name, 'build', result.returncode, flush=True)
    result.check_returncode()
rs = out / 'same_source.rs'
rs.write_text(source.read_text().replace('#[unconfined]\n', ''))
subprocess.run(['rustc', '+1.99.1', '--edition=2024', '-C', 'opt-level=3', str(rs), '-o', str(out / 'rust')], check=True)
rows = []
for seed in [*range(64), 101, 251, 65535, 9999999, 10000018, 10000019]:
    results = {}
    for name in ('baseline', 'candidate', 'rust'):
        run = subprocess.run([str(out / name), str(seed)], capture_output=True, text=True, timeout=15)
        results[name] = {'code': run.returncode, 'stdout': run.stdout.strip(), 'stderr': run.stderr.strip()}
    ok = all(result['code'] == 0 for result in results.values()) and len({result['stdout'] for result in results.values()}) == 1
    rows.append({'seed': seed, 'values': results, 'ok': ok})
    if not ok:
        print('mismatch', json.dumps(rows[-1]), flush=True)
(out / 'results.json').write_text(json.dumps(rows, indent=2) + '\n')
for name in ('baseline', 'candidate', 'rust'):
    print(name, hashlib.sha256((out / name).read_bytes()).hexdigest(), flush=True)
print(sum(row['ok'] for row in rows), '/', len(rows), 'matching cases', flush=True)
raise SystemExit(0 if all(row['ok'] for row in rows) else 1)
