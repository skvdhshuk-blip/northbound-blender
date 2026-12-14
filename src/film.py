"""Assembly, lighting cues, acting and shot geometry."""
from stage import *
from route import main,branch
from highway import roadworks
from town import town
from land import land
from cast import Actor
from vehicles import Car
from props import Props,spectacles,droppos,conceal
from rain import Rain
from light import lighting
from drive import motion_values,position,rise,e
from boarding import approach,opening,latch_key,release
from timeline import shots,secs,frame
T=M.Translation
PARK=T((78,0,-127))
def blink(tm,offset):
 # Staggered involuntary blinks, fast closure and a slower opening.
 c=tm+offset+.24*sin(.62*tm+.1*offset)+.212*sin(.324*tm+offset)
 return rise(.018,.108,.127,.249,c%3.813)
def pulse(u,centre,w):return exp(-((u-centre)/w)**2)
def sweep(t,a,b):return ramp(a,b,t)
def cue(n,u):
 if n==80:return ('blue','dawn',ramp(.12,.84,u))
 if n==84:return ('dawn','sunup',ramp(.03,1.,u)*.72)
 if n==20:return ('gray','blue',ramp(0,1,u))
 return (shots[n-1].sky,None,0)
class Drive:
 def __init__(self,n,t,mb=False):
  self.d,self.x,yaw,self.v,self.acc,k=motion_values(n,t,mb)
  self.rd=branch if mb and n==69 and self.d>945 else main
  self.s=self.d-(945 if self.rd==branch else 0.)
  self.bend=self.rd.bend(self.s)+k
  self.mat=self.rd.frame(self.s,self.x,yaw)
  self.tunnel=rise(1475.8,1479.8,1652.7,1656.7,self.s) if self.rd==main else 0.
  self.centre=self.mat.to_translation()
