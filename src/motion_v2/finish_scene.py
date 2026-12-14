"""Apply the verified, identical per-frame keys to a pristine copy of Northbound.blend."""
import sys,bpy as b,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sys.path.insert(0,str(P))
from tracks import load_take,curves
import denim
S=b.context.scene;D=b.data
source=ROOT/'Northbound.blend'
assert Path(D.filepath).resolve()==source.resolve()
assert S.frame_end==7062 and len(S.timeline_markers)==88
assert len(D.sounds)==1 and D.sounds['Road.flac'].packed_file
assert all(i.packed_file for i in D.images if i.source=='FILE')
assert not D.libraries
target=ROOT/'Northbound-v2.blend'
assert not target.exists()
original=S.frame_current
denim.prepare()
for n in (14,18,45):
 file=P/'cache'/f'{n}.keys.gz'
 load_take(file)
 S['Motion '+str(n)]=hashlib.sha256(file.read_bytes()).hexdigest()
for who,performance in [('Ren','Casual_Walk, Meshy 30'),('Mio','Walking_Woman, Meshy 1')]:
 denim.select(who)['Source motion']=performance+' via fal.ai | pier takes 18 and 45'
S['Motion revision']='V2 • independent walking performances and smoothed steering'
S.render.filepath='//frames/North_'
for f in (1095,1138,1361,1362,1447,1448,3440,3441,3530,3531):
 S.frame_set(f)
 active=1362<=f<=1447 or 3441<=f<=3530
 for who in ('Ren','Mio'):
  assert D.objects[who].hide_render==active and denim.select(who).hide_render!=active
  assert D.objects[who].hide_viewport==active and denim.select(who).hide_viewport!=active
  old=D.objects[who].data.shape_keys.key_blocks
  new=denim.select(who).data.shape_keys.key_blocks
  assert all(abs(o.value-n.value)<.0001 for o,n in zip(old,new))
S.frame_set(original)
b.context.preferences.filepaths.save_version=0
assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
print('SAVED',target,target.stat().st_size,flush=True)
