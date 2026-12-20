#!/usr/bin/env python3
"""Independent verified arithmetic load for register allocation measurements."""
import argparse, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--trial',action='store_true');p.add_argument('--mutation',action='store_true');a=p.parse_args()
port=a.port.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(port/'rattle/bootstrap/macos'));from prove_macos import ensure_checked_logic
compiler=port/'build/rattle';source=root/'main.rt'
if a.mutation:
    source=out/'mutation.rt';code=(root/'main.rt').read_text();code=code.replace('a*31+b*37','a*30+b*37',1);source.write_text(code)
hashes,checked,libraries=ensure_checked_logic(compiler,port/'build/logic-cache',4)
logic=['--checked-logic',str(checked),'--logic-hashes',str(hashes),'--threads','4']
for name,path in libraries:logic+=['--logic',f'{name}={path}']
crate='pressure_bench';theorem=out/'pressure.theorem';cmd=[str(compiler),'theorem','--crate-name',crate,'--output',str(theorem),*logic,'--antt',f'Invariants.antt={root/"Invariants.antt"}']
if (root/'Lib.antt').is_file():cmd+=['--antt',f'Lib.antt={root/"Lib.antt"}']
if a.trial:cmd+=['--trial']
cmd+=['--untracked',str(source)]
try:
    subprocess.run(cmd,cwd=port/'rattle',check=True)
    if not a.trial:
        subprocess.run([str(compiler),'verdict','--crate-name',crate,'--target','arm64-macos','-O3','--output',str(out/'pressure'),*logic,str(theorem)],cwd=port/'rattle',check=True)
except subprocess.CalledProcessError as error:sys.exit(error.returncode)
