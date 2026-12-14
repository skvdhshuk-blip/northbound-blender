"""Rain volumes are meshes in world space. Drops are masked by the physical cabins."""
from stage import *
def pass_through(mat,alpha):
 t=mat.node_tree;bs=pbs(mat)
 tr=node(t,'BsdfTransparent',0,180)
 mix=socket(t,'MixShader',alpha,tr.outputs[0],bs.outputs[0],310,110)
 link(t,mix.outputs[0],t.nodes.get('Material Output').inputs[0]);t.nodes.get('Material Output').location=(541,51)
 mat.cycles.emission_sampling='NONE'
def notinside(t,anchor,offset,radii):
 source=coords(t,'Object',anchor)
 q=socket(t,'VectorMath',source,offset,x=-1080,y=400).outputs[0];q.node.operation='SUBTRACT'
 w=socket(t,'VectorMath',q,tuple(1/r for r in radii),x=-898,y=400).outputs[0];w.node.operation='MULTIPLY'
 s=socket(t,'VectorMath',w,x=-695);s.operation='LENGTH';l=s.outputs['Value']
 return op(t,'GREATER_THAN',l,1.,x=-501,y=300)
def rain_material(a,b,umbrella,roof):
 m=surface('Airborne water',(.252,.314,.386),.103,.47,.445,(.382,.479,.57),Coat_Weight=.73)
 t=m.node_tree
 alpha=node(t,'Value',-1080,701,label='Precipitation');alpha.outputs[0].default_value=.55
 mask=alpha.outputs[0]
 for ref,off,radii in [(a,(0,-.051,.614),(1.18,2.78,1.022)),(b,(0,-.092,.626),(1.19,2.99,1.14)),(umbrella,(0,0,-.14),(.586,.593,.961)),(roof,(0,0,0),(7.68,21.42,4.57))]:
  z=notinside(t,ref,off,radii)
  mask=op(t,'MULTIPLY',z,mask)
 pass_through(m,mask)
 return m,alpha.outputs[0]
def drops(n,sz,mat):
 g=np.random.default_rng(2764)
 xyz=(g.random((n,3))-.5)*sz
 length=g.uniform(.032,.114,(n,1))
 width=g.uniform(.00092,.00252,(n,1))
 a=length*np.array([.144,-.069,-1])
 d=g.uniform(0,pi,(n,1))
 v=width*np.hstack([np.cos(d),np.sin(d),np.zeros_like(d)])
 u=width*np.hstack([-np.sin(d),np.cos(d),np.zeros_like(d)])
 vs=np.stack([xyz-a*.53,xyz-v,xyz+a*.47,xyz+v,xyz-u,xyz+u],axis=1).reshape(-1,3)
 fs=np.tile([[0,1,2,3],[0,4,2,5]],(n,1))+6*np.repeat(np.arange(n),2)[:,None]
 return mesh('Heavy rain • drops',vs.tolist(),fs.tolist(),mat)
def flight():
 # A continuous arc per droplet, with the return half below the road surface.
 # No particle teleports during the shutter interval.
 t=D.node_groups.new('Tyre spray • flight','GeometryNodeTree')
 for direction in ('INPUT','OUTPUT'):
  t.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
 def add(name,x,y):
  n=t.nodes.new(name);n.location=(x,y);return n
 def data(name,kind,y):
  n=add('GeometryNodeInputNamedAttribute',-1150,y);n.data_type=kind
  n.inputs['Name'].default_value=name
  return n.outputs['Attribute']
 geo=add('NodeGroupInput',-125,426)
 clock=add('GeometryNodeInputSceneTime',-1150,382).outputs['Seconds']
 v=data('rate','FLOAT',180);p=data('phase','FLOAT',-45);path=data('throw','FLOAT_VECTOR',-270)
 a=op(t,'MULTIPLY_ADD',clock,v,p,-890,218)
 u=op(t,'COSINE',a,None,x=-635,y=228)
 w=op(t,'SINE',a,None,x=-635,y=-28)
 progress=op(t,'MULTIPLY_ADD',u,-.5,.5,-411,215)
 q=socket(t,'CombineXYZ',progress,progress,w,-174,136)
 delta=socket(t,'VectorMath',q.outputs[0],path,x=45,y=132);delta.operation='MULTIPLY'
 move=add('GeometryNodeSetPosition',272,333)
 link(t,geo.outputs['Geometry'],move.inputs['Geometry']);link(t,delta.outputs[0],move.inputs['Offset'])
 end=add('NodeGroupOutput',515,359);link(t,move.outputs['Geometry'],end.inputs['Geometry'])
 return t
