"""Meshy 7.1 performers. The motion, fine facial controls and hand targets are local."""
from stage import *
from drive import shift
def bindq(v):return v.to_quaternion().normalized()
def inv(q):return q.inverted()
def euler(x=0,y=0,z=0):return Euler((x,y,z)).to_quaternion()
def unit(v):return V(v).normalized()
def aim(a,c):return unit(a).rotation_difference(unit(c))
def basis(a,c):
 z=unit(a);y=unit(z.cross(c));x=y.cross(z)
 return M((x,y,z)).transposed().to_quaternion()
def gauss(a,s):return np.exp(-np.square(a/s))
def portrait(ob,mio):
 me=ob.data;v=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 x,y,z=v.T
 base=1.517 if mio else 1.5981
 mouth=1.4526 if mio else 1.53
 eyex=.0306 if mio else .0318
 if ob.name=='Kei':
  base,mouth,eyex=1.583,1.51,.032
  x=x+.008;y=y+.051
 depth=gauss(y+(.074 if mio else .074),.034)
 jaw=depth*gauss(z-mouth,.032)*gauss(x,.042)
 iris=depth*gauss(abs(x)-eyex,.0152)*gauss(z-base,.0089)
 upper=depth*gauss(abs(x)-eyex,.016)*gauss(z-base-.006,.0077)
 lower=depth*gauss(abs(x)-eyex,.015)*gauss(z-base+.006,.007)
 brow=depth*gauss(abs(x)-eyex+.008,.023)*gauss(z-base-.020,.011)
 cheeks=depth*gauss(abs(x)-.036,.023)*gauss(z-mouth-.023,.024)
 lips=depth*gauss(abs(x)-(.026 if mio else .021),.014)*gauss(z-mouth-.002,.013)
 chin=depth*gauss(x,.044)*gauss(z-mouth+.016,.015)
 hair=gauss(abs(x)-.078,.023)*gauss(z-(base-.041 if mio else base+.067),.074)
 blink=upper*.0099-lower*.0048
 # Align the lip and chin planes of the second Meshy take in profile.
 if mio:
  chinplane=gauss(z-1.425,.0165)*gauss(x,.027)*gauss(y+.067,.031)
  v[:,1]+=-.0041*chinplane+.00165*gauss(z-mouth-.002,.013)*gauss(x,.028)*depth
  me.vertices.foreach_set('co',v.ravel());me.update()
 # Deform the Meshy topology in millimetres relative to its own facial landmarks.
 ob.shape_key_add(name='Rest')
 keys={}
 def morph(name,dx=0,dy=0,dz=0):
  coords=v.copy();coords[:,0]+=dx;coords[:,1]+=dy;coords[:,2]+=dz
  sk=ob.shape_key_add(name=name);sk.data.foreach_set('co',coords.ravel());sk.slider_min=-1
  keys[name]=sk
 morph('Blink',0,-.0016*upper-.00046*lower,-blink)
 morph('Smile',np.sign(x)*.003*lips,.003*lips-.0036*cheeks,(.0023 if mio else .004)*lips+.00196*cheeks+.0013*lower)
 morph('Hurt',-np.sign(x)*.001*brow,-.0009*jaw,-(.0068 if mio else .0049)*lips+.0049*brow+.00095*lower)
 morph('Notice',0,0,.0055*brow+.001*upper-.0005*lower)
 morph('Glance',.0035*iris,0,0)
 morph('Down',0,0,-.0028*iris-.0027*upper)
 morph('Breathe',.0015*np.sign(x)*chin,-.00165*chin,-.0034*chin)
 morph('Breeze',hair*.004, hair*.0065,hair*.003)
 m=me.materials[0];m.name=ob.name+' • woven cotton, hair, skin';t=m.node_tree;bs=pbs(m)
 source=bs.inputs['Base Color'].links[0].from_socket
 # Tone down the baked studio illumination and add a small skin highlight.
 color=blend(t,1.,source,(.739,.695,.684,1),'MULTIPLY',x=-490,y=559)
 link(t,color,bs.inputs['Base Color'])
 assign(t,bs,Specular_IOR_Level=.29)
 attr=me.attributes.new('cornea','FLOAT','POINT')
 attr.data.foreach_set('value',np.asarray(np.minimum(1.,iris*1.39),dtype='f'))
 a=node(t,'Attribute',-661,745,attribute_name='cornea')
 link(t,op(t,'MULTIPLY',a.outputs['Fac'],.41,x=-321,y=705),bs.inputs['Coat Weight'])
 bs.inputs['Coat Roughness'].default_value=.074
 skin=me.attributes.new('complexion','FLOAT','POINT')
 skin.data.foreach_set('value',np.asarray(depth*gauss(x,.075)*gauss(z-base+.038,.083),dtype='f'))
 a=node(t,'Attribute',-688,980,attribute_name='complexion')
 link(t,op(t,'MULTIPLY',a.outputs['Fac'],.085,x=-235,y=895),bs.inputs['Subsurface Weight'])
 bs.inputs['Subsurface Scale'].default_value=.0032
 # Preserve the authored tangent normals under fine grain.
 nm=bs.inputs['Normal'].links
 old=nm[0].from_socket if nm else None
 co=coords(t,'Generated')
 micro=noise(t,co,1876,2.1,.591,x=-587,y=-944)
 detail=node(t,'Bump',-282,-680);assign(t,detail,Distance=.000119,Strength=.454,Height=micro)
 if old:link(t,old,detail.inputs['Normal'])
 link(t,detail.outputs[0],bs.inputs['Normal'])
 return keys,V((-.008,-.125,base)) if ob.name=='Kei' else V((0,-.0705 if mio else -.075,base))