class Film:
 def __init__(self):
  self.light=lighting();self.road=roadworks();self.street=town(land())
  self.a=Car();self.b=Car(True)
  self.outside=latch_key(self.b.door)
  self.ren=Actor();self.mio=Actor('Mio')
  self.kei=Actor('Kei');self.kei.root.parent=self.b.body
  self.specs=spectacles(self.kei.root)
  self.props=Props(self.ren);self.water=Rain(self.a,self.b,self.props)
  group('Unit • photography')
  self.cam=cam_new('Northbound • 35 mm gate')
  self.key=lamp('Muslin bounce','AREA',(0,0,.1),(1,.851,.677),15,1.47,(0,0,0),shadow=False)
  self.key.visible_glossy=False;self.key.visible_camera=False
  self.eye=lamp('Wet edge','AREA',(0,0,.1),(.467,.652,1.),4,.51,(0,0,0),shadow=False)
  self.eye.visible_camera=False;self.eye.visible_glossy=False
  self.dock=main.frame(1850,22.8)
  self.snap=main.frame(1850,42,-2.162)
  self.jet=main.frame(1850,39.68,-pi/2)
  self.offsets={}
  for shot in shots:
   n=shot.num;s=shot.t0+shot.duration*.5
   self.offsets[n]=((main.pt(225),0.) if 20<=n<=30 else (Drive(n,s,n in (55,60,67)).centre,main.yaw(position(n,s)[0])))
  self.updates=[]
 def weather(self,n,u,f):
  a,b,w=cue(n,u)
  rainfall,night=self.light(a,b,w,f)
  self.road(rainfall,night,f);self.street(rainfall,night,f)
 def at(self,shot,F,record=False,lighting=True):
  f=F if record else None;t=secs(F);n=shot.num;u=shot.local(F);p=ease(u);l=F-shot.start
  if lighting:self.weather(n,u,f)
  from light import STATES
  state,to,amt=cue(n,u);a=STATES[state];c=STATES[to] if to else a
  rain=mix(a[-2],c[-2],amt);lamps=mix(a[-1],c[-1],amt)
  d=Drive(n,t);m=Drive(n,t,True)
  wet=rain*(1.-.88*d.tunnel)
  dark=ramp(.32,.64,lamps)
  night=dark
  if n in (38,39,40):night=1.-ramp(119.84,120.61,t)
  if n in (52,53,54):night=ramp(176.19,176.89,t)
  if n==76:night=1.
  if n==82:night=1.-ramp(266.72,267.51,t)
  if n>=83:night=0.
  steering=.00131*sin(t*4.48)*ramp(.05,3.6,d.v)+.0024*sin(t*1.622)*ramp(.05,3.6,d.v)
  door=rise(82.53,83.87,88.78,89.986,t)
  if n==25:door=opening(t)
  prop(self.outside,'value',release(t) if n==25 else 0.,f)
  rotating=1-ramp(272.05,273.5,t)
  beta=max(ramp(1.31,3.81,-d.acc),.69*ramp(.017,.037,abs(d.bend))*(1-ramp(13.5,17.2,d.v)))
  if 34<n<=37:beta=max(beta,.813)
  if n in (20,21,22,23,24,25,26,27,28,29,30,38,39,40,52,53):beta=.03
  if n in (31,56,57,87):beta=0.  # Release on pull-away even with full steering lock.
  if n in (81,82):beta=.86*(1.-ramp(267.23,267.41,t))
  signal=1 if (113.<t<117.88 or 219.84<t<225.4 or 261.6<t<266.01) else -1 if (182.95<t<187.13 or 282.73<t<286.75) else 0
  mb_signal=-1 if 218.66<t<226.64 else 1 if 77.24<t<82.55 else 0
  inside=n in (6,7,9,10,11,13,14,15,16,20,23,29,30,34,35,39,40,52,53,54,58,61,64,65,66,68,70,72,76,77,78,79,83,84,86)
  body,wheel=self.a.move(d.mat,d.d,d.bend,d.v,d.acc,t,wet,night,steering,beta,signal,air=rotating,inside=inside,f=f)
  sedan,rim=self.b.move(m.mat,m.d,m.bend,m.v,m.acc,t,rain,dark,brake=rise(78.37,79.52,89.68,90.19,t),signal=mb_signal,door=door,inside=n in (25,26,27,55,60),f=f)
  self.body=body;self.sedan=sedan
  # A measured glance at his passenger, then eyes forward before setting off.
  if 20<=n<=30 or 55<=n<=69:
   glance=rise(85.96,86.94,87.73,89.13,t)
   attention=rise(81.56,82.93,84.78,85.66,t)
   down=rise(86.64,87.36,87.71,88.48,t)
   anchor=T((-.403,-.009,.513))
   eye=self.kei.pose(anchor,steer=rim,t=t,f=f,saloon=True,wind=0.,
    yaw=.042+.032*sin(1.32*t)+.982*glance+.298*attention,
    gaze=.19*sin(1.271*t)+.776*rise(85.89,86.23,87.34,88.32,t)+.52*attention,
    lookdown=.382*down,nod=.028+.018*cos(2.513*t)+.118*down,
    blink=max(blink(t,1.33),rise(87.83,87.914,87.945,88.047,t)),
    sigh=.248+.167*sin(1.601*t),notice=glance*.413)
   self.driver_eye=sedan@eye
   place(self.specs,anchor.inverted()@self.kei.face,f)
  centre,hd=self.offsets[n]
  self.water.update(centre,hd,t-shot.t0,wet,t,d.v,m.v if m.d>0 else 0,f)
  # The reflected ray is controlled by the actual mirror, adjusted at the ball socket.
  alpha=.244 if n!=11 else .075
  self.a.mirror.rotation_euler=(.069 if n!=11 else -.061,0,alpha);key(self.a.mirror,'rotation_euler',f=f)
  # Ren
  eye_blink=blink(t,.473)
  yaw=.017*sin(t*1.1)+.016*sin(2.113*t)+clip(d.bend*4.33,-.213,.213)
  nod=.021+.016*sin(t*1.369);tilt=-d.bend*1.33+.009*cos(t*1.111)
  expr=dict(t=t,f=f,yaw=yaw,nod=nod,tilt=tilt,hurt=.62 if dark>.5 else .184,
            steer=wheel,gaze=.27*sin(t*1.98),sigh=.23+.171*sin(2.04*t),blink=eye_blink)
  anchor=body@T((-.365,.07,.421));mode='driver'
  # Use the head turn as a continuation of the eye line.
  if n==6:expr.update(yaw=.105+.171*rise(.19,.51,.69,.99,u),gaze=.765*rise(.105,.34,.592,.888,u),nod=nod+.082*p)
  if n in (9,10):expr.update(yaw=.505*rise(27.98,30.79,33.52,35.45,t),gaze=.746*rise(27.65,28.44,33.35,34.61,t),nod=nod+.103*p)
  if 11<=n<=16:
   expr.update(yaw=.476+.283*rise(40.,43.,45.78,46.96,t)-.436*ramp(45.93,47.18,t)+.309*rise(50.91,51.82,52.7,53.85,t),
    gaze=.63-.771*ramp(45.38,46.12,t)+.728*rise(50.49,51.24,52.41,53.39,t),nod=nod+.064*sin(2.527*t),
    tilt=-.05+tilt,happy=.75*rise(41.67,45.48,52.17,54.93,t),hurt=.0,notice=.34*rise(38.3,39.25,40.01,41.92,t))
  if 20<=n<=30:
   expr.update(yaw=.467+.183*ramp(69.,77.,t)-.55*ramp(93.65,97.23,t),gaze=.762-.816*ramp(93.7,94.486,t),
     nod=-.042+.074*ramp(76.13,83.54,t)+.236*rise(94.23,96.92,98.37,99.74,t)+.01*cos(t*1.168),
     tilt=.047*sin(.77*t),hurt=.379+.514*ramp(78.3,86.2,t),notice=.724*rise(66.,68.,78.,82.,t),
     lookdown=.798*ramp(93.98,95.48,t))
  if n==29:expr.update(blink=max(eye_blink,rise(.46,.511,.561,.642,u)),sigh=.743*ramp(.298,.804,u))
  if n in (34,64):expr.update(yaw=.33+.248*sin(p*pi),gaze=.491,happy=.777,hurt=0.,nod=.005+.035*sin(3.77*t))
  if n in (35,65):expr.update(yaw=.46-.435*p,gaze=.736*(1-ramp(.074,.497,u)),hurt=.88,nod=nod+.101*(1-p))
  if 38<=n<=40 or n in (52,53):
   mode='photo'
   act=rise(124.59,126.53,173.16,175.74,t)
   expr.update(nod=.052+.498*rise(123.52,126.71,174.,175.91,t)+nod,tilt=.079*sin(.584*t),yaw=.057*sin(.747*t),
     hurt=.968,sigh=.42+.348*sin(1.61*t),action=act,lookdown=.933*rise(123.24,124.7,173.5,175.41,t),
     blink=max(eye_blink,rise(169.65,169.81,170.59,171.15,t)))
  if n in (54,56):expr.update(yaw=-.38*rise(182.39,183.12,184.38,185.87,t),nod=.28*(1-ramp(176.,178.4,t)),hurt=.719)
  if n==61:expr.update(gaze=.457-.89*ramp(.42,.569,u),sigh=.36+.29*sin(4.68*u),yaw=.106-.203*p,hurt=.895)
  if n==68:expr.update(gaze=.67-1.16*ramp(.19,.431,u),yaw=.133-.143*p,hurt=.776,nod=.156-.143*p,blink=rise(.423,.501,.538,.65,u))
  if n in (30,72):
   # steering() eases the hand once, between the wheel and the gear knob.
   back=.35 if n==30 else .30
   expr.update(action=clip(min(u/.356,(1.-u)/back)))
  if n in (78,79,80):
   expr.update(nod=-.013+.079*ramp(250.9,255.46,t),gaze=.245-.637*ramp(253.12,254.4,t),hurt=.94-.354*ramp(254.,256.27,t),
     yaw=.138-.113*ramp(251.49,255.23,t),sigh=.462+.491*rise(251.51,252.99,254.04,256.49,t),
     blink=max(eye_blink,rise(252.23,252.373,252.491,252.742,t)))
  if n in (82,83,84,85,86):
   mode='look' if n in (83,84) else 'rest'
   expr.update(yaw=.619*rise(266.2,267.66,280.04,281.87,t)+.025*sin(t),nod=.132+.21*rise(267.18,269.34,273.85,274.96,t)-.145*ramp(279.67,281.74,t),
    gaze=.703*rise(266.,267.41,279.36,280.78,t),hurt=.613-.585*ramp(278.28,281.57,t),happy=.214*ramp(280.,281.95,t),
    sigh=.214+.175*cos(2.81*t),action=rise(270.77,271.97,273.56,274.49,t),lean=.29*rise(270.91,272.07,273.57,274.48,t))
  if n==83:expr.update(action=0.,lean=0.)
  if n==84:
   reach=rise(271.31,272.01,273.519,274.47,t)
   expr.update(action=reach,lean=.328*reach)
   anchor=body@T((-.365+.352*reach,.07-.219*reach,.421+.009*reach))
  # Dock blocking. +X points out over water and the planking is 34 mm above the quay.
  dock=n in (18,19) or 41<=n<=51
  if dock:
   mode='stand'
   expr.update(hurt=0.,happy=.455,tilt=.02,wind=.949)
   if n in (41,42):
    anchor=self.snap@T((-.205,.077+.24*(1-ramp(130.62,133.7,t)),.958))@Rz(.194)
    expr.update(yaw=.803-.877*ramp(131.91,134.52,t),nod=.043,tilt=.146*ramp(133.44,135.82,t),happy=.914*ramp(130.7,135.14,t))
   elif n in (18,45):
    k=u if n==18 else 1-u
    walk=3.31*24/(shot.count-1)
    anchor=self.dock@T((7.93+3.31*k,-.382,.956))@Rz(pi/2 if n==18 else -pi/2)
    expr.update(walk=walk,yaw=(.45 if n==18 else -.25)*sin(pi*u),nod=.085+.028*sin(t*2.62))
   else:
    anchor=self.jet@T((-.364,.421,.958))@Rz(.497)
    expr.update(yaw=.56+.142*sin(.87*t),happy=.34 if n==19 else 0.,hurt=.564*ramp(149.,162.,t),
     nod=.016+.149*ramp(158.,161.,t),gaze=.416)
  reye=self.ren.pose(anchor,mode,**expr)
  if n==11:
   glass=V((.008,-.157,1.171))
   eye=V((.209+.013*p,.191,1.083))
   normal=((eye-glass).normalized()+(body.inverted()@reye-glass).normalized()).normalized()
   self.a.mirror.rotation_euler=(math.asin(normal.z),0,math.atan2(-normal.x,normal.y));key(self.a.mirror,'rotation_euler',f=f)
  # Mio
  mblink=blink(t,2.071)
  girl=None;kind='passenger'
  exp2=dict(t=t,f=f,yaw=-.41+.063*sin(.87*t),nod=.02+.041*cos(1.325*t),tilt=-.06+.071*sin(.952*t),
   blink=mblink,gaze=.36*sin(t*1.482+.664),wind=.28,happy=.141,hurt=.122,sigh=.137+.114*cos(t*1.118))
  if n in (11,12):
   girl=xyz((8.524-.317*ramp(40.1,42.94,t),-74.346-1.152*ramp(40.13,42.9,t),.006),(0,0,-.43-.257*ramp(39.11,40.735,t)))
   girl=girl@T((0,0,self.mio.foot+.007*cos(11.44*t)))
   kind='soda';exp2.update(yaw=1.55*(1-ramp(38.82,41.22,t))-.156,action=.47+.36*ramp(39.75,41.77,t),happy=.66*ramp(40.03,41.563,t),walk=.452*rise(40.,40.55,42.11,42.98,t),wind=.61)
  elif n in (13,14,15,16,17,34,64,76):
   girl=body@T((.364,.082,.438));kind='belt' if n==13 else 'passenger'
   exp2.update(yaw=-.684+.83*ramp(47.62,50.24,t)+.082*sin(1.321*t),
    tilt=-.12+.086*sin(t*1.741),happy=.36+.373*rise(43.3,44.97,49.07,50.17,t),hurt=0.,
    nod=.241*(1-ramp(43.43,44.974,t))-.051+.045*sin(2.634*t),gaze=-.686+1.268*ramp(47.12,48.339,t),
    lookdown=.744*(1-ramp(43.17,44.237,t)),action=.92*pulse(t,43.6,.247)+.707*pulse(t,44.363,.225))
   if n in (34,64,76):
    exp2.update(yaw=.10-.784*ramp(.09,.781,u),nod=.07-.09*p,tilt=-.03-.096*p,gaze=.535-1.194*ramp(.011,.446,u),happy=.27+.557*p)
  elif dock:
   kind='soda'
   if n in (41,42):
    girl=self.snap@T((.205,-.052,.919))@Rz(-.161)
    exp2.update(yaw=-.873+.91*ramp(132.23,134.359,t),tilt=-.057-.095*ramp(133.56,135.496,t),nod=-.061,action=.21+.37*ramp(131.98,135.013,t),happy=.722*ramp(130.98,135.259,t))
   elif n in (18,45):
    k=u if n==18 else 1-u
    girl=self.dock@T((8.485+3.31*k,.386,.916))@Rz(pi/2 if n==18 else -pi/2)
    exp2.update(walk=3.31*24/(shot.count-1),yaw=(-.382 if n==18 else .679)*sin(pi*u),nod=.055+.046*sin(2.136*t),wind=1.,action=.16)
   else:
    kind='soda' if n in (19,43,44) else 'wave' if n==51 else 'stand'
    girl=self.jet@T((.412,-.237,.919))@Rz(-.649+.978*ramp(152.13,155.269,t))
    exp2.update(yaw=-.48+.963*ramp(151.53,153.97,t)+.051*sin(1.426*t),
     nod=-.037+.24*rise(159.76,163.31,165.39,167.8,t),lookdown=.88*rise(160.83,162.33,164.63,166.13,t),happy=.56 if n==19 else .053,
     hurt=.214+.684*ramp(148.,159.8,t),tilt=.138-.183*ramp(151.77,155.06,t),wind=1.,gaze=-.414+.745*ramp(150.51,152.49,t),
     action=.77*rise(.01,.29,.552,.968,u) if kind=='wave' else .617)
  elif 20<=n<=25:
   kind='umbrella'
   girl=xyz((8.219-1.184*ramp(81.266,84.57,t),-225.014+.312*ramp(81.32,84.33,t),.884),(0,0,-1.247-.443*ramp(81.66,84.13,t)))
   exp2.update(yaw=-.623+.44*ramp(69.3,73.81,t)+.046*sin(t*1.188),nod=-.012+.168*rise(73.1,75.8,82.48,84.15,t),
    tilt=.052*sin(1.42*t),lookdown=.929*rise(72.32,74.54,81.42,82.55,t),gaze=.63*rise(69.3,70.24,71.98,72.84,t)-.266,wind=.57,
    action=.156+.27*ramp(77.,83.65,t),hurt=.728,happy=0.,walk=.421*rise(81.86,82.66,83.91,84.46,t))
   if n==25:
    pos,latch,step,lean=approach(t)
    girl=sedan@pos
    exp2.update(latch=sedan@latch,walk=step,lean=lean)
  elif n in (26,27,28,29,55,56,57,58,59,60,61,62,63,65,66,67,68,69):
   girl=sedan@T((.398,-.002,.539));exp2['saloon']=True;kind='belt' if n==26 else 'passenger'
   exp2.update(yaw=.051+.251*ramp(87.03,89.926,t)+.113*sin(1.512*t),nod=.263-.123*ramp(86.7,88.48,t)+.036*sin(1.46*t),hurt=.96,happy=0.,
    gaze=.361*sin(.817*t),tilt=-.035,lookdown=.77*(1-ramp(86.11,88.932,t)),action=.832*pulse(t,86.89,.372))
   if n in (55,60):exp2.update(yaw=.411-.49*p,tilt=-.1+.132*p,gaze=.83-1.04*ramp(.12,.41,u),nod=.067+.147*p,lookdown=.623*p)
  if girl is not None:meye=self.mio.pose(girl,kind,**exp2)
  else:
   place(self.mio.root,PARK,f);meye=V((0,0,-127))
  self.girl=girl
  self.man=anchor
  self.reye=reye;self.meye=meye
  self.hands_and_light(n,t,u,p,kind,girl,body,anchor,mode,f)
  from camera import camera
  camera(self,shot,n,t,u,p,d,m,f)
 def hands_and_light(self,n,t,u,p,kind,girl,body,anchor,mode,f):
  g=self.props
  if kind=='soda':
   rot=girl.to_quaternion().to_matrix().to_4x4()
   place(g.can,T(self.mio.left)@rot@Ry(-.04+.066*sin(t*1.19)),f)
  elif 46<=n<=51:place(g.can,self.dock@xyz((16.328,.798,.104),(0,0,-2.62)),f)
  else:conceal(g.can,f)
  if kind=='umbrella':
   place(g.shade,xyz(self.mio.left,(-.069+.021*sin(t*1.071),.035+.013*sin(1.963*t),-1.271+.123*sin(.83*t))),f)
  else:conceal(g.shade,f)
  if mode=='photo' and n!=38:
   q=rise(124.59,126.53,173.16,175.74,t)
   from handling import keepsake
   card=anchor@keepsake(t,q)
  elif n>=81:
   card=body@xyz((.354,-.011,.435),(-1.451,.046,.246))
  else:card=PARK
  place(g.print,card,f);self.print0=card
  prop(g.card.data,'energy',.142 if mode=='photo' and n!=38 else 0.,f)
  if n in (78,79,80):
   z=ramp(252.08,256.834,t)
   place(g.tear,self.ren.face@T(droppos(g.path,z)),f)
   g.tear.scale=(.14+.88*ramp(250.59,252.734,t),)*3;key(g.tear,'scale',f=f)
  else:conceal(g.tear,f)
  # Physically positioned bounce and rim lighting, dimmed by shot.
  power=0.;eye=0.;size=1.46;col=(1.,.822,.589);edge=(.626,.812,1)
  point=V((0.,0.,-26.));target=point-Z;glint=point+X
  if n in (11,12,18,19,41,42,43,44,45,46,47,48,49,50,51):
   target=self.meye*.784+self.reye*.216 if n not in (11,12) else self.meye
   point=girl@V((-.65,-1.31,1.358))
   glint=girl@V((1.1,.14,.929))
   power=23. if n in (11,12) else 14.5;eye=3.9;size=1.959
   if n in (41,42):
    target=self.snap@V((.013,0,1.42));point=self.snap@V((.86,-1.375,2.047));size=1.55;power=21.;eye=2.2
   if n in (47,49,50,51):power=12.23
  if 20<=n<=25:
   target=self.meye-Z*.119;point=target+V((-1.466,-.777,.61));glint=target+V((.853,1.22,.544))
   power=16.43;size=1.465;col=(.694,.826,1.);edge=(1.,.494,.18);eye=14.
  if n in (26,27,55,60):
   target=self.meye;point=self.sedan@V((.643,-.849,1.293));glint=self.sedan@V((1.24,.238,1.63))
   power=2.91;eye=3.06;size=.58;col=(.563,.782,.92)
  if n==26:
   target=self.driver_eye.lerp(self.meye,.5)
   point=self.sedan@V((.196,-.681,1.302));glint=self.sedan@V((-.926,-.387,1.281))
   power=4.04;size=.92;eye=3.56;col=(.643,.79,1.);edge=(1.,.636,.352)
  if n in (6,9,20,23,29,35,39,52,61,65,68,78,79,86):
   target=self.reye;point=body@V((.254,-.544,1.239));glint=body@V((-.88,.16,1.28))
   pulse0=.5+.5*sin(t*1.485)
   power=.932+.471*pulse0;eye=1.5+2.4*pulse0;size=.739
   col=(.721,.82,.912);edge=(1.,.479,.142)
   if n in (78,79):power=1.684;eye=3.82
   if n==86:power=3.116;eye=4.139;col=(1.,.814,.589)
  if n in (13,14,15,16,34,64,76):
   target=self.meye if n!=16 else self.reye;point=body@V((-.18,-.754,1.4));glint=body@V((1.18,.116,1.48))
   power=2.28;eye=7.67;size=.93;edge=(1.,.613,.274)
  if n in (1,3,4,5,8,31,32,36,37,38,56,59,62,67,71,73,74,75):
   target=body@V((0,0,.71));point=body@V((2.39,-1.42,3.38));glint=body@V((-2.173,.78,1.868))
   power=12.7;eye=6.6;size=3.69;col=(.548,.721,.945)
  if n==4:
   target=body@V((-.713,-1.231,.274));point=body@V((-2.842,-2.353,.771));glint=body@V((-1.607,-.263,.664))
   power=79.;eye=14.;size=1.1;col=(.715,.836,.97)
  if n in (10,35,77,83):
   target=body@V((.361,.143,.795));point=body@V((.037,-.138,1.198));glint=body@V((.893,.319,1.13))
   size=.68
   if n in (10,77):
    # Refraction follows the eight-metre spacing of the lamps in the tunnel.
    phase=cos((position(n,t)[0]-1478.)*pi/4.)
    power=11.7+1.28*phase;eye=2.98+1.76*phase;col=(1,.524,.283);edge=(1.,.548,.217)
   elif n==35:power=11.65;eye=1.64;col=(.677,.789,1.);edge=(1.,.611,.293)
   else:power=5.18;eye=6.75;col=(1.,.764,.498)
  if n in (30,70,72,84):
   target=body@V((-.061,-.213,.572)) if n!=84 else body@V((.562,-.476,.74))
   point=body@V((.144,.024,1.097));glint=body@V((.449,-.388,.945))
   power=(4.1 if n in (30,72) else 2.814) if n!=84 else 6.215;eye=.63;size=.585
   col=(1.,.736,.471) if n==84 else (.88,.748,.636)
  if n in (30,72):
   target=body@V((-.037,-.276,.571))
   point=body@V((-.338,-.215,.932))
   glint=body@V((.169,-.404,.784))
   size=.264;power=2.16;eye=.893;col=(.995,.691,.489);edge=(.436,.654,.927)
  if n==84:
   point=body@V((.21,-.36,1.081));size=.418;power=2.43;eye=.73
  if n in (59,63,69):
   target=self.sedan@V((0,0,.874));point=self.sedan@V((2.01,.68,4.47));glint=self.sedan@V((-1.38,1.739,2.163))
   power=84.52;eye=7.54;size=3.43;col=(.607,.78,1.)
  edge_size=.72 if n in (10,77) else .814 if n==35 else .52
  for ob,pt,c,v,h in [(self.key,point,col,power,size),(self.eye,glint,edge,eye,edge_size)]:
   place(ob,T(pt)@(target-pt).to_track_quat('-Z','Y').to_matrix().to_4x4(),f)
   prop(ob.data,'energy',v,f);prop(ob.data,'size',h,f);prop(ob.data,'color',c,f)
