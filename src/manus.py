"""Fit articulated hands to the original Meshy wrists. Construction dimensions in mm."""
import numpy as np
from stage import *
# MCP, fingertip, distance to the next two hinge axes, width and depth at each joint.
FINGERS=[
 ('Index',(663,7,1.8),(740,-1,-.5),36.,58.,(17,14.8,12.7,11.9),(18,14.1,10.7,10.4)),
 ('Middle',(666,24.8,2.7),(751,22,1.),39.,64.,(17.6,15.1,13.2,12.7),(18.7,14.5,11.4,10.9)),
 ('Ring',(663,42,1.6),(743,44,-.5),36.,60.,(16,14.2,12.3,11.8),(18.2,13.6,10.9,10.3)),
 ('Pinky',(655,57.7,-.9),(718,65,-4.),29.,47.,(14.9,12.5,11.1,10.2),(17.1,12,9.7,9.2)),
 ('Thumb',(625,8,-6.8),(686,-26,-14),21.,43.,(27,20.,17.,15.),(27,19.,15.,13.8))]
def basis_of(spec):
 name,o,t,*_=spec
 p=np.array(o,float);v=np.array(t,float)-p;L=np.linalg.norm(v);v/=L
 w=np.cross((0.,-1.,.28) if name=='Thumb' else (0.,0.,1.),v);w/=np.linalg.norm(w)
 return p,np.array([v,w,np.cross(v,w)]),L
def shade(q,a,b):
 t=np.clip((q-a)/(b-a),0,1);return t*t*(3-2*t)
def gauss(x,w):return np.exp(-np.square(x/w))
def arc(a,keys):
 x,y=zip(*keys)
 return np.interp(a,x,y).astype('f')
def smin(x,y,k):
 return np.minimum(x,y)-np.maximum(k-abs(x-y),0.)**2/(4.*k)
def section(u,L,spec):
 name,p,t,a,d,width,depth=spec
 # Rounded joints alternate with narrower phalanges.
 def sweep(b):
  r,g,h,k=b
  return .5*arc(u,[(-15,r*1.33),(0,r),(10,r*.92),(a-6,g*.96),(a,g),(a+7,g*.9),(d-5,h*.94),(d,h),(d+5,k),(L-5,k*.98),(L,k*.92)])
 r=sweep(width);h=sweep(depth)
 taper=1.-.033*gauss(u-a,1.15)-.022*gauss(u-d,1.06)
 return r,h*taper
def field(X,Y,Z):
 x,y,z=np.meshgrid(X,Y,Z,indexing='ij',sparse=True)
 # Taper the dorsal plane over the metacarpals, hollow the centre of the palm.
 cy=arc(x,[(540,40.5),(564,40.1),(582,39.7),(611,37),(636,34),(657,33),(681,28)])
 cz=arc(x,[(540,7.7),(562,7.5),(580,6.4),(606,3),(643,.4),(661,1.6),(682,.5)])
 ry=arc(x,[(540,23.6),(561,23.5),(576,22.5),(585,23.4),(609,28.6),(634,31.8),(655,34.4),(667,34.6),(679,32)])
 rz=arc(x,[(540,19.6),(560,18.3),(579,16.8),(595,17.7),(615,17.4),(641,14.6),(659,13.7),(670,11.4),(686,6)])
 u=(y-cy)/ry
 z0=cz-1.6*u*shade(x,591,647)-2.8*u*u*shade(x,605,655)
 z0=z0+2.1*gauss(x-630,24)*gauss(y-32,16)*shade(z,0,-12)
 power=2.18+1.4*shade(x,579,663)
 end=681.-.0105*(y-20.)**2
 q=abs(u)**power+abs((z-z0)/rz)**power+(np.maximum(x-end+26.,0.)/26.)**power
 surf=(q**(1./power)-1.)*rz
 def pad(xc,yc,zc,rx,ry,rz,n):
  nonlocal surf
  a=(np.sqrt(((x-xc)/rx)**2+((y-yc)/ry)**2+((z-zc)/rz)**2)-1)*rz
  surf=smin(surf,a,n)
 pad(623.,16.,-6.7,34.,17.,13.6,7.)
 pad(637.,4.,-7.5,24.,11.5,12.,5.)
 pad(619.,51.,-4.8,27.,12.6,10.,5.)
 for spec in FINGERS:
  name=spec[0];p,m,L=basis_of(spec)
  a,c,h=(slice(max(0,int((min(t1,t2)-23-start[0])/(start[1]-start[0]))),int((max(t1,t2)+24-start[0])/(start[1]-start[0]))) for t1,t2,start in zip(spec[1],spec[2],(X,Y,Z)))
  dx=x[a]-p[0];dy=y[:,c]-p[1];dz=z[:,:,h]-p[2]
  u,v,w=(np.asarray(dx*i+dy*j+dz*k,dtype='f') for i,j,k in m)
  r,depth=section(u,L,spec)
  # The fingertip pad sits a little below the nail.
  w=w+.46*shade(u,L-20,L-5)
  q=(np.sqrt((v/r)**2+(w/depth)**2+(np.maximum(0,u-L+6.)/6.)**2+(np.maximum(0,-u)/12.)**2)-1.)*depth
  w0=7. if name=='Thumb' else 5.1
  band=.46+(w0-.46)*shade(u,20.,0.)
  s=surf[a,c,h]
  s[:]=smin(s,q,band)
 return surf
