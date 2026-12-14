"""Render the packed project using Metal. Completed JPEGs survive a relaunch."""
from pathlib import Path
import os,sys,shutil,time,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import S,D,ROOT,metal,log,render
from timeline import shots,COUNT,FPS
import ctypes as ct
# Bound the lifetime of Metal and compositing scratch buffers to one still.
objc=ct.CDLL('/usr/lib/libobjc.A.dylib')
objc.objc_autoreleasePoolPush.restype=ct.c_void_p
objc.objc_autoreleasePoolPop.argtypes=(ct.c_void_p,)
objc.objc_autoreleasePoolPop.restype=None
libproc=ct.CDLL('/usr/lib/libproc.dylib')
info=(ct.c_uint64*20)()
def expose(f,path):
 pool=objc.objc_autoreleasePoolPush()
 try:
  S.frame_set(f)
  render(path)
 finally:
  objc.objc_autoreleasePoolPop(pool)
 if libproc.proc_pid_rusage(os.getpid(),2,ct.byref(info))==0:
  log('Footprint',round(info[9]/2**20),'MiB')
 if not path.is_file():raise RuntimeError('Render interrupted')

assert S.frame_end==COUNT and S.render.fps==FPS and S.camera
assert len(S.timeline_markers)==len(shots)
assert all(x.packed_file for x in D.sounds)
assert all(x.packed_file for x in D.images if x.source=='FILE')
log('PROJECT',S.name,len(S.objects),len(D.images),len(D.sounds),'frames',COUNT)
S.render.use_sequencer=False
S.render.use_persistent_data=True
S.cycles.use_auto_tile=False
S.render.image_settings.quality=98
selected={int(i) for i in os.environ.get('SHOTS','').split()}
takes=[sh for sh in shots if not selected or sh.num in selected]
if os.environ.get('REVIEW'):
 # Sample both sides of the cuts with the actual shutter and the stored animations.
 metal()
 S.render.resolution_percentage=11
 S.cycles.samples=2
 S.render.image_settings.quality=93
 out=ROOT/'work'/os.environ['REVIEW']
 out.mkdir(parents=True,exist_ok=True)
 for sh in takes:
  for pct in (0,50,100):
   path=out/f'{sh.num:02}_{pct}.jpg'
   if path.is_file():continue
   expose(sh.at(pct*.01),path)
else:
 metal()
 assert S.render.engine=='CYCLES' and S.render.use_motion_blur
 assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(3840,2160,100)
 out=ROOT/'frames';out.mkdir(exist_ok=True)
 start=time.monotonic();done=0;checkpoint=False
 for sh in takes:
  # MetalRT leaves fine dark seams on moving skin. Keep the shutter on.
  bpy.context.preferences.addons['cycles'].preferences.metalrt='OFF' if sh.num in (9,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,29,30,34,40,41,42,44,45,47,50,51,53,55,60,64,65,70,72,76,77,78,79,84,86) else 'ON'
  S.cycles.samples=20 if sh.num in (9,14,15,18,22,26,45,47,50,55,60,76,78,79) else 12
  log('SHOT',sh.num,sh.name,sh.start,sh.end,'spp',S.cycles.samples)
  for f in range(sh.start,sh.end+1):
   path=out/f'North_{f:04}.jpg'
   if path.is_file() and not path.is_symlink() and path.stat().st_size>30000:
    with path.open('rb') as im:
     im.seek(-2,2)
     if im.read(2)==b'\xff\xd9':continue
   if shutil.disk_usage(out).free<6*1024**3:raise OSError('Insufficient space for output and encoding')
   temp=out/f'.{f:04}.tmp.jpg'
   expose(f,temp)
   temp.replace(path);done+=1
   elapsed=time.monotonic()-start
   log('FRAME',f,sh.num,S.cycles.samples,path.stat().st_size,'mean',round(elapsed/done,3),'elapsed',round(elapsed,1),time.strftime('%Y-%m-%d %H:%M:%S'))
   if done>=12 and info[9]>18*1024**3:
    checkpoint=True
    break
  if checkpoint:break
 log('CHECKPOINT' if checkpoint else 'COMPLETE')