def suit(arm,ob):
 # This suit was returned with extra weighting chains on the driver's left and
 # the back of the head. Share one set of joints across each continuous surface.
 import bmesh
 def alias(i,name):
  source=f'Bone_{i:03}'
  target='mixamorig:'+name
  arm.data.bones[source].name=target
  if source in ob.vertex_groups:ob.vertex_groups[source].name=target
 for side,start in [('Left',13),('Right',19)]:
  for j,part in enumerate(('UpLeg','Leg','Foot','ToeBase')):alias(start-j,side+part)
 bind={23:'Neck',22:'Head',21:'Head',20:'Head',33:'LeftShoulder',32:'LeftArm',31:'LeftForeArm',30:'LeftHand',29:'LeftHand',48:'LeftHand'}
 groups=ob.vertex_groups
 redirect={groups[f'Bone_{i:03}'].index:groups['mixamorig:'+target].index for i,target in bind.items() if f'Bone_{i:03}' in groups}
 bm=bmesh.new();bm.from_mesh(ob.data);weights=bm.verts.layers.deform.active
 for pt in bm.verts:
  w=pt[weights]
  for k in list(w.keys()):
   if k in redirect:
    j=redirect[k];w[j]=w.get(j,0.)+w[k];del w[k]
 bm.to_mesh(ob.data);bm.free();ob.data.update()
 b.context.view_layer.objects.active=arm
 b.ops.object.mode_set(mode='EDIT')
 for i in (52,56,60,76,72):arm.data.edit_bones[f'Bone_{i:03}'].parent=arm.data.edit_bones['mixamorig:LeftHand']
 b.ops.object.mode_set(mode='OBJECT')
 for i,part in [(52,'Thumb'),(56,'Index'),(60,'Middle'),(76,'Ring'),(72,'Pinky')]:
  for j in range(4):alias(i-j,'LeftHand'+part+str(j+1))