def shell(step=.92):
 # Average the intersections in each boundary cell and connect neighbouring cells.
 axes=[np.arange(a,c,step,dtype='f') for a,c in ((543.,762.),(-44.,86.),(-36.,34.))]
 s=field(*axes)
 faces=[];pos=[]
 for axis in range(3):
  x=np.moveaxis(s,axis,0)
  base=np.argwhere((x[:-1]<0)!=(x[1:]<0))
  p=[axis]+[i for i in range(3) if i!=axis]
  q=base[:,np.argsort(p)]
  q=q[(q.min(1)>0)&(q<np.array(s.shape)-1).all(axis=1)]
  v=np.eye(3,dtype=int);i,j=(axis+1)%3,(axis+2)%3
  a=s[tuple(q.T)];z=s[tuple((q+v[axis]).T)]
  t=q+v[axis]*(a/(a-z))[:,None]
  f=q[:,None,:]+np.array([0*v[i],-v[i],-v[i]-v[j],-v[j]])[None,:,:]
  f[a>0]=f[a>0,::-1]
  faces.append(np.ravel_multi_index(f.reshape(-1,3).T,s.shape));pos.append(np.repeat(t,4,axis=0))
 _,mapping=np.unique(np.concatenate(faces),return_inverse=True)
 hits=np.concatenate(pos);w=np.bincount(mapping)
 vv=np.column_stack([ax[0]+step*np.bincount(mapping,weights=t)/w for ax,t in zip(axes,hits.T)])
 ff=mapping.reshape(-1,4)
 return vv,ff
def tailor(q):
 # The wrist stays fixed as the palm tapers and the finger spans shorten.
 p=q.copy();x,y,z=p.T
 t=shade(x,578.,627.)
 x[:]=580.542+(x-580.542)*(.90+.10*(1.-shade(x,580.,620.)))
 y[:]=39.8+(y-39.8)*(1.072-.174*t)
 z[:]=6.5+(z-6.5)*(1.068-.153*t)
 return p
def forearm(ob):
 me=ob.data
 xyz=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',xyz)
 v=xyz.reshape(-1,3)*1000.
 x=abs(v[:,0]);y=v[:,1];z=v[:,2]
 a=arc(x,[(230,0.),(255,.043),(305,.083),(335,.092),(368,.095),(401,.116),(451,.137),(493,.112),(535,.072)])
 y0=arc(x,[(230,40.),(338,38.),(400,37.9),(455,39.),(535,40.6)])
 z0=arc(x,[(230,1310.),(362,1304.4),(404,1305.97),(471,1305.7),(535,1307.1)])
 y+=(y-y0)*a;z+=(z-z0)*a*.94
 me.vertices.foreach_set('co',(v*.001).ravel());me.update()
