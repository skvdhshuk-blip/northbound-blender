"""Secondary strands for Mio's close-ups follow the surface and the head weights of her Meshy hair."""
import bpy as b
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi
def shape(controls,t):
 # Catmull-Rom on the spherical coordinates of the crown.
 v=np.array([controls[0],*controls,controls[-1]],float)
 u=t*(len(controls)-1);i=np.minimum(u.astype(int),len(controls)-2);p=(u-i)[:,None]
 a,q,r,d=v[i],v[i+1],v[i+2],v[i+3]
 return q+.5*p*((r-a)+p*((2*a-5*q+4*r-d)+p*(3*(q-r)+d-a)))
def smooth(a,count):
 for _ in range(count):
  a[1:-1]=(a[:-2]+2*a[1:-1]+a[2:])*.25
 return a
def groom():
 o=b.data.objects['Mio'];me=o.data
 me.calc_loop_triangles()
 xyz=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
 polys=[j.vertices[:] for j in me.loop_triangles if xyz[j.vertices[0],2]>1.36]
 bvh=BVHTree.FromPolygons(xyz,polys,all_triangles=True)
 hgroup=o.vertex_groups['mixamorig:Head'].index
 w=np.array([next((g.weight for g in v.groups if g.group==hgroup),0.) if v.co.z>1.36 else 0. for v in me.vertices])
 triwt=w[np.array(polys)].mean(1)
 center=np.array([0,.020,1.52])
 rng=np.random.default_rng(7721)
 curves=[];weights=[];radii=[];tones=[];steps=42
 t=np.linspace(0.,1.,steps);arc=np.sin(t*pi)
 def comb(guides,locks,fibres,spread,radius,loft,loose=.14):
  path=shape(guides,t)
  for i in range(locks):
   loc=path+np.array([np.sin(t*2.7+j)*rng.normal(0.,spread*.51) for j in [0.,1.4]]).T+rng.uniform(-spread,spread,2)
   lift=loft*rng.uniform(.61,1.3)
   for _ in range(fibres):
    stray=rng.random()<loose
    angles=loc+rng.normal(0.,.36,(1,2))+np.sin(rng.uniform(2.1,5.2)*t+rng.random()*6.28)[:,None]*rng.normal(0.,1.42 if stray else .29,(1,2))
    a,h=np.radians(angles.T)
    dirs=np.stack((np.sin(a)*np.cos(h),-np.cos(a)*np.cos(h),np.sin(h)),1)
    points=[];ws=[]
    for u in dirs:
     co,no,k,_d=bvh.ray_cast(Vector(center+.196*u),Vector(-u),.203)
     if co is None:break
     points.append(co[:]);ws.append(triwt[k])
    if len(points)!=steps:continue
    depth=smooth(np.linalg.norm(np.array(points)-center,axis=1),14)
    bow=lift*rng.uniform(.8,1.17)+(.0032*rng.uniform(.5,1.56) if stray else 0.)
    depth+=bow*arc**.76-.00148*(1-t)**6-.00031+.00032*np.sin(6.*t+4.89*i)
    if not stray:depth-=.0009*t**12
    curves.append(center+depth[:,None]*dirs)
    weights.append(smooth(np.array(ws),6))
    radii.append(radius*rng.uniform(.71,1.39)*(.36+.64*np.minimum(1,(1.-t)*4))*(.71 if stray else 1.))
    tones.append(rng.choice(4,p=[.27,.53,.155,.045]))
 # Locks frame her brow and tuck behind each ear. The final guide in each group is loose.
 comb([(7,51),(5,38),(3,26),(-2,17),(-11,13),(-17,15)],4,6,1.8,.000069,.0027)
 comb([(6,48),(2,31),(-7,19),(-16,12),(-26,12),(-39,16)],6,6,2.53,.000071,.0025)
 comb([(7,54),(-7,38),(-16,22),(-29,12),(-40,6),(-51,2)],5,9,2.8,.000090,.0017)
 comb([(5,54),(-12,37),(-24,17),(-35,6),(-49,-6),(-62,-10),(-76,-5)],8,7,2.2,.000076,.00245)
 comb([(-11,43),(-29,21),(-43,7),(-57,-4),(-70,-6),(-86,3)],8,10,3.4,.000072,.0026)
 comb([(-33,19),(-46,1),(-55,-9),(-61,-16),(-65,-21)],2,3,1.51,.000059,.0027,.39)
 comb([(16,53),(20,40),(25,27),(32,16),(39,6),(47,-4),(56,-9)],8,9,2.53,.000088,.00195)
 comb([(23,48),(31,32),(38,20),(46,10),(55,1),(67,-4),(79,0)],8,10,3.2,.000091,.0024)
 comb([(41,20),(47,7),(52,-4),(55,-12),(59,-21)],4,3,1.35,.000064,.0026,.41)
 comb([(-9,45),(-27,28),(-42,16),(-57,6),(-70,2),(-81,5),(-93,14)],11,12,3.1,.000079,.0032,.18)
 comb([(-15,39),(-32,22),(-45,10),(-58,1),(-70,-1),(-80,6),(-91,17)],9,8,2.1,.000072,.0041,.18)
 comb([(-14,42),(-28,20),(-42,7),(-53,-2),(-67,-7),(-76,-2),(-83,7)],5,6,2.6,.000067,.0033,.25)
 comb([(19,44),(35,28),(45,16),(58,7),(71,3),(83,8),(92,17)],7,8,3.51,.000068,.0031,.18)
 for k in [-1,1]:
  comb([(12,64),(31*k,51),(53*k,32),(73*k,16),(96*k,12),(111*k,5),(118*k,-16)],7,10,4.32,.000091,.00144)
  for angle in (110,136,161):
   comb([(75*k,81),(k*(angle-16),69),(k*angle,45),(k*(angle+4),21),(k*(angle+7),-4),(k*(angle+10),-29)],3,6,6.3,.000077,.00169,.24)
 p=np.array(curves);tangent=np.gradient(p,axis=1)
 def normal(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
 u=normal(np.cross(tangent,p-center));v=normal(np.cross(tangent,u))
 a=2*pi*np.arange(3)/3
 points=p[:,:,None,:]+np.array(radii)[:,:,None,None]*(u[:,:,None,:]*np.cos(a)[:,None]+v[:,:,None,:]*np.sin(a)[:,None])
 co=points.reshape(-1,3)
 rings=np.arange(len(co)).reshape(-1,steps,3)
 other=np.roll(rings,-1,axis=2)
 faces=np.stack([rings[:,:-1],other[:,:-1],other[:,1:],rings[:,1:]],-1).reshape(-1,4)
 mesh=b.data.meshes.new('Mio | temple & crown')
 mesh.from_pydata(co.tolist(),[],faces.tolist());mesh.update()
 ob=b.data.objects.new('Mio | fine hair',mesh)
 o.users_collection[0].objects.link(ob);ob.parent=o.parent
 for g,col in enumerate([(.008,.004,.0027),(.017,.0075,.004),(.029,.013,.007),(.049,.023,.012)]):
  mat=b.data.materials.new('Chestnut fibre '+str(g+1))
  mat.use_nodes=True
  bs=mat.node_tree.nodes.get('Principled BSDF')
  bs.inputs['Base Color'].default_value=(*col,1.)
  bs.inputs['Roughness'].default_value=.389
  bs.inputs['Specular IOR Level'].default_value=.291
  mesh.materials.append(mat)
 mesh.polygons.foreach_set('material_index',np.repeat(np.array(tones,'i'),3*(steps-1)))
 mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
 # Share the two skinning influences at the point of attachment.
 g1=ob.vertex_groups.new(name='mixamorig:Head');g2=ob.vertex_groups.new(name='mixamorig:Neck')
 weight=np.repeat(np.round(np.array(weights).ravel()*500).astype(int),3)
 for k in np.unique(weight):
  indices=np.where(weight==k)[0].tolist()
  if k>0:g1.add(indices,k/500,'REPLACE')
  if k<500:g2.add(indices,1.-k/500,'REPLACE')
 mod=ob.modifiers.new('Armature','ARMATURE')
 mod.object=o.parent;mod.use_deform_preserve_volume=True
 ob.shape_key_add(name='Rest');br=ob.shape_key_add(name='Breeze');br.slider_min=-1.
 x,y,z=co.T
 amt=np.exp(-((np.abs(x)-.078)/.023)**2-((z-1.476)/.074)**2)
 br.data.foreach_set('co',(co+amt[:,None]*np.array([.004,.0065,.003])).astype('f').ravel())
 source=me.shape_keys.animation_data.action.copy()
 for layer in source.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in list(bag.fcurves):
     if fc.data_path!='key_blocks["Breeze"].value':bag.fcurves.remove(fc)
 a=mesh.shape_keys.animation_data_create();a.action=source;a.action_slot=source.slots[0]
 # Use the secondary layer for close and medium views. Switch only outside the shutter.
 for start,end in [(1031,1218),(1448,1545),(1716,1824),(1972,2162),(2575,2629),(3634,3787),(3877,4037),(4322,4383),(4744,4834),(5068,5131),(5887,5949)]:
  for f,hide in [(start-.69,True),(start-.31,False),(end+.31,False),(end+.69,True)]:
   ob.hide_render=hide;ob.keyframe_insert(data_path='hide_render',frame=f)
 print('STRANDS',len(curves),'QUADS',len(mesh.polygons),flush=True)
 return ob
