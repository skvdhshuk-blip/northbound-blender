"""Run a finite render, reloading the project if Metal's allocated memory grows."""
from pathlib import Path
import subprocess
from timeline import COUNT
root=Path(__file__).resolve().parents[1]
cmd=['blender','-b','--factory-startup','-t','11','Northbound-v2.blend','--python-exit-code','1','-P','src/produce.py']
for _ in range(COUNT):
 resume=False
 with subprocess.Popen(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as process:
  for line in process.stdout:
   print(line,end='',flush=True)
   if line.startswith('NB CHECKPOINT'):resume=True
  if process.wait():raise SystemExit(process.returncode)
 if not resume:break