def points(q,side,male):
 if male:
  x,y,z=q.T
  t=shade(x,565.,623.)
  q=np.column_stack([650.+(x-580.542)*1.088,
                     85.9+(y-40.)*(1.264-.115*t),
                     3.15+z*(1.309-.177*t)])
 else:q=tailor(q)
 return (q*np.array([side,1.,1.])+np.array([0.,0.,1300.]))*.001

def manicure():
 vv=[];ff=[];tone=[]
 for spec,(width,length) in zip(FINGERS,[(9.1,12.5),(9.7,13.1),(8.8,13.3),(7.1,10.8),(12.2,14.)]):
  p,m,L=basis_of(spec)
  def xyz(t,s,layer):
   # A tucked cuticle, slightly arched translucent nail and narrow free edge.
   w=width*.5*(.96+.04*(1.-s*s))
   x=L-length+(length-1.42)*t+1.78*(1.-t)*s*s-1.32*t*s**4
   y=w*s*(.91+.09*sin(t*pi))
   a=x-L+6.
   h=spec[-1][-1]*.48
   z=h*sqrt(max(.2,1.-(.70*s)**2))-.47-max(0,a)**2*.052
   z+=.46+.221*sin(t*pi)-.81*(1.-t)**6-1.21*abs(s)**6-.31*t**4
   z-=layer*.95
   return p+np.array([x,y,z])@m
  start=len(vv);N=14;J=10
  def index(i,j,k):
   return start+(i*(J+1)+j)*2+k
  def edge(i,j,x,y):
   ff.append([index(i,j,0),index(i,j,1),index(x,y,1),index(x,y,0)])
  for i in range(N+1):
   for j in range(J+1):
    for k in (0,1):
     t=i/N;s=2*j/J-1
     vv.append(xyz(t,s,k))
     tone.append(.25 if k else .39+.33*shade(t,.78,.89)+.11*gauss(t,.148))
     if i*j:
      q=[index(i-1,j-1,k),index(i,j-1,k),index(i,j,k),index(i-1,j,k)]
      ff.append(q[::-1] if k else q)
  for i in range(N):
   edge(i,0,i+1,0);edge(i+1,J,i,J)
  for j in range(J):
   edge(N,j,N,j+1);edge(0,j+1,0,j)
 return np.array(vv),np.array(ff),np.array(tone)

def smooth(v,faces):
 # A few short passes reduce sampling facets without blunting the finger tips.
 a=faces.reshape(-1);b=np.roll(faces,1,axis=1).reshape(-1)
 count=np.bincount(a,minlength=len(v)).clip(1)
 for i in range(6):
  q=np.stack([np.bincount(a,weights=w[b],minlength=len(v))/count for w in v.T],axis=1)
  v+=(q-v)*.44*shade(v[:,0:1],544.,557.)
 return v

def dorsum(surface):
 # Extensor tendons broaden into the knuckles on the back of the hand.
 x,y,z=surface.T
 back=shade(z,4.5,12.)*shade(x,548.,565.)
 h=1.28*gauss(x-571.,10.4)*gauss(y-55.,7.1)
 h+=.6*gauss(x-567.,12.)*gauss(y-22.,6.)
 for j,(_,p,_,a,dist,*_) in enumerate(FINGERS[:4]):
  knuckle,at,_=p
  t=shade(x,569.,knuckle)
  delta=y-(29.+5.87*j)*(1.-t)-t*at
  h+=.779*gauss(delta,3.37)*gauss(x-617.,38.)
  h+=2.15*gauss(x-knuckle+4.7,8.13)*gauss(y-at,6.12)
  h-=.47*gauss(x-knuckle+18.,12.5)*gauss(y-at+7.,5.6)
 h+=.38*gauss(y-23.-.135*(x-580.)-1.89*np.sin(.118*x+.9),1.76)*gauss(x-606.,38.)
 h+=.32*gauss(y-54.+.107*(x-583.)-1.93*np.cos(.137*x),1.51)*gauss(x-591.,34.)
 z+=h*back
 return surface

