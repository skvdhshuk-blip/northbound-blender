"""Common Blender 5.2 construction and lighting helpers. All units are metres."""
import os, math, json, sys, time, random
from pathlib import Path
from math import sin,cos,pi,atan2,sqrt,exp,radians as rad
from mathutils import Vector as V,Matrix as M,Euler,Quaternion as Q
import numpy as np
import bpy as b
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'
D=b.data
S=b.context.scene
I=M.Identity(4)
X=V((1.,0.,0.));Y=V((0.,1.,0.));Z=V((0.,0.,1.))
DOWN=V((0.,0.,-1.))
def vec(r): return V(r)
def mix(a,c,f):return a+(c-a)*f
def clip(x,lo=0.,hi=1.):return max(lo,min(hi,x))
def ease(x):
 x=clip(x);return x*x*(3-2*x)
def ramp(a,c,x):return ease((x-a)/(c-a))
def rgba(c):return (*c,1.) if len(c)==3 else tuple(c)
def log(*a):print('NB',*a,flush=True)
def Rx(a):return M.Rotation(a,4,'X')
def Ry(a):return M.Rotation(a,4,'Y')
def Rz(a):return M.Rotation(a,4,'Z')
def xyz(p,a=(0,0,0)):
 return M.Translation(V(p))@Euler(a).to_matrix().to_4x4()
def motion(o,mat):
 o.location=mat.to_translation()
 q=mat.to_quaternion()
 if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
 if q.dot(o.rotation_quaternion)<0:q.negate()
 o.rotation_quaternion=q
def key(o,*props,f):
 if f is None:return
 for prop in props:o.keyframe_insert(data_path=prop,frame=f)
def place(o,mat,f=None):
 motion(o,mat)
 if f is not None:key(o,'location','rotation_quaternion',f=f)
def prop(o,name,val,f):
 setattr(o,name,val);key(o,name,f=f)
def node(t,typ,x=0,y=0,**kwargs):
 n=t.nodes.new('ShaderNode'+typ);n.location=(x,y)
 for k,v in kwargs.items():setattr(n,k,v)
 return n
def link(t,q,w):
 if isinstance(q,b.types.NodeSocket):t.links.new(q,w)
 else:w.default_value=q
def assign(t,n,**vals):
 for k,v in vals.items():link(t,v,n.inputs[k.replace('_',' ')])
 return n
def socket(t,typ,a,c=None,amount=None,x=-250,y=0):
 n=node(t,typ,x,y)
 for i,v in enumerate((a,c,amount)):
  if v is not None:link(t,v,n.inputs[i])
 return n
def op(t,mode,a,c,lam=None,x=-230,y=0):
 n=socket(t,'Math',a,c,lam,x=x,y=y);n.operation=mode;return n.outputs[0]
def blend(t,fac,a,c,mode='MIX',x=-250,y=60):
 n=socket(t,'MixRGB',fac,a,c,x,y);n.blend_type=mode;return n.outputs[0]
def coords(t,which='Object',obj=None):
 q=node(t,'TexCoord',-1300,0);q.object=obj;return q.outputs[which]
def noise(t,co,scale,detail=3,rough=.62,x=-600,y=-120):
 n=node(t,'TexNoise',x,y);assign(t,n,Vector=co,Scale=scale,Detail=detail,Roughness=rough);return n.outputs[0]
def image_tex(t,p,co=None,normal=False,box=False,x=-540,y=60):
 im=D.images.load(str(p),check_existing=True)
 if normal:im.colorspace_settings.name='Non-Color'
 n=node(t,'TexImage',x,y,image=im)
 if box:n.projection='BOX';n.projection_blend=.25
 if co is not None:link(t,co,n.inputs[0])
 return n
def surface(name,col=(.2,.22,.24),rough=.45,metal=0,glow=0,glowcol=None,**kwargs):
 if name in D.materials:return D.materials[name]
 m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;bs=t.nodes.get('Principled BSDF')
 m.diffuse_color=rgba(col)
 assign(t,bs,Base_Color=rgba(col),Roughness=rough,Metallic=metal,Emission_Color=rgba(glowcol if glowcol!=None else col),Emission_Strength=glow,**kwargs)
 return m