# Curl at each of the three joints, spread at the knuckle, and thumb opposition.
CYLINDERS={
 'soda': ((71.987283, -49.025862, 0.253955), (0.598189, 0.322953, 0.354707, 0.735058, 0.398261, 0.392519, 0.728305, 0.364674, 0.374654, 0.575334, 0.252319, 0.325379), (0.201, 0.118, -0.059, -0.261), (-0.006252, 0.211392, -0.46334, 0.0, 0.749779, -0.195157, 0.0, 0.385259, 0.06)),
 'umbrella': ((66.690209, -25.235477, 0.210505), (0.947236, 1.214578, 0.794897, 1.164018, 1.308699, 0.814604, 1.17972, 1.225416, 0.787925, 1.013575, 0.990533, 0.708712), (0.076, 0.028, -0.031, -0.09), (0.304515, 0.174882, -0.526112, 0.0, 0.4479, 0.055615, 0.0, 0.329898, 0.05)),
}
BELT=((0.398672,0.350683,0.185104,0.380200,0.358785,0.196306,0.371185,0.339822,0.201851,0.312885,0.319095,0.216374),(.112,.031,-.047,-.131),(0.344116,0.314,0.114,0.,0.006,0.493,0.,0.196,.035))
def articulate(mode,side,sgn,curl,bone,action,fingers):
 if fingers is not None:
  angles,spread,thumb=fingers
 elif mode in CYLINDERS and sgn>0:
  _,angles,spread,thumb=CYLINDERS[mode]
 elif mode=='belt' and sgn<0:
  angles,spread,thumb=BELT
  thumb=(*thumb[:7],.196-.071*action-.115*action**3,thumb[-1])
 else:
  spread=(.041,.008,-.029,-.094)
  thumb=(.116,.241,-.112,0.,.217,.046,0.,.137,.007)
  angles=tuple(curl*j for j in (.592,.847,.416,.746,.934,.482,.874,1.07,.54,.975,1.21,.61))
 for j,label in enumerate(('Index','Middle','Ring','Pinky','Thumb')):
  for i in range(3):
   a,y,z=thumb[3*i:3*i+3] if j==4 else (0.,angles[3*j+i],spread[j] if i==0 else 0.)
   bone('Hand'+label+str(i+1),euler(a,sgn*y,sgn*z))