def skinning(v):
 x,y,z=v.T
 strength=shade(x,563,602)
 fields=[];uvals=[]
 for spec in FINGERS:
  p,m,L=basis_of(spec)
  u,a,c=(v-p).dot(m.T).T
  uvals.append(u)
  fields.append(np.exp(-((a/6.1)**2+(c/9.2)**2+(np.minimum(u,0)/7.5)**2)))
 fields=np.array(fields);fields/=np.maximum(fields.sum(axis=0),1e-30)
 table={'ForeArm':1-strength,'Hand':strength.copy()}
 for spec,ratio,u in zip(FINGERS,fields,uvals):
  name,p,t,a,d,*_=spec
  suffix='Hand'+name
  first=shade(u,-12.,10.) if name!='Thumb' else shade(u,-11.,13.)
  mid=shade(u,a-7.6,a+7.6);tip=shade(u,d-6.4,d+6.4)
  table['Hand']-=first*ratio*strength
  for i,value in enumerate((first-mid,mid-tip,tip)):
   table[suffix+str(i+1)]=value*ratio*strength
 return table

def skeleton(arm,male):
 b.ops.object.select_all(action='DESELECT');arm.select_set(True);b.context.view_layer.objects.active=arm
 b.ops.object.mode_set(mode='EDIT')
 bones=arm.data.edit_bones
 # Set both wrist pivots at the mesh crease. The imported rigs are asymmetrical.
 for side,s in (('Right',-1),('Left',1)):
  wrist=V((s*.65,.0859,1.30315)) if male else V((s*.580542,.040786,1.299839))
  root=bones['mixamorig:'+side+'Hand']
  root.head=wrist
  bones['mixamorig:'+side+'ForeArm'].tail=wrist
  for spec in FINGERS:
   p,m,L=basis_of(spec);a,d=spec[3:5]
   chain=points(p+np.array([[0.],[a],[d],[L],[L+5.]])*m[0],s,male)
   parent=root
   for i in range(4):
    name='mixamorig:'+side+'Hand'+spec[0]+str(i+1)
    k=bones.get(name) or bones.new(name)
    k.parent=parent;parent=k
    k.use_connect=False;k.head=chain[i];k.tail=chain[i+1]
 b.ops.object.mode_set(mode='OBJECT')

def join_ring(bm,lower,upper):
 def circle(vs):
  p=np.array([v.co[:] for v in vs])
  yc,zc=(p[:,1:].min(0)+p[:,1:].max(0))*.5
  s=sorted(((atan2((v.co.z-zc)*1.23,v.co.y-yc),v) for v in vs),key=lambda t:t[0])
  return s+[ (s[0][0]+2*pi,s[0][1]) ]
 a=circle(lower);c=circle(upper)
 i=j=0
 while i<len(a)-1 or j<len(c)-1:
  link=[a[i][1],c[j][1]]
  if j==len(c)-1 or i<len(a)-1 and a[i+1][0]<c[j+1][0]:i+=1;link.append(a[i][1])
  else:j+=1;link.append(c[j][1])
  bm.faces.new(link).smooth=True