def spray(mesh_parent,mb,rng,flight_path):
 mist=surface('Suspended road mist',(.285,.321,.342),.17,.15,.252,(.264,.33,.404),Coat_Weight=.59)
 if not any(n.type=='MIX_SHADER' for n in mist.node_tree.nodes):pass_through(mist,.365)
 spindrift=[]
 for side in [-1,1]:
  for back in [True,False]:
   n=4280 if back else 3280
   start=V((side*.723,(1.274 if mb else 1.17) if back else (-1.566 if mb else -1.23),.009))
   par=obj('Tread mist',pos=start,parent=mesh_parent)
   # Free-flight duration and lateral fan belong to the droplet, not the emitter.
   u=rng.random(n)
   h=(.017+.464*u**2)*(.57 if not back else 1.)
   vy=rng.uniform(4.9,10.2,n) if back else rng.uniform(3.12,6.7,n)
   duration=np.sqrt(8*h/9.81)
   path=np.column_stack((duration*rng.uniform(.12,1.17,n)*side,duration*vy,h))
   centre=np.column_stack((rng.uniform(-.078,.107,n)*side,rng.uniform(.076,.145,n),np.zeros(n)))
   radius=.00078+.00425*rng.random(n)**2.6
   scale=radius[:,None]*np.column_stack((np.ones(n),rng.uniform(1.05,3.22,n),np.ones(n)))
   unit=np.array([(0,-1,0),(0,0,1),(1,0,0),(0,0,-1),(-1,0,0),(0,1,0)])
   vs=centre[:,None,:]+unit[None,:,:]*scale[:,None,:]
   face=np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)])
   fs=np.tile(face[:,::-1],(n,1))+6*np.repeat(np.arange(n),8)[:,None]
   ob=geo('Spray',vs.reshape(-1,3).tolist(),fs.tolist(),mist,par,True)
   for label,arr in [('throw',path),('rate',pi/duration),('phase',rng.uniform(0,2*pi,n))]:
    attr=ob.data.attributes.new(label,'FLOAT_VECTOR' if arr.ndim==2 else 'FLOAT','POINT')
    attr.data.foreach_set('vector' if arr.ndim==2 else 'value',np.repeat(arr,6,axis=0).astype('f').ravel())
   ob.modifiers.new('Free flight','NODES').node_group=flight_path
   ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
   spindrift.append((par,rng.uniform(0,6.28),back))
 return spindrift
class Rain:
 def __init__(self,a,b,props):
  group('Weather • physical droplets')
  roof=obj('Canopy extent',pos=(13.04,-225,1.183))
  m,self.wet=rain_material(a.base,b.base,props.shade,roof)
  layer=drops(24530,(38.,104.,9.6),m)
  self.cloud=obj('Shower')
  for i in range(-2,8):
   w=obj('Rain layer',layer,pos=(-i*1.3824,i*.6624,i*9.6),parent=self.cloud)
   w.visible_shadow=False;w.visible_diffuse=False;w.visible_glossy=False;w.visible_transmission=True
  r=np.random.default_rng(314);flight_path=flight()
  self.spray=[spray(c.base,k,r,flight_path) for k,c in enumerate([a,b])]
 def update(self,centre,bearing,elapsed,wet,tm,vel,mbvel,f=None):
  strength=wet*ramp(.18,.74,wet)
  loc=V(centre)+Rz(bearing).to_3x3()@V((.884*elapsed,-.425*elapsed,-6.14*elapsed))
  place(self.cloud,xyz(loc,(0,0,bearing)) if strength>.01 else M.Translation((0,0,-182)),f)
  valkey(self.wet,.574*strength,f)
  for p,s in zip(self.spray,[vel,mbvel]):
   e=ramp(3,18,s)*wet
   for root,q,back in p:
    root.scale=((.86+.24*e)*(.96+.04*sin(8*tm+q)),(.61+.53*e)*(.978+.022*cos(7*tm+q)),e*(.93+.07*sin(13*tm+q))) if e>.03 else (.0001,)*3
    root.rotation_euler.z=.037*sin(7*tm+q)
    if f is not None:key(root,'scale','rotation_euler',f=f)