def pbs(m):return m.node_tree.nodes.get('Principled BSDF')
def bump(t,shader,h,d,st=.4):
 n=node(t,'Bump',-280,-230)
 assign(t,n,Height=h,Distance=d,Strength=st)
 link(t,n.outputs[0],shader.inputs['Normal'])
def weather(name,col,rough=.56,metal=.0,scale=11,amount=.62,dist=.0006):
 if name in D.materials:return D.materials[name]
 m=surface(name,col,rough,metal);t=m.node_tree;bs=pbs(m)
 h=noise(t,coords(t),scale,4)
 link(t,blend(t,h,rgba([i*(1-amount) for i in col]),rgba([i*(1+amount) for i in col])),bs.inputs['Base Color'])
 if dist:bump(t,bs,h,dist,.43)
 return m
def pbr(name,src,sz=2.,rough=.52,strength=.41,tint=(.7,.7,.7),axis='BOX',metal=0):
 if name in D.materials:return D.materials[name]
 m=surface(name,tint,rough,metal);t=m.node_tree;bs=pbs(m)
 co=coords(t,'Object' if axis!='UV' else 'UV')
 co=socket(t,'VectorMath',co,(1/sz,)*3,x=-1110).outputs[0];co.node.operation='MULTIPLY'
 al=image_tex(t,A/(src+'_Diffuse.jpg'),co,box=axis=='BOX',x=-830,y=200)
 c=blend(t,1.,al.outputs[0],rgba(tint),'MULTIPLY',x=-390,y=225)
 link(t,c,bs.inputs['Base Color'])
 if strength:
  nm=image_tex(t,A/(src+'_nor_gl.jpg'),co,normal=True,box=axis=='BOX',x=-850,y=-210)
  if axis!='BOX':
   n=node(t,'NormalMap',-245,-370);assign(t,n,Strength=strength,Color=nm.outputs[0]);link(t,n.outputs[0],bs.inputs['Normal'])
  else:
   n=node(t,'SeparateColor',-550,-250);link(t,nm.outputs[0],n.inputs[0]);bump(t,bs,n.outputs[1],.0019,strength)
 return m
def lightfilm(name,tint=(.9,.98,1),fres=.12,rough=.055):
 m=surface(name,(.95,.98,1),rough,1)
 t=m.node_tree; bs=pbs(m)
 tr=node(t,'BsdfTransparent',-60,180);tr.inputs[0].default_value=rgba(tint)
 layer=node(t,'LayerWeight',-580,350);layer.inputs[0].default_value=.4
 fac=op(t,'MULTIPLY_ADD',layer.outputs[0],1-fres,fres)
 mix=socket(t,'MixShader',fac,tr.outputs[0],bs.outputs[0],300,120)
 out=t.nodes.get('Material Output');out.location=(520,0)
 link(t,mix.outputs[0],out.inputs['Surface'])
 m.surface_render_method='DITHERED'
 return m
coll=S.collection
def group(name,parent=None):
 global coll
 coll=D.collections.new(name)
 (parent or S.collection).children.link(coll)
 return coll
def usegroup(c):
 global coll
 coll=c
 return c
def obj(name,data=None,pos=(0,0,0),parent=None,rot=None,collection=None):
 o=D.objects.new(name,data);(collection or coll).objects.link(o)
 if parent is not None:o.parent=parent
 o.location=pos
 if data==None:o.empty_display_size=.125
 if rot!=None:o.rotation_euler=rot
 return o
def clone(o,p,par=None,name=None):
 return obj(name or o.name.split('.')[0],o.data,p,par)
def mesh(name,verts,faces,mat=None,smooth=False,uv=None,indices=None,uvvert=False):
 me=D.meshes.new(name)
 me.from_pydata(verts,[],faces);me.update()
 if mat is not None:
  for m in mat if isinstance(mat,(list,tuple)) else [mat]:me.materials.append(m)
 if indices is not None:me.polygons.foreach_set('material_index',np.array(indices,dtype=np.int32))
 if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
 if uv is not None:
  uv0=me.uv_layers.new(name='UVMap')
  a=np.asarray(uv,dtype=np.float32).reshape(-1,2)
  if uvvert:
   ix=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',ix);a=a[ix]
  uv0.data.foreach_set('uv',np.ascontiguousarray(a.ravel()))
 return me
