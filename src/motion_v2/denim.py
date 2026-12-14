"""Surgical corrections for the jeans and shoes on the walking takes."""
import bpy as b,bmesh
from mathutils import Vector as V
from collections import Counter,defaultdict
D=b.data
def divide(mesh,name):
 bm=bmesh.new()
 bm.from_mesh(mesh)
 center=-.00031 if name=='Mio' else .00031
 near=[v for v in bm.verts if abs(v.co.x)<.022 and .06<v.co.z<.37]
 bmesh.ops.remove_doubles(bm,verts=near,dist=.000004)
 faces={f for v in bm.verts if abs(v.co.x)<.021 and .066<v.co.z<.343 for f in v.link_faces}
 edges={e for f in faces for e in f.edges}
 verts={v for f in faces for v in f.verts}
 ops=bmesh.ops.bisect_plane(bm,geom=[*verts,*edges,*faces],dist=.00000015,plane_co=(center,0.,0.),plane_no=(1,0,0))
 ring=[e for e in ops['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
 border={v for e in ring for v in e.verts}
 print('SEAMS',name,len(ring),len(border),Counter(len(e.link_faces) for e in ring),Counter(sum(e in ring for e in v.link_edges) for v in border),flush=True)

 bmesh.ops.split_edges(bm,edges=ring)
 cuts={e for v in bm.verts if .05<v.co.z<.36 and abs(v.co.x-center)<.000002 for e in v.link_edges if e.is_boundary and all(abs(q.co.x-center)<.000002 for q in e.verts)}

 borders=[]
 while cuts:
  todo={cuts.pop()};current=set()
  while todo:
   e=todo.pop()
   current.add(e)
   for v in e.verts:
    for n in v.link_edges:
     if n in cuts:todo.add(n);cuts.remove(n)
  borders.append(list(current))
 print('LOOPS',name,len(borders),[(len(c),round(min(v.co.z for e in c for v in e.verts),4),round(max(v.co.z for e in c for v in e.verts),4)) for c in borders][:13],flush=True)
 return bm,borders,center
def ease(a,z,v):
 d=min(1.,max(0.,(v-a)/(z-a)))
 return d*d*(3.-2.*d)
def close(o,name):
 bm,borders,center=divide(o.data,name)
 assert len(borders)==2
 # Close each trouser separately, with the dark inner seam facing the other leg.
 material=D.materials.new(name+' • inner seam')
 material.use_nodes=True
 bs=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=(.095,.147,.204,1.) if name=='Mio' else (.032,.056,.09,1.)
 bs.inputs['Roughness'].default_value=.79
 o.data.materials.append(material)
 anchored={}
 for loop in borders:
  sign=1 if sum(e.link_faces[0].calc_center_median().x-center for e in loop)>0 else -1
  norm=V((-sign,0,0))
  for e in loop:
   for v in e.verts:anchored[v]=sign
  made=bmesh.ops.triangle_fill(bm,edges=loop,normal=norm,use_beauty=True,use_dissolve=False)['geom']
  for f in made:
   if isinstance(f,bmesh.types.BMFace):
    f.material_index=len(o.data.materials)-1
    f.normal_update()
    if f.normal.dot(norm)<0:f.normal_flip()
    f.smooth=True
  print('INSIDE',name,sign,len(loop),'open',sum(e.is_boundary for e in loop),flush=True)
  assert sum(e.is_boundary for e in loop)==0
 layers=list(bm.verts.layers.shape.values())
 # Preserve the existing shoulder and facial weighting and untouched shape keys.
 w=bm.verts.layers.deform.active
 groups={v.name.split(':')[-1]:v.index for v in o.vertex_groups}
 labels=('UpLeg','Leg','Foot','ToeBase','Toe_End')
 left=[groups['Left'+k] for k in labels]
 right=[groups['Right'+k] for k in labels]
 for v in bm.verts:
  x,y,z=v.co
  if z>.858:continue
  sign=anchored.get(v,1 if x>center else -1)
  own,other=(left,right) if sign==1 else (right,left)
  if .062<z<.32 and abs(x-center)<.023:
   offset=sign*.0027*ease(.023,0.,abs(x-center))*ease(.062,.103,z)*ease(.32,.245,z)
   v.co.x+=offset
   for k in layers:v[k].x+=offset
  weights=v[w]
  if z<.618:
   # Both shoes move as solid soles. Blend into the trouser cuff above the ankle.
   weights.clear()
   cuff=ease(.092,.182,z)
   thigh=ease(.429,.594,z)
   for i,value in zip(own,(thigh*cuff,(1.-thigh)*cuff,1.-cuff)):
    if value>.00001:weights[i]=value
  else:
   transfer=ease(.811,.667,z) if name=='Ren' else ease(.858,.791,z)
   for dst,src in zip(own,other):
    if src not in weights:continue
    d=weights[src]*transfer
    weights[dst]=weights.get(dst,0.)+d
    if transfer>=.99999:del weights[src]
    else:weights[src]-=d
 bm.normal_update()
 bm.to_mesh(o.data);bm.free();o.data.update()
 print('NEW SKIN',name,len(o.data.vertices),len(o.data.shape_keys.key_blocks),flush=True)
def select(name):
 return D.objects.get(name+' • walk') or D.objects[name]
def fit(name):
 src=D.objects[name]
 assert not D.objects.get(name+' • walk')
 dst=src.copy();dst.data=src.data.copy()
 dst.name=name+' • walk';dst.data.name=name+' • walking wardrobe'
 src.users_collection[0].objects.link(dst)
 if src.animation_data and src.animation_data.action:
  dst.animation_data.action=src.animation_data.action.copy()
  if src.animation_data.action_slot:dst.animation_data.action_slot=dst.animation_data.action.slots[src.animation_data.action_slot.identifier]
 close(dst,name)
 for start,end in [(1362,1447),(3441,3530)]:
  for f,active in [(start-.69,False),(start-.31,True),(end+.31,True),(end+.69,False)]:
   for o,hide in ((src,active),(dst,not active)):
    o.hide_render=hide;o.hide_viewport=hide
    for prop in ('hide_render','hide_viewport'):o.keyframe_insert(data_path=prop,frame=f)
def prepare():
 for name in ('Ren','Mio'):fit(name)
 b.context.scene.frame_set(b.context.scene.frame_current)
if __name__=='__main__':
 prepare()
 for f in (1359,1362,1382,1447,1448,3441,3531):
  b.context.scene.frame_set(f)
  print('VIS',f,[(n,D.objects[n].hide_render,select(n).hide_render,select(n).hide_viewport) for n in ['Ren','Mio']])