class Actor:
 def __init__(self,name='Ren'):
  self.girl=female=name=='Mio';self.name=name
  c=group(name+' • Meshy performance')
  self.root=obj(name+' | position')
  before=set(D.objects)
  b.ops.import_scene.gltf(filepath=str(A/'cast'/(name+'_rig.glb')),import_pack_images=True)
  objects=set(b.context.selected_objects)-before
  for o in objects:
   for old in list(o.users_collection):old.objects.unlink(o)
   c.objects.link(o)
  self.arm=arm=next(o for o in objects if o.type=='ARMATURE')
  self.ob=ob=max((o for o in objects if o.type=='MESH'),key=lambda x:len(x.data.polygons))
  arm.name=name+' • Mixamo';ob.name=name
  if name=='Kei':suit(arm,ob)
  if name in ("Mio","Ren"):
   from manus import graft,tint
   graft(arm,ob)
  self.keys,self.eye=portrait(ob,female)
  if name in ("Mio","Ren"):tint(ob)
  arm.parent=self.root;arm.show_in_front=False;arm.data.display_type='STICK'
  self.bind={k.split(':')[-1]:bindq(bo.matrix_local) for k,bo in arm.data.bones.items()}
  self.loc={k.split(':')[-1]:bo.head_local.copy() for k,bo in arm.data.bones.items()}
  self.bones={k.split(':')[-1]:bo for k,bo in arm.pose.bones.items()}
  self.neck=self.loc['Neck'];self.head=self.loc['Head'];self.pivot=self.loc['Spine']
  self.hip=V((0,.014 if female else .023,.884 if female else .923))
  if name=='Kei':self.hip=V((-.008,-.014,.914))
  arm.location=-self.hip
  self.foot=self.hip.z
  for mod in ob.modifiers:
   if mod.type=='ARMATURE':mod.use_deform_preserve_volume=True
  self.face=I;self.left=V();self.right=V()
  self.belt,self.pull=sash(self.root,female)
  # The new hands and original Meshy body share a single skinned mesh.
 def bone(self,k,r,f):
  bo=self.bones[k];rest=self.bind[k];q=inv(rest)@r@rest
  if bo.rotation_quaternion.dot(q)<0:q.negate()
  bo.rotation_quaternion=q
  if f is not None:key(bo,'rotation_quaternion',f=f)
 def feet(self,t,speed,reverse=False):
  # Keep planted feet in world space throughout the stance phase.
  period=2*pi/5.72;support=.544;stride=period*speed*(-1 if reverse else 1)
  lift=0.;self.targets={}
  for side,delta in [('Left',0.),('Right',.5)]:
   phase=(t/period+delta+(.182 if self.girl else 0.))%1.
   u=clip((phase-support)/(1.-support))
   heel=stride*(phase-.5*support-ease(u))
   h=.11*speed*sin(pi*u)**2
   hip,knee,ankle=[self.loc[side+k] for k in ('UpLeg','Leg','Foot')]
   maxlen=(hip-knee).length+(knee-ankle).length-.0011
   off=ankle+V((0,heel,h))-hip
   lift=max(lift,-off.z-sqrt(max(.02,maxlen**2-off.x**2-off.y**2)))
   self.targets[side]=(hip,knee,ankle,off,u)
  self.drop=lift
  return lift
 def limb(self,side,sgn,back,mode,steer,t,action,walk,f):
  def bone(k,r):self.bone(side+k,r,f)
  def loc(k):return self.loc[side+k]
  seated=mode in ('driver','passenger','belt','look','photo','rest')
  if seated:
   # Right and left heel stops are measured independently from the two footwells.
   if self.saloon:
    stops=((-2.066,-.791,-.29),(-1.986,-.741,-.28)) if self.girl else ((-2.02,-1.349,-.38),(-2.022,-1.345,-.36))
   elif self.girl:
    stops=((-1.88,-.956,-.35),(-1.808,-.935,-.31))
   elif mode=='driver':
    stops=((-1.908,-1.204,-.485),(-1.89,-1.215,-.464))
   else:
    stops=((-1.924,-1.187,-.389),(-1.909,-1.194,-.36))
   a,c,pitch=stops[int(sgn>0)]
   thigh=euler(a,-.079*sgn,(-.078 if self.name=='Kei' else .061)*sgn)
   shin=euler(c,-sgn*.04,-sgn*(.096 if self.name=='Kei' else .017))
   if mode=='look' and action>0:
    # Keep both shoes planted when reaching across the passenger seat.
    femur=loc('Leg')-loc('UpLeg');calf=loc('Foot')-loc('Leg')
    bend=thigh@femur
    off=bend+shin@calf-V((.352,-.219,.009))*action
    axis=unit(off);pole=unit(bend-axis*bend.dot(axis))
    advance=(femur.length_squared-calf.length_squared+off.length_squared)/max(.001,2*off.length)
    end=axis*advance+pole*sqrt(max(0.,femur.length_squared-advance**2))
    thigh=aim(bend,end)@thigh;shin=aim(shin@calf,off-end)@shin
  elif walk>0:
   hip,knee,ankle,off,phase=self.targets[side]
   off=off+self.drop*Z
   a1=(hip-knee).length;a2=(knee-ankle).length
   d=off.length;direction=unit(off)
   pole=unit(-Y+direction*direction.y+.035*sgn*X)
   length=(d*d+a1*a1-a2*a2)/(2*d)
   end=direction*length+pole*sqrt(max(0.,a1*a1-length*length))
   thigh=aim(knee-hip,end);shin=aim(ankle-knee,off-end)
  else:
   thigh=euler(0,sgn*-.014,0);shin=euler(.0,-sgn*.018,0)
  if not seated:pitch=(.318*sin(phase*pi*2)*sin(phase*pi) if walk>0 else .0)
  bone('UpLeg',thigh);bone('Leg',inv(thigh)@shin);bone('Foot',inv(shin)@euler(pitch,0,(-.179 if self.name=='Kei' else .077)*sgn))
  u=loc('Arm');l=loc('ForeArm');h=loc('Hand')
  clav=loc('Shoulder')
  drop=(.145 if self.girl else .104) if seated else (.244 if self.girl else .17)
  roll=euler(.0,drop*sgn,sgn*(-.158 if seated else -.113))
  if self.name=='Ren' and (mode=='driver' or mode=='look' and sgn<0):
   reach=.208*ramp(.486,1.062,-sgn*steer)+(.119*action if sgn>0 else 0.)
   roll=euler(0.,drop*sgn,sgn*(-.184-reach))
  bone('Shoulder',roll)
  shoulder=self.pivot+back@(clav-self.pivot+roll@(u-clav))-self.hip
  thumb=V((0,0,1));curl=.285
  direct=fingers=None
  if self.name=='Ren' and (mode=='driver' or mode=='look' and sgn<0):
   from handling import steering
   goal,direct,fingers=steering(sgn,steer,t,action)
   if mode=='look':goal-=V((.352,-.219,.009))*action
   pole=V((sgn*.276,.05+2.76*action if mode=='look' else .05,-1.))
  elif mode=='driver':
   # Film car is right-hand drive, the left hand engages the lever.
   rim=Rx(.384 if self.saloon else -.346).to_3x3()@(Ry(steer).to_3x3()@V((sgn*(.17 if self.saloon else .158),0,.046)))
   knob=(V((.001,-.395,.320)) if self.saloon else V((0.,-.356,.34)))+rim
   goal=knob+V((sgn*.030,.034+(sgn*.006),-.015))
   palm=V((-sgn*.041,-.098,.017))
   if sgn>0:
    goal=goal.lerp(V((.319,-.291-.087*shift(t),.141)),action);palm=palm.lerp(V((.077,-.102,-.032)),action)
   pole=V((sgn*.29,.05,-1));curl=.97
   if self.saloon and sgn>0:
    # Unload the near hand after parking. His far hand stays on the wheel.
    rest=ramp(81.21,82.357,t)*(1.-ramp(88.907,89.982,t))
    goal=goal.lerp(V((0.141,-0.249,0.195)),rest)
    palm=palm.lerp(V((.019,-.101,-.015)),rest)
    thumb=thumb.lerp(V((-.082,-.034,.031)),rest)
    curl-=.705*rest
  elif seated:
   goal=V((sgn*.122,-.214,.146));palm=V((-sgn*.034,-.097,-.043));pole=V((.39*sgn,.27,-1))
   thumb=V((-sgn*.8,0,.48))
   if self.name=='Ren':
    goal=V((sgn*.128,-.214,.179))
    palm=V((-sgn*.021,-.117,-.007));thumb=V((-sgn,.034,.081));curl=.15
   if self.girl:
    goal=V((sgn*.115,-.213,(.242 if sgn>0 else .240))) if self.saloon else V((sgn*.115,-.199,(.187 if sgn>0 else .193)))
    palm=V((-sgn*.024,-.125,.021 if self.saloon else .001));thumb=V((-sgn,.08,.13));curl=.141 if self.saloon else .136
    if self.saloon and mode=='belt' and sgn>0:pole.x=.137
   if mode=='belt' and sgn<0:
    # Pinch the webbing with the thumb, index and middle fingers.
    goal=V((-0.0549648-0.0000061*action,-0.1480153-0.0332584*action+.0024*action**3-0.000930*action**6,0.3018100+0.0030002*action))
    pole=V((-.204,-0.335,-1.))
    palm=V((cos(0.267983),-0.198003,sin(0.267983)));thumb=V((0.,0.121854,1.))
   elif mode=='photo':
    from handling import hold_print
    goal,direct,fingers=hold_print(sgn,t,action)
    pole=V((.47*sgn,-.087,-1.))
   elif mode=='look' and sgn>0:
    from handling import outlet
    rotation=basis(palm,thumb)@inv(basis(X,-Y))
    goal,direct,fingers=outlet(t,action,goal,rotation)
  else:
   goal=V((sgn*(.223 if not self.girl else .193),-.051+.026*sgn+sgn*.157*walk*sin(5.72*t),.053 if self.girl else -.008))
   pole=V((sgn*.2,.72,-.45));palm=V((-.019*sgn,-.028,-.115));thumb=-Y;curl=.45
   if self.girl:
    goal.x=sgn*.207
    palm=V((sgn*.017,-.022,-.112));curl=.285
   if mode in ('umbrella','soda') and sgn>0:
    elevation=CYLINDERS[mode][0][2]
    soda=mode=='soda'
    goal=V((.139,-.151,.338)) if soda else V((.124,-.134,.327))
    goal.z+=action*.063
    if self.latch is not None:goal+=V((.047,-.123,.027))*ramp(83.17,84.055,t)
    yaw=.085103 if soda else .226893
    palm=V((-sin(yaw)*cos(elevation),-cos(yaw)*cos(elevation),sin(elevation)));thumb=Z
   if mode=='wave' and sgn<0:
    goal=goal.lerp(V((-.285,-.134,.553)),action);palm=palm.lerp(V((-.025,-.055,.1)),action)
    thumb=thumb.lerp(X,action)
  if self.latch is not None and sgn<0:
   from boarding import pull
   base=basis(palm,thumb)@inv(basis(-X,-Y))
   goal,direct,fingers=pull(self.latch,t,goal,base,curl)
  v=goal-shoulder
  r1,r2=(l-u).length,(h-l).length
  L=clip(v.length,abs(r1-r2)+.012,r1+r2-.0002);v.normalize()
  w=unit(pole-v*v.dot(pole));a=(r1*r1-r2*r2+L*L)/(2*L)
  elbow=shoulder+v*a+w*sqrt(max(0,r1*r1-a*a));wrist=shoulder+v*L
  upper=aim(l-u,elbow-shoulder);lower=aim(h-l,wrist-elbow)
  hand=direct if direct is not None else basis(palm,thumb)@inv(basis(V((sgn,0,0)),V((0,-1,0))))
  if mode in CYLINDERS and sgn>0:hand=self.grip@hand
  # Spread pronation up the forearm while holding the palm on the prop.
  if direct is not None or (self.saloon and mode=='driver') or (self.girl and mode in ('umbrella','soda','belt','wave')):
   twist=hand@inv(lower)
   axis=unit(wrist-elbow);pr=axis*axis.dot(V((twist.x,twist.y,twist.z)))
   turn=Q((twist.w,*pr)).normalized()
   amount=.735 if direct is not None else .54
   if self.girl and mode=='belt' and sgn<0:amount=.917
   if self.latch is not None and sgn<0:amount=.583+.304*ramp(83.1,84.09,t)
   carrying=self.girl and mode in CYLINDERS and sgn>0
   if carrying:amount=.844
   lower=Q().slerp(turn,amount)@lower
   if carrying:
    # Roll the upper arm a little when the wrist turns, preserving both contacts.
    real=aim(wrist-elbow,elbow-shoulder)@lower
    upper=upper.slerp(aim(real@(l-u),elbow-shoulder)@real,.444)
  bone('Arm',inv(back@roll)@upper);bone('ForeArm',inv(upper)@lower);bone('Hand',inv(lower)@hand)
  if self.name in ("Mio","Ren"):
   articulate(mode,side,sgn,curl,bone,action,fingers)
   return wrist,hand
  for name,factor in [('Middle',1.),('Index',.89),('Ring',1.078),('Pinky',1.097),('Thumb',.425)]:
   for i in (1,2,3):
    k='Hand'+name+str(i)
    if side+k in self.bones:
     amount=curl*(.883 if i<3 else .53)*factor
     bone(k,euler(0,sgn*amount,sgn*.308*curl if name=='Thumb' and i==1 else 0.))
  return wrist,hand
 def pose(self,mat,kind='driver',yaw=0,nod=0,tilt=0,gaze=0,lookdown=0,steer=0,happy=0,hurt=0,sigh=.08,notice=0,blink=0,action=0,t=0,walk=0,f=None,lean=0,wind=.075,saloon=False,latch=None):
  self.saloon=saloon
  if kind=='soda':self.grip=euler(0.,-.04+.066*sin(1.19*t))
  elif kind=='umbrella':
   root=mat.to_quaternion()
   self.grip=root.inverted()@euler(-.069+.021*sin(1.071*t),.035+.013*sin(1.963*t),-1.271+.123*sin(.83*t))@euler(0.,0.,1.271-.123*sin(.83*t))@root
  if walk>0:mat=mat@M.Translation((0.,0.,-self.feet(t,walk,latch is not None and t>84.36)))
  self.latch=mat.inverted()@latch if latch is not None else None
  place(self.root,mat,f)
  for k,v in [('Blink',blink),('Smile',happy),('Hurt',hurt),('Breathe',sigh),('Notice',notice),('Glance',gaze),('Down',lookdown),('Breeze',wind*(.41*sin(3.3*t)+.4*cos(4.19*t)+.19*cos(7.43*t)))]:
   prop(self.keys[k],'value',clip(v,-1,1),f)
  seated=kind in ('driver','passenger','belt','look','photo','rest')
  self.belt.scale=(1.,1.,1.) if seated else (.0001,)*3
  if f!=None:key(self.belt,'scale',f=f)
  prop(self.pull,'value',action if kind=='belt' else 0.,f)
  # Tiny chest motion continues even during prolonged stillness.
  back=euler((-rad(9.1) if seated else .023)+lean+.007*sin(t*1.87),.008*sin(t*.79),.011*sin(t*1.73)-.10*walk*sin(t*5.72))
  self.bone('Spine',back,f)
  head=euler(nod,-tilt,yaw);mid=back.slerp(head,.49)
  self.bone('Neck',inv(back)@mid,f);self.bone('Head',inv(mid)@head,f)
  for side,sgn in (('Left',1),('Right',-1)):
   wrist,hand=self.limb(side,sgn,back,kind,steer,t,action,walk,f)
   point=V((sgn*.103,0,0))
   if sgn>0 and kind in ('soda','umbrella'):
    x,z,elevation=CYLINDERS[kind][0]
    point=V((x,-10.,z))*.001
    if kind=='soda':point+=V((sin(elevation),-cos(elevation),0.))*.008
   setattr(self,side.lower(),mat@(wrist+hand@point))
  self.face=mat@M.Translation(self.pivot-self.hip+back@(self.neck-self.pivot)+mid@(self.head-self.neck))@head.to_matrix().to_4x4()@M.Translation(self.eye-self.head)
  return self.face.to_translation()

def sash(par,mio):
 # The belt follows the seated chest profile and pulls away when tensioned.
 s=1 if mio else -1
 from webbing import shape,seam
 suited=par.name.startswith('Kei')
 vv=shape(mio,suited);ff=[]
 for j in range(3,len(vv),3):
  ff.extend([(j-3,j-2,j+1,j),(j-2,j-1,j+2,j+1)])
 m=weather('Belt webbing',(.021,.025,.03),.54,.041,1162,.37,.0002)
 ob=geo('Belt',vv,ff,m,par,True);ob.shape_key_add(name='Rest')
 k=ob.shape_key_add(name='Slack')
 seam(ob,mio,vv)
 sub(ob,2);solid=ob.modifiers.new('Webbing','SOLIDIFY');solid.thickness=.002
 case=surface('Belt catch',(.036,.036,.041),.46)
 front=-.1352 if suited else -.039
 latch=.2672 if suited else .186
 box('Buckle',(-latch*s,front,.014),(.051,.056,.094),case,ob,.009,(.19,.14*s,0))
 box('Release',(-(latch-.004)*s,front-.025,.049),(.035,.014,.023),surface('Release red',(.57,.016,.01)),ob,.004)
 return ob,k
