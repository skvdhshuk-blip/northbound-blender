"""Replace just the keyed samples inside a take, preserving the shutter guards outside it."""
import bpy as b, numpy as np, json, gzip
from pathlib import Path
from mathutils import Vector, Quaternion
from functools import lru_cache

S=b.context.scene
D=b.data
@lru_cache(None)
def curves(name):
 a=D.objects[name].animation_data
 return {(f.data_path,f.array_index): f for l in a.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==a.action_slot_handle for f in bag.fcurves}

def rotation(bone):
 return 'pose.bones["mixamorig:'+bone+'"].rotation_quaternion'

def sample(name,prop,f):
 data=curves(name)
 if prop.endswith('quaternion'):return Quaternion([data[prop,i].evaluate(f) for i in range(4)]).normalized()
 return Vector([data[prop,i].evaluate(f) for i in range(3)])

class Take:
 def __init__(self,start,end):
  self.frames=[start-.285,*range(start,end+1),end+.285]
  self.keys={}
 def add(self,name,prop,value):
  rows=self.keys.setdefault((name,prop),[])
  if prop.endswith("quaternion"):
   q=value.normalized()
   last=Quaternion(rows[-1]) if rows else sample(name,prop,self.frames[0])
   if last.dot(q)<0:q.negate()
   value=q
  rows.append(tuple(value))
 def export(self,filename):
  with gzip.open(str(filename),'wt',compresslevel=5) as file:
   json.dump([self.frames,[(name,prop,values) for (name,prop),values in self.keys.items()]],file,separators=(',',':'))
 def apply(self):
  linear=b.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
  n=0
  for (name,prop),values in self.keys.items():
   assert len(values)==len(self.frames),(name,prop,len(values))
   for i,data in enumerate(np.array(values,dtype='f').T):
    curve=curves(name)[prop,i];points=curve.keyframe_points
    xy=np.empty((len(points),2),dtype='f')
    points.foreach_get('co',xy.ravel())
    lo,hi=np.searchsorted(xy[:,0],[self.frames[0]-.002,self.frames[-1]+.002])
    assert min(abs(xy[lo,0]-self.frames[0]),abs(xy[hi-1,0]-self.frames[-1]))<.001
    merged=np.concatenate((xy[:lo],np.column_stack((self.frames,data)),xy[hi:])).astype('f')
    assert (np.diff(merged[:,0])>.05).all() and np.isfinite(merged).all()
    points.add(len(merged)-len(points))
    points.foreach_set('co',merged.ravel())
    points.foreach_set('interpolation',np.full(len(merged),linear,dtype='i'))
    curve.update();n+=1
  print('REVISED',self.frames[1],self.frames[-2],n,'channels',flush=True)
  S.frame_set(S.frame_current)
def load_take(filename):
 with gzip.open(str(filename),'rt') as file:
  frames,items=json.load(file)
 take=Take(frames[1],frames[-2])
 assert frames==take.frames
 take.keys={(name,prop):values for name,prop,values in items}
 take.apply()
