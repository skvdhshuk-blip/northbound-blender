"""Set the rolling centres and bake suspension travel against the actual pavement."""
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

def channels(o):
 a=o.animation_data
 for layer in a.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    if bag.slot_handle==a.action_slot_handle:
     yield from bag.fcurves

def hub(k):
 # The imported wheels have small differences in offset and diameter.
 # Fit the tire silhouette in the plane of rotation and recenter rim and tread together.
 radius=.3129 if k.parent.name.startswith('AE86') else .3267 if k.location.y<0 else .3089
 parts=[o for o in k.children_recursive if o.type=='MESH' and o.parent!=k]
 tire=next(o for o in parts if o.data.materials[0].name in ('tire','TireMaterial'))
 p=np.array([v.co[1:] for v in tire.data.vertices])
 t=np.linspace(0,2*np.pi,180,endpoint=False)
 basis=np.column_stack((np.ones(len(t)),np.cos(t),np.sin(t)))
 edge=(p@basis[:,1:].T).max(axis=0)
 r,y,z=np.linalg.lstsq(basis,edge,rcond=None)[0]
 scale=radius/r
 align=Matrix.Diagonal((1.,scale,scale,1.))@Matrix.Translation((0,-y,-z))
 for part in parts:part.data.transform(align)
 return radius

def bake():
 s=bpy.context.scene
 roads=[]
 for o in s.objects:
  if o.type=='MESH' and any(m and m.name=='Asphalt • rain' for m in o.data.materials):
   o.data.calc_loop_triangles()
   roads.append(BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
    [p.vertices[:] for p in o.data.loop_triangles],all_triangles=True))
 assert len(roads)==6
 for name in ('AE86','W123'):
  root=s.objects[name+' | trajectory']
  axles=[(k,k.location.copy(),hub(k)) for k in root.children if k.name.startswith('Knuckle')]
  assert len(axles)==4
  rig={(c.data_path,c.array_index):c for c in channels(root)}
  keys=sorted({k.co.x for k in rig['location',0].keyframe_points}.union(range(1,s.frame_end+1)))
  samples=[[] for _ in axles]
  for f in keys:
   centre=Vector(tuple(rig['location',i].evaluate(f) for i in range(3)))
   rot=Quaternion(tuple(rig['rotation_quaternion',i].evaluate(f) for i in range(4))).normalized()
   up=rot@Vector((0,0,1))
   for i,(k,rest,radius) in enumerate(axles):
    p=centre+rot@rest
    hits=[h for road in roads if (h:=road.ray_cast(p,Vector((0,0,-1)),.55))[0] is not None]
    travel=0.
    if hits:
     point,n,_,_=min(hits,key=lambda h:h[-1])
     if n.z<0:n=-n
     # Allow two millimetres of tire compression at the contact patch.
     travel=(radius-.002-n.dot(p-point))/n.dot(up)
    samples[i].extend((f,rest.z+max(-.055,min(.065,travel))))
  for (k,rest,r),zs in zip(axles,samples):
   k.keyframe_insert(data_path='location',index=2,frame=keys[0])
   c=next(c for c in channels(k) if c.data_path=='location' and c.array_index==2)
   assert len(c.keyframe_points)==1
   c.keyframe_points.add(len(keys)-1)
   c.keyframe_points.foreach_set('co',np.asarray(zs,dtype='f'))
   linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
   c.keyframe_points.foreach_set('interpolation',np.full(len(keys),linear,dtype='i'))
   c.update()
  print('CONTACT',name,len(keys),len(axles),flush=True)