def graft(arm,ob):
 import bmesh
 male=ob.name=='Ren'
 cut_at=.604 if male else .5375
 if not male:forearm(ob)
 skeleton(arm,male)
 vtx,quads=shell(.84)
 vtx=smooth(vtx,quads)
 if male:vtx=dorsum(vtx)
 n,nf,tone=manicure()
 v=np.concatenate([vtx,n]);f=np.concatenate([quads,nf+len(vtx)])
 table=skinning(v)
 if male:
  for side in ('Left','Right'):
   for k in table:
    name='mixamorig:'+side+k
    if name not in ob.vertex_groups:ob.vertex_groups.new(name=name)
 me=ob.data
 bm=bmesh.new();bm.from_mesh(me)
 for s in [-1.,1.]:
  geom=[v for v in bm.verts if v.co.x*s>cut_at-.0575]
  geom+=list(set(e for v in geom for e in v.link_edges))
  geom+=list(set(g for g in geom if isinstance(g,bmesh.types.BMEdge) for g in g.link_faces))
  bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-8,plane_co=(s*cut_at,0,0),plane_no=(s,0,0),clear_outer=True)
  cut=[v for v in bm.verts if v.co.x*s>cut_at-.0365]
  bmesh.ops.remove_doubles(bm,verts=cut,dist=.000001)
 # Rebuild the inside of the left arm where the umbrella and can force a deep bend.
 if not male:
  ring=[v for v in bm.verts if abs(v.co.x-.3524)<.139]
  bmesh.ops.remove_doubles(bm,verts=ring,dist=.000002)
  edges=[e for e in bm.edges if abs(e.verts[0].co.x+e.verts[1].co.x-.7048)<.238]
  for _ in range(6):
   split=[e for e in edges if e.calc_length()>.00555]
   if not split:break
   more=set()
   for e in sorted(split,key=lambda x:-x.calc_length()):
    faces=[(f,next(v for v in f.verts if v not in e.verts[:])) for f in e.link_faces]
    _,mid=bmesh.utils.edge_split(e,e.verts[0],.5)
    for face,vertex in faces:bmesh.utils.face_split(face,mid,vertex)
    more.update(mid.link_edges)
   edges=more
  flex=ob.vertex_groups.new(name='Left elbow')
  deform=bm.verts.layers.deform.verify()
  upper,lower=[ob.vertex_groups['mixamorig:Left'+k].index for k in ('Arm','ForeArm')]
  for pt in bm.verts:
   x=pt.co.x-.3524
   if abs(x)<.146:
    t=clip((.146-abs(x))/.053)
    pt[deform][flex.index]=t*t*(3-2*t)
   if not -.117<x<.127:continue
   t=clip(.5+x/.126)
   w=t*t*(3-2*t)
   t=clip((x+.117)/.045)
   t=t*t*(3-2*t)
   for key,strength in ((upper,1-w),(lower,w)):
    pt[deform][key]=pt[deform].get(key,0.)*(1-t)+strength*t
  mod=ob.modifiers.new('Skin • deep bend','SMOOTH')
  mod.vertex_group=flex.name;mod.iterations=15;mod.factor=.42
 bm.to_mesh(me);bm.free();me.update()
 bm=bmesh.new();bm.from_mesh(me)
 # Preserve the wrist UV seam and skin weights on the source side of the joint.
 for side,s in (('Right',-1),('Left',1)):
  lo=[v for v in bm.verts if abs(v.co.x*s-cut_at)<.000002]
  temp=D.meshes.new('Anatomy')
  temp.from_pydata(points(v,s,male),[],f if s==1 else f[:,::-1].copy())
  temp.update()
  base=len(bm.verts);start=len(bm.faces);bm.from_mesh(temp);D.meshes.remove(temp)
  bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
  hi=[bm.verts[base+i] for i in range(len(vtx)) if bm.verts[base+i].is_boundary]
  layer=bm.verts.layers.deform.verify()
  for k,values in table.items():
   g=ob.vertex_groups['mixamorig:'+side+k].index
   for i in np.nonzero(values>.0001)[0]:bm.verts[base+int(i)][layer][g]=float(values[i])
  for i in range(start,len(bm.faces)):bm.faces[i].smooth=True
  for i in range(start+len(quads),len(bm.faces)):bm.faces[i].material_index=1
  join_ring(bm,lo,hi)
  assert all(e.is_manifold for v0 in lo+hi for e in v0.link_edges), (ob.name,side)
 bmesh.ops.recalc_face_normals(bm,faces=[p for p in bm.faces if abs(p.verts[0].co.x)>cut_at-.0475])
 nail=surface(ob.name+' • natural nail',(.664,.39,.344),.29,Coat_Weight=.22,Coat_Roughness=.24)
 me.materials.append(nail)
 bm.to_mesh(me);bm.free();me.update()
 # New fingers use the forearm's colour with warmer pads, knuckles and nail beds.
 co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co)
 q=co.reshape(-1,3).copy()*1000;q[:,0]=np.abs(q[:,0]);q[:,2]-=1300.
 x,y,z=q.T
 mask=shade(x,1000*cut_at-40.5,1000*cut_at-1.5)
 if male:
  x[:]=580.542+(x-650.)/1.088
  t=shade(x,565.,623.)
  y[:]=40.+(y-85.9)/(1.264-.115*t)
  z[:]=(z-3.15)/(1.309-.177*t)
 else:
  t=shade(x,578.,623.)
  y[:]=39.8+(y-39.8)/(1.072-.174*t)
  z[:]=6.5+(z-6.5)/(1.068-.153*t)
  x[:]=580.542+(x-580.542)/(.90+.10*(1.-shade(x,580.,616.)))
 blush=.26*gauss(x-632.,54.)*shade(z,-.5,-18.)
 for spec in FINGERS:
  p,m,L=basis_of(spec);a,d=spec[3:5]
  u,t,w=(q-p).dot(m.T).T
  blush+=gauss(t,9.)*(.54*gauss(u-a,6)+.42*gauss(u-d,5)+.74*gauss(u-L+5,9)+.32*gauss(u,9))
 def attr(key,v):
  f=me.attributes.new(key,'FLOAT','POINT');f.data.foreach_set('value',np.asarray(v,'f'))
 if male:
  blush+=.16*gauss(x-664.,8.)+.09*np.sin(.29*x+.18*y)*gauss(x-623.,71.)
  blush+=.125*gauss(x-584.,1.23)*shade(z,-4.,-10.)
  flow=23.+.135*(x-580.)+1.89*np.sin(.118*x+.9)
  veins=gauss(y-flow,2.18)*gauss(x-606.,38.)
  veins+=gauss(y-54.+.107*(x-583.)-1.93*np.cos(.137*x),2.14)*gauss(x-591.,34.)
  attr('capillaries',veins*shade(z,5.,11.))
 attr('wrist',mask);attr('blush',blush)
 values=np.zeros(len(q))
 # Set the colour at each nail row, independently of its material's UVs.
 for hand in (0,1):
  i=len(q)-hand*len(v)
  values[i-len(n):i]=tone
 attr('shell',values)
 nt=nail.node_tree
 attrn=node(nt,'Attribute',-635,650,attribute_name='shell')
 tones=((.423,.21,.135,1),(.742,.487,.37,1)) if male else ((.614,.265,.219,1),(.818,.612,.554,1))
 link(nt,blend(nt,attrn.outputs['Fac'],*tones),pbs(nail).inputs['Base Color'])
