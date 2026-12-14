"""Continuous travel within each passage, including acceleration and corner lift-off."""
from math import sin,cos,sqrt,atan2
def clamp(x):return max(0.,min(1.,x))
def e(a,b,t):
 u=clamp((t-a)/(b-a));return u*u*(3-2*u)
def rise(a,b,c,d,t):return e(a,b,t)*(1-e(c,d,t))
def launch(t,v,dt):
 # Integral of a smooth start with constant speed after dt.
 k=clamp(t/dt)
 return v*(dt*k**3*(1.-.5*k)+max(0,t-dt))
def follow(t):
 d=t-182.64
 s=490+launch(d,11.99,5.46)+31.*rise(187.7,206.8,208.89,224.14,t)
 s+=2.16*sin(d*.549)*rise(187.,191.,217.,222.,t)
 return s
def position(n,t,mercedes=False):
 s=0.;x=1.818;yaw=0
 if mercedes:
  if 20<=n<=29:
   s=225.-launch(81.94-t,10.42,3.98)+launch(t-90.14,12.46,4.82)
   x=1.842+3.901*e(198.5,224.,s)*(1-e(226.,251.,s))
  elif n==55:s=417+12.1*(t-180.)
  elif 56<=n<=69 and n!=64:
   s=follow(t)+27-13.5*e(189.,221.9,t)+2.52*sin(.461*(t-195.7))*rise(189.,193.,215.,221.,t)
   x=1.848+.157*sin(.471*t)+.19*e(929,962,s)
  else:return -72.,5.2,0
 elif n<=7:
  s=1035.+13.97*t-3.65*sin(.77*(t-4.52))-1.52*sin(1.063*t)
  x=1.802+.56*rise(1077,1114,1127,1168,s)-.53*rise(1237,1274,1302,1345,s)
 elif n<=10:s=1434.+16.73*(t-23.79)
 elif n<=17:
  s=78.+launch(t-46.21,11.43,4.536)
  x=1.824+4.126*(1-e(78.171,100.5,s))
 elif n<=19 or 41<=n<=51:s=1851.7;x=15.1
 elif n<=32:
  s=216.83+launch(t-98.84,12.63,4.82)
  x=-5.915+7.778*e(216.839,245.81,s);yaw=.288*(1-e(216.83,223,s))
 elif n==33:s=364.+15.09*(t-104.46)
 elif n==34 or n==64:s=341.+11.99*(t-(107.23 if n==34 else 211.12))
 elif n<=40 or 52<=n<=55:
  s=490.-.854*max(0.,119.96-t)**2
  x=1.831+10.22*e(451.,488.,s)
 elif n<=69:
  s=follow(t)
  x=1.822+10.23*(1-e(490.2,521.47,s))+.18*sin(t*.617)*rise(186.,187.,218.,222.,t)
 elif n<=73:
  d=t-230.
  s=1065.+14.72*d-2.86*sin(1.287*(d-3.96))+launch(d-7.24,3.36,2.44)
  x=1.846+.586*rise(1078,1113,1126,1170,s)
 elif n==74:
  s=1261.+14.91*(t-239.87)-1.58*sin(1.58*(t-240.57))
  x=1.824-.608*rise(1246,1286,1302,1350,s)
 elif n==75:s=1449.2+16.34*(t-242.93)
 elif n<=80:s=1487.+12.433*(t-245.25)
 elif n<=87:
  s=1851.7-1.267*max(0.,267.55-t)**2+launch(t-282.54,13.12,4.21)
  x=1.812+13.288*e(1803.,1849.,s)*(1-e(1852.,1896.,s))
 else:s=1954.+13.44*(t-285.78)
 return s,x,yaw
def motion_values(n,t,mb=False):
 d=.021
 s,x,yaw=position(n,t,mb)
 s1,x1,_=position(n,t-d,mb)
 s2,x2,_=position(n,t+d,mb)
 ds=(s2-s1)/(2*d);dx=(x2-x1)/(2*d)
 acc=(s2+s1-2*s)/(d*d)
 accelx=(x2+x1-2*x)/(d*d)
 v=sqrt(ds*ds+dx*dx)
 lat=(ds*accelx-dx*acc)/(v**3) if v>.44 else 0.
 if v>.074:yaw+=atan2(dx,ds)
 return s,x,yaw,v,max(-6.7,min(6.7,acc)),max(-.131,min(.131,lat))
def shift(t):
 return .194*rise(98.07,98.51,99.9,101.1,t)-.223*rise(236.31,236.84,239.17,240.2,t)