def geo(name,vs,fs,mat,parent=None,smooth=False,pt=(0,0,0),**kw):
 return obj(name,mesh(name,vs,fs,mat,smooth,**kw),pt,parent)
def bevel(o,size=.012,seg=3):
 if size>0:
  mod=o.modifiers.new('Rolled edges','BEVEL');mod.width=size;mod.segments=seg;mod.harden_normals=True
 return o
def sub(o,l=1):
 mod=o.modifiers.new('Finish','SUBSURF');mod.levels=l;mod.render_levels=l
 return o
CUBE=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,p,whd,mat,parent=None,be=.0,rot=None):
 vs=(CUBE*whd).tolist()
 o=geo(name,vs,FACES,mat,parent,pt=p)
 if rot!=None:o.rotation_euler=rot
 return bevel(o,be)
def circle(n):return [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
def tube(a,c,r,n=12,r1=None):
 v=V(c)-V(a);q=v.to_track_quat('Z','Y'); ring=[q @ V((x,y,0)) for x,y in circle(n)]
 vs=[V(a)+r*w for w in ring]+[V(c)+(r1 if r1!=None else r)*w for w in ring]
 fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))]
 return vs,fs
def rod(name,a,c,r,mat,parent=None,n=16,r1=None,be=0):
 v,f=tube(a,c,r,n,r1)
 o=geo(name,v,f,mat,parent)
 for poly in o.data.polygons[:n]:poly.use_smooth=True
 return bevel(o,be)