def tint(ob):
 m=ob.data.materials[0];t=m.node_tree;bs=pbs(m)
 weight=node(t,'Attribute',-872,1492,attribute_name='wrist').outputs['Fac']
 warm=node(t,'Attribute',-1086,1284,attribute_name='blush').outputs['Fac']
 tones=((.496,.289,.224,1),(.507,.217,.159,1)) if ob.name=='Ren' else ((.583,.389,.316,1),(.591,.26,.213,1))
 color=blend(t,warm,*tones,x=-625,y=1143)
 if ob.name=='Ren':
  veins=node(t,'Attribute',-1024,1742,attribute_name='capillaries').outputs['Fac']
  color=blend(t,veins,color,(.394,.264,.204,1),x=-407,y=1542)
  grain=noise(t,coords(t,'Generated'),182.,3.4)
  speck=blend(t,grain,(.715,.652,.637,1),(1.218,1.283,1.294,1))
  color=blend(t,1.,color,speck,'MULTIPLY',x=-257,y=1589)
 base=bs.inputs['Base Color']
 link(t,blend(t,weight,base.links[0].from_socket,color,x=-249,y=1364),base)
 norm=bs.inputs['Normal']
 if norm.links:
  current=norm.links[0].from_socket
  fine=node(t,'Bump',-218,-392)
  assign(t,fine,Distance=.000089,Strength=.227,Height=noise(t,coords(t,'Generated'),2692,2))
  link(t,blend(t,weight,current,fine.outputs[0],x=-89,y=-479),norm)

