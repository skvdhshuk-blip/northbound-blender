"""Two joined road alignments. Distances are measured along the horizontal centreline."""
from stage import *
WALLS=[(532,622,-1,4.6),(728,835,1,4.7),(1031,1158,-1,3.1),(1200,1334,1,4.2),(1350,1462,-1,4.9),(1662,1774,-1,5.5),(1870,2063,-1,3.2)]
def smooth(v):
 v=np.clip(v,0.,1.);return v*v*(3-2*v)
def turn(u,a,z):
 return smooth((u-a)/(z-a))
def grade(u,a,z,height):
 t=np.clip((u-a)/(z-a),0.,1.)
 return (t-np.sin(t*2*pi)*.105)*height
class Alignment:
 def __init__(self,branch=False,origin=(0,0,0)):
  self.branch=branch;self.low=0 if branch else -135;self.hi=594 if branch else 2210
  t=self.t=np.arange(self.low,self.hi+.25,.25)
  if branch:
   a=-1.21*turn(t,0,79)+.61*turn(t,181,238)-.95*turn(t,319,430)
   h=-grade(t,8,487,17)
  else:
   a=.47*turn(t,335,407)-.64*turn(t,440,483)+.59*turn(t,546,660)-.82*turn(t,709,798)+.40*turn(t,820,887)
   a+=.74*turn(t,945,1008)+2.10*turn(t,1080,1160)-2.46*turn(t,1243,1335)+.95*turn(t,1374,1457)-1.32*turn(t,1654,1744)
   a-=.36*turn(t,1954,2038)-1.12*turn(t,2095,2182)
   h=grade(t,337,465,5.5)+grade(t,530,860,15.5)+grade(t,982,1468,24.)+grade(t,1471,1778,10)
  self.a=a
  x=np.r_[0,np.cumsum(np.sin((a[1:]+a[:-1])*.5))*.25]
  y=np.r_[0,np.cumsum(-np.cos((a[1:]+a[:-1])*.5))*.25]
  if not branch:y+=135.
  self.p=np.stack([x,y,h],axis=-1)+np.array(origin)
  self.k=np.gradient(a,t);self.g=np.gradient(h,t)
  # rainwater drains towards the shoulder and the curve has a shallow bank.
  self.bank=np.clip(-self.k*1.12,-.053,.053)
  self.bank*=turn(t,37,61) if branch else 1.-turn(t,910,937)+turn(t,982,1005)
  self.b=np.stack([np.cos(a),np.sin(a),self.bank],axis=-1)
 def lookup(self,s):
  a=clip((s-self.low)*4,0,len(self.a)-1.00001);return int(a),a-int(a)
 def lerp(self,table,s):
  i,u=self.lookup(s);return mix(table[i],table[i+1],u)
 def pt(self,s,x=0.,z=0.):
  i,u=self.lookup(s);v=mix(self.p[i]+x*self.b[i],self.p[i+1]+x*self.b[i+1],u)
  return V((v[0],v[1],v[2]+z))
 def yaw(self,s):return float(self.lerp(self.a,s))
 def bend(self,s):return float(self.lerp(self.k,s))
 def frame(self,s,x=1.82,yaw=0):
  h=self.yaw(s)
  return M.Translation(self.pt(s,x,.0015))@Rz(h+yaw)@Rx(-math.atan(float(self.lerp(self.g,s))))@Ry(-math.atan(float(self.lerp(self.bank,s))))
main=Alignment()
branch=Alignment(True,main.pt(945))
if __name__=='__main__':
 for r in [main,branch]:
  for s in range(0,r.hi,50):print(s,tuple(round(d,1) for d in r.pt(s)),round(r.yaw(s),2))