def ball(name,p,siz,mat,parent=None,n=20):
 vs=[(0,0,-siz[2])];fs=[]
 for j in range(1,n//2):
  la=pi*j/(n//2)-pi*.5
  vs.extend([(x*cos(la)*siz[0],y*cos(la)*siz[1],sin(la)*siz[2]) for x,y in circle(n)])
 vs.append((0,0,siz[2]));k=len(vs)-1
 for i in range(n):
  j=(i+1)%n;fs.extend([(0,j+1,i+1),(k-n+i,k-n+j,k)])
  for a in range(1,k-n,n):fs.append((a+i,a+j,a+n+j,a+n+i))
 return geo(name,vs,fs,mat,parent,True,p)
def wire(name,pts,r,mat,parent=None,loop=False,bezier=True,res=2):
 cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True;cu.materials.append(mat)
 sp=cu.splines.new('BEZIER' if bezier else 'POLY');sp.use_cyclic_u=loop
 if bezier:
  sp.bezier_points.add(len(pts)-1)
  for cp,p in zip(sp.bezier_points,pts):cp.co=p;cp.handle_left_type=cp.handle_right_type='AUTO'
 else:
  sp.points.add(len(pts)-1)
  for cp,p in zip(sp.points,pts):cp.co=(*p,1)
 return obj(name,cu,parent=parent)
class Batch:
 """Combine static touches by material for fast loading."""
 def __init__(self):
  self.v=[];self.f=[];self.mats=[];self.ids=[]
 def add(self,vs,fs,mat):
  if mat not in self.mats:self.mats.append(mat)
  base=len(self.v);self.v.extend(vs);self.f.extend(tuple(base+i for i in f) for f in fs);self.ids.extend([self.mats.index(mat)]*len(fs))
 def polygon(self,vs,mat):self.add(vs,[range(len(vs))],mat)
 def box(self,p,size,mat,rot=None):
  v=CUBE*size
  if rot is not None:
   if isinstance(rot,(float,int,np.floating)):rot=Rz(rot).to_3x3()
   v=v@np.array(rot).T
  self.add((v+p).tolist(),FACES,mat)
 def rod(self,a,c,r,mat,n=8,r1=None):
  vs,fs=tube(a,c,r,n,r1);self.add(vs,fs,mat)
 def finish(self,label,par=None,pos=(0,0,0),be=0,smooth=False):
  if not self.f:return None
  o=geo(label,self.v,self.f,self.mats,par,smooth,pos,indices=self.ids)
  return bevel(o,be,2)
def lamp(name,typ,p,col,power,size=1,target=None,par=None,shadow=True,angle=65):
 d=D.lights.new(name,typ);d.color=col;d.energy=power;d.use_shadow=shadow
 if typ=='AREA':d.shape='DISK';d.size=size
 if typ in ('POINT','SPOT'):d.shadow_soft_size=size
 if typ=='SPOT':d.spot_size=rad(angle);d.spot_blend=.65
 if typ=='SUN':d.angle=rad(size)
 o=obj(name,d,p,par)
 if target is not None:o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
 return o
def cam_new(name='Lens'):
 d=D.cameras.new(name);o=obj(name,d);S.camera=o
 d.clip_start=.018;d.clip_end=4500;d.sensor_width=36;d.dof.aperture_blades=8
 d.dof.aperture_ratio=1.08
 return o
def lens(o,eye,look,mm=45,fs=5.6,dist=None,roll=0,f=None):
 v=V(look)-V(eye);q=v.to_track_quat('-Z','Y')@Q(Z,roll)
 place(o,M.Translation(eye)@q.to_matrix().to_4x4(),f)
 o.data.lens=mm;o.data.dof.use_dof=True;o.data.dof.focus_distance=max(.05,dist if dist else v.length);o.data.dof.aperture_fstop=fs
 if f!=None:
  key(o.data,'lens',f=f);key(o.data.dof,'focus_distance','aperture_fstop',f=f)
def setup(spp=4,percent=25,denoise=True):
 S.render.engine='CYCLES';S.render.resolution_x=3840;S.render.resolution_y=2160;S.render.resolution_percentage=percent
 S.render.fps=24;S.render.fps_base=1.;S.frame_start=1;S.frame_end=7062
 S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95;S.render.use_persistent_data=True;S.render.film_transparent=False
 S.render.use_motion_blur=True;S.render.motion_blur_shutter=.45
 S.render.motion_blur_position='CENTER'
 S.cycles.samples=spp;S.cycles.use_adaptive_sampling=False;S.cycles.use_denoising=denoise;S.cycles.denoising_use_gpu=True
 S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transmission_bounces=2;S.cycles.transparent_max_bounces=14;S.cycles.volume_bounces=0
 S.cycles.sample_clamp_indirect=4;S.cycles.sample_clamp_direct=70
 S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
 b.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
 b.context.preferences.filepaths.save_version=0
def metal():
 p=b.context.preferences.addons['cycles'].preferences
 p.compute_device_type='METAL';p.refresh_devices();p.metalrt='ON';p.kernel_optimization_level='FULL'
 for d in p.devices:d.use=d.type=='METAL'
 S.cycles.device='GPU'
def render(path):
 S.render.filepath=str(ROOT/path);t=time.perf_counter()
 b.ops.render.render(write_still=True)
 log('Saved',path,round(time.perf_counter()-t,3))
def lettering(name,words,pos,width,mat,parent=None,angle=0.,rot=None,font=None,depth=.00035,stretch=1.):
 namekey='Type '+str(font or 'jp')
 face=D.fonts.get(namekey)
 if face is None:
  filename=next(Path('/System/Library/Fonts').glob('*W6.ttc')) if not font else Path('/System/Library/Fonts')/font
  face=D.fonts.load(str(filename));face.name=namekey
 cu=D.curves.new(name,'FONT');cu.font=face;cu.body=words
 cu.size=width/max(1,sum(1 if ord(c)>255 else (.3 if c==' ' else .581) for c in words))
 cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=depth;cu.resolution_u=4;cu.materials.append(mat)
 o=obj(name,cu,pos,parent,rot or (pi/2,0,angle));o.scale.y=stretch
 return o
def tlocal(root,v):return root @ V(v)
def valkey(socket,value,f):
 socket.default_value=value
 if f is not None:key(socket,'default_value',f=f)

def cinema():
 S.cycles.use_auto_tile=False
 S.cycles.denoising_prefilter='FAST';S.cycles.denoising_quality='BALANCED'
 S.cycles.transparent_max_bounces=8;S.cycles.max_bounces=2
 S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transmission_bounces=2
 S.cycles.light_sampling_threshold=.039;S.cycles.sample_clamp_indirect=3.1
 for m in D.materials:
  if m.node_tree:
   m.cycles.emission_sampling='NONE'
   if pbs(m) and 'woven cotton' in m.name:
    a=pbs(m).inputs['Subsurface Weight']
    for ln in list(a.links):m.node_tree.links.remove(ln)
    a.default_value=0.
