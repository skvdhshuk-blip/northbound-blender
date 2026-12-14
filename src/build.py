"""Run in Blender 5.2. All movement is baked to editable, native F-curves."""
from pathlib import Path
import os,sys,time
import bpy as b
b.ops.wm.read_factory_settings(use_empty=True)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from film import *
from timeline import manifest,COUNT
def add_take(stage,shot):
 n=shot.num;fps=24
 # One guard sample on either side extends each take through the shutter interval.
 # Key rig movements every three frames. Fast focus pulls, hand motions and blinks get extra samples.
 # Keep skin and small props in contact when the hand turns between poses.
 if n in {12,13,19,22,24,25,26,30,40,41,42,51,53,70,72,84}:step=1
 elif n in {4,7,18,27,36,45,54,56,57,61,62,67,68,71,73,74,78,79}:step=2
 else:step=3
 first=shot.start-.285;last=shot.end+.285
 samples={first,last}
 for f in range(shot.start,shot.end+1):
  t=secs(f)
  if (f-shot.start)%step==0 or f==shot.end or max(blink(t,.473),blink(t,2.071))>.02:samples.add(f)
 for f in sorted(samples):
  k=(f==first or f==last or (n in (20,80,84) and (f-shot.start)%6==0))
  stage.at(shot,f,True,k)
 S.timeline_markers.new(f'{n:02}  {shot.name}',frame=shot.start)
def linear():
 code=b.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 for ac in D.actions:
  for layer in ac.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      keys=curve.keyframe_points
      if len(keys):
       keys.foreach_set('interpolation',np.full(len(keys),code,dtype='i'))
       curve.update()
def outlines():
 # Street signs retain their exact outlines even on a workstation without macOS fonts.
 b.ops.object.select_all(action='DESELECT')
 labels=[ob for ob in S.objects if ob.type=='FONT']
 if labels:
  for ob in labels:ob.select_set(True)
  b.context.view_layer.objects.active=labels[0]
  b.ops.object.convert(target='MESH',keep_original=False)
  log('Outlined',len(labels),'street signs and small labels')
def pack():
 for im in D.images:
  if im.source=='FILE' and not im.packed_file and im.filepath:
   if Path(b.path.abspath(im.filepath)).is_file():im.pack()
 for snd in D.sounds:
  if snd.filepath and not snd.packed_file:snd.pack()
def audio():
 ed=S.sequence_editor_create()
 foley=ed.strips.new_sound('雨夜与公路 • Ambience',str(ROOT/'music'/'Road.flac'),channel=2,frame_start=1)
 foley.show_waveform=True
 S.render.use_sequencer=False;S.sync_mode='AUDIO_SYNC'
def layout(cam):
 b.ops.object.select_all(action='DESELECT')
 b.context.view_layer.objects.active=cam
 for ws in D.screens:
  for area in ws.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active
    sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
    sp.region_3d.view_camera_zoom=12;sp.clip_end=5500;sp.clip_start=.015
    sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO'
    sp.shading.show_cavity=False;sp.shading.show_shadows=False
def build(path):
 if path.exists():raise FileExistsError(path)
 setup(12,100);S.render.image_settings.quality=98
 S.name='一路向北 | Northbound'
 S.render.filepath='//frames/North_'
 stage=Film()
 cinema();metal()
 start=time.monotonic()
 for sh in shots:
  add_take(stage,sh);log('Baked',sh.num,sh.slug,round(time.monotonic()-start,2))
 log('Built',len(shots),COUNT,len(S.objects))
 from lensfinish import refine
 from filaments import groom
 from contact import bake
 from manus import relaxed,shifting,unlatch
 unlatch(stage.mio.ob,shots[24])
 shifting(stage.ren.ob,(shots[29],shots[71]))
 refine();groom();linear();bake()
 # The passenger rests her left arm on her lap as she takes up the belt.
 seat=shots[25]
 S.frame_set(seat.start)
 bend=relaxed(stage.mio.ob)
 for f,v in [(seat.start-.715,0.),(seat.start-.285,1.),(seat.end+.285,1.),(seat.end+.715,0.)]:
  prop(bend,'value',v,f)
 S.frame_set(54);outlines();layout(stage.cam)
 manifest();audio()
 credits=D.texts.new('CREDITS.md')
 credits.write((ROOT/'CREDITS.md').read_text(encoding='utf-8'))
 credits.use_fake_user=True
 # Drop unused importer materials and their image nodes in the new scene.
 D.orphans_purge(do_recursive=True)
 pack()
 b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True)
 log('Ready',path)
if __name__=='__main__':build(ROOT/'Northbound.blend')