def relaxed(ob):
 # Bake a local elbow correction into the original skin. Weld UV splits only
 # in the neighbourhood table so the arm's texture coordinates remain intact.
 me=ob.data
 base=np.empty((len(me.vertices),3),'f')
 me.vertices.foreach_get('co',base.ravel())
 x=base[:,0];d=np.abs(x-np.where(x>0,.3524,-.3705))
 region=d<.110
 _,first,idx=np.unique(base[region].round(6),axis=0,return_index=True,return_inverse=True)
 idx=idx.ravel()
 ids=np.full(len(base),-1,'i');ids[region]=idx
 links=np.empty((len(me.edges),2),'i');me.edges.foreach_get('vertices',links.ravel())
 edges=ids[links];edges=np.unique(np.sort(edges[(edges>=0).all(1)],axis=1),axis=0)
 a,v=np.concatenate([edges,edges[:,::-1]]).T
 degree=np.bincount(a,minlength=len(first)).clip(1)
 weights=shade(d[region][first],.098,.042)*np.where(x[region][first]>0,.387,.086)
 def points():
  b.context.view_layer.update()
  ev=ob.evaluated_get(b.context.evaluated_depsgraph_get())
  q=np.empty_like(base);ev.data.vertices.foreach_get('co',q.ravel())
  return q[region].astype('d')
 initial=points()
 q=np.stack([np.bincount(idx,l)/np.bincount(idx) for l in initial.T],axis=1)
 for _ in range(55):
  avg=np.stack([np.bincount(a,l[v],minlength=len(q))/degree for l in q.T],axis=1)
  q+=(avg-q)*weights[:,None]
 # Map the change back to bind space through the evaluated armature.
 sk=ob.shape_key_add(name='Elbow • hand on lap',from_mix=False);sk.value=1.
 def offset(move):
  src=base.copy();src[region]+=move
  sk.data.foreach_set('co',src.ravel());me.update()
 axes=[]
 for step in np.eye(3)*.01:
  offset(step)
  axes.append((points()-initial)*100.)
 move=np.linalg.solve(np.stack(axes,axis=2),(q[idx]-initial)[:,:,None])
 offset(move[:,:,0])
 return sk

def shifting(ob,shifts):
 # Relax the crease between the index metacarpal and thumb during a shift.
 co=np.empty(len(ob.data.vertices)*3,'f');ob.data.vertices.foreach_get('co',co)
 x,y,z=co.reshape(-1,3).T*1000.
 web=shade(x,661,684)*shade(x,754,736)*shade(z,1294,1311)*shade(y,12,39)*shade(y,96,69)
 group=ob.vertex_groups.new(name='Thumb web')
 for i in np.flatnonzero(web>.0001):group.add([int(i)],float(web[i]),'REPLACE')
 mod=ob.modifiers.new('Skin • shifting','SMOOTH')
 mod.vertex_group=group.name;mod.factor=.76;mod.iterations=34
 for sh in shifts:
  for f,value in [(sh.start-1,False),(sh.start-.285,True),(sh.end+.715,False)]:
   prop(mod,'show_render',value,f)
   prop(mod,'show_viewport',value,f)

def unlatch(ob,shot):
 # Spread the thumb-base crease across the back of the hand during the pull.
 co=np.empty(len(ob.data.vertices)*3,'f');ob.data.vertices.foreach_get('co',co)
 x,y,z=co.reshape(-1,3).T*1000.
 blend=shade(-x,555.,586.)*shade(-x,651.,638.)*shade(z,1294.,1308.)*shade(y,4.,17.)*shade(y,71.,60.)
 group=ob.vertex_groups.new(name='Outside handle • right wrist')
 for i in np.flatnonzero(blend>.0001):group.add([int(i)],float(blend[i]),'REPLACE')
 mod=ob.modifiers.new('Skin • opening','SMOOTH')
 mod.vertex_group=group.name;mod.factor=.74;mod.iterations=56
 for f,value in [(shot.start-1,False),(shot.start-.285,True),(shot.end+.715,False)]:
  prop(mod,'show_render',value,f)
  prop(mod,'show_viewport',value,f)
