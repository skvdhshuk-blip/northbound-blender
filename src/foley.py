"""Optional wet-weather mix. All sources are synthesized locally, synced to the scene."""
from pathlib import Path
import sys,math,subprocess
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from timeline import DURATION,shots
from drive import motion_values,rise,e
sr=44100
length=round(sr*DURATION)
sound=np.zeros((length,2),dtype='f')
rand=np.random.default_rng(72186)
def control(t):
 sh=next(s for s in shots if s.t0<=t<s.t1)
 n=sh.num
 use_sedan=n in (24,25,26,27,28,55,60,67)
 s,x,yaw,v,acc,curve=motion_values(n,t,use_sedan)
 interior=n in (6,7,9,10,11,13,14,15,16,20,23,26,27,29,30,34,35,39,40,52,53,54,55,58,60,61,64,65,66,68,70,72,76,77,78,79,83,84,86)
 tunnel=rise(1475.,1479.,1651.,1656.,s)
 rain=dict(blue=1.,night=.9,gray=.82,dawn=.08).get(sh.sky,0)
 outside=.24 if interior else 1.
 wet=rain*(1.-tunnel*.97)
 # The car is muted on the dock. Speed is evaluated on each shot's road alignment.
 shore=n in [18,19,85] or 41<=n<=51
 ignition=0. if (shore or 120.4<t<176.4 or 267.4<t<282.37) else 1.
 if n in (20,21,22,23):ignition=.16
 throttle=.42+.68*e(-1.6,2.7,acc)
 gear=1 if v<8 else 2 if v<15 else 3 if v<23 else 4
 rpm=max(875.,v*60/(.312*2*math.pi)*4.3*[1,3.587,2.022,1.384,1.0][gear]+acc*94.)
 rpm*=.806 if use_sedan else 1.
 rpm+=412*rise(97.9,98.38,98.78,99.5,t)+882*rise(236.35,236.84,236.91,237.53,t)
 rpm+=542*rise(176.42,176.735,177.17,178.25,t)
 near={1:.22+.78*e(.7,4.1,t),2:.38,3:1.,4:1.,5:.74,8:.70,17:.56,21:.25,24:.43,33:.3,38:.27,57:.37,59:.38,63:.36,69:.53-.46*e(222.72,229.71,t),71:.49,81:.36,88:1.-.965*e(285.,290.12,t)}.get(n,.69 if interior else .82)
 motor=(.17+.83*e(0.,9.,v))*ignition*near*throttle*(1.+.28*tunnel)
 roll=e(1.,18.,v)*(.29+.71*outside)*near
 return rpm,motor,motor*(.17+.83*outside),roll,wet*(.58+.42*outside),wet*roll,1. if shore else 0.,tunnel*roll
def hiss(n,lo,hi):
 # Shape a short stochastic signal in the frequency domain.
 x=rand.standard_normal(n,dtype='f')
 f=np.fft.rfftfreq(n,1/sr)
 eq=np.minimum(1.,(f/lo)**1.8)*np.minimum(1.,(hi/(f+1.))**2.5)
 y=np.fft.irfft(np.fft.rfft(x)*eq,n)
 return (y/max(y.std(),1e-6)).astype('f')
def channel(a,pan):
 return a[:,None]*np.sqrt([1-pan,1+pan])
def insert(t,a,pan):
 j=round(t*sr);stop=min(length,j+len(a))
 sound[j:stop]+=channel(a[:stop-j],pan)
def hit(t,amp,tone,pan,decay=.04,noise=.82):
 q=np.arange(round(sr*decay*8))/sr
 ring=np.sin(2*np.pi*q*tone*(1.-.095*np.tanh(13*q)))
 burst=hiss(len(q),tone*.58,tone*1.85)
 insert(t,amp*(ring+noise*burst)*np.exp(-q/decay)*np.minimum(1,q*2600),pan)
def layer():
 hz=90
 knots=np.arange(0,DURATION,1/hz)
 raw=np.asarray([control(t) for t in knots])
 # Smooth the sound across changes of camera position.
 def smooth(y,n):
  k=np.hanning(2*n+1);k/=k.sum()
  return np.convolve(np.pad(y,n,mode='edge'),k,'valid')
 ctrl=[smooth(y,14 if i==0 else 26) for i,y in enumerate(raw.T)]
 phase=0.
 # Six second blocks avoid a single large FFT. Adjacent noise blocks overlap by 100 ms.
 block=6*sr
 cross=sr//10
 for j in range(0,length,block):
  m=min(length-j,block)
  n=min(length-j,block+cross)
  t=(j+np.arange(n))/sr
  rpm,motor,harm,road,rain,water,shore,tunnel=[np.interp(t,knots,y).astype('f') for y in ctrl]
  freq=rpm[:m]/30.*(1+.0017*np.sin(t[:m]*42.)+.006*np.sin(7.61*t[:m]))
  ph=phase+(2*np.pi/sr)*np.cumsum(freq);phase=ph[-1]%(4*np.pi)
  ph+=.11*np.sin(ph*.5+.11*np.cos(t[:m]*3.1))+.04*np.sin(t[:m]*237.)
  engine=motor[:m]*(.018*np.sin(ph)+.0063*np.sin(1.5*ph+.796)+.0054*np.sin(.5*ph))
  engine*=1.+.093*np.sin(.5*ph)*np.cos(t[:m]*9.4)
  engine+=harm[:m]*sum(level*np.sin(k*ph+ang) for k,ang,level in [(2,.52,.0075),(3,2.722,.0049),(4,.71,.0032),(5,.33,.0015),(7,2.11,.001)])
  sound[j:j+m]+=channel(engine,.098)
  blend=np.ones(n,dtype='f')
  if j:blend[:cross]=np.sin(np.linspace(0,np.pi*.5,cross))
  if n>block:blend[block:]=np.cos(np.linspace(0,np.pi*.5,n-block))
  for z in range(2):
   air=hiss(n,640,6400)*(.0031*rain+.0029*water)
   air+=hiss(n,120,922)*(.0034*rain+.0057*road+.0027*shore)
   air+=hiss(n,48,211)*(.0051*tunnel+.0026*road+.0014*shore)
   ripple=1.+.33*np.sin(t*2.661+z)+.23*np.sin(t*4.71)
   air+=hiss(n,734,1690)*(.0016*shore*ripple+.0039*water)
   sound[j:j+n,z]+=blend*air
def accents():
 # Wiper reversals and rain on the umbrella and roof.
 for t in np.arange(.84,DURATION-.1,.84):
  sh=next(s for s in shots if s.t0<=t<s.t1)
  if sh.num not in (6,7,20,23,29,30,35,39,40,52,53,54,58,61,65,66,68,70,72):continue
  u=np.arange(round(.545*sr))/sr;which=(-1)**round(t/.84)
  insert(t-.278,.0035*hiss(len(u),230,1030)*np.sin(np.pi*u/.545)**1.3,which*.32)
  hit(t,.0039,226.,which*.39,.026,.64)
 for a,b,scale in [(0,5,.74),(16.8,25,.88),(64.18,78.,1.),(82.,89.997,.84),(94.,98.79,.82),(119.48,130.46,.92),(168.,181.,1.),(188.,222.81,.8),(232,243,.67)]:
  for t in rand.uniform(a,b,round((b-a)*15)):
   hit(t,.0065*scale*rand.uniform(.33,1.31),rand.uniform(764,3670),rand.uniform(-.93,.93),rand.uniform(.0028,.0097),.655)
 # Fob, belt, door, shifter, the camera shutter and the small vent detent.
 for t,p in [(44.48,.42),(87.11,.42),(98.55,-.12),(136.22,0),(176.437,-.34),(236.83,-.12),(273.55,.62)]:
  hit(t,.043,1035,p,.014,1.12);hit(t+.033,.029,439,p,.034)
  hit(t+.041,.031,2733,p,.011,.91)
 for t in [43.56,86.83,126.57,173.83,272.72]:
  u=np.arange(round(sr*.343))/sr;insert(t-.196,.0057*hiss(len(u),1121,5600)*np.sin(np.pi*u/.343)**2,.48)
 for t in [89.952]:
  hit(t-.012,.048,973,.38,.018)
  hit(t,.128,91,.32,.081,.36);hit(t+.024,.064,185,.4,.076,.77)
  hit(t+.112,.019,1376,.42,.027,.86)
 for a,z,p in [(113.,117.88,.56),(182.95,187.13,-.56),(218.66,222.73,.49),(261.6,266.01,.56),(282.73,286.75,-.56)]:
  for k in range(math.ceil(a*9/math.pi),math.floor(z*9/math.pi)+1):
   t=k*math.pi/9.
   hit(t,.027,1280 if k%2==0 else 869,p,.018,.67)
   hit(t+.008,.018,276,p,.024,.65)
 # The passenger first lifts the outside handle, then breaks the door seal.
 hit(84.319,.015,1420,.079,.01,1.03)
 hit(84.357,.026,465,.081,.019,.68)
 hit(84.401,.04,153,.086,.041,.62)
 u=np.arange(round(sr*.137))/sr
 insert(84.399,.0026*hiss(len(u),295,1320)*np.sin(np.pi*u/.137)**2,.09)
def encode(out,samples):
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-sample_fmt','s32','-compression_level','7',str(out)],input=samples.astype('<f4').tobytes(),check=True)
if __name__=='__main__':
 layer();accents()
 for n,reverse in [(round(.252*sr),False),(round(1.51*sr),True)]:
  a=np.linspace(0.,1.,n)[:,None]**1.27
  if reverse:sound[-n:]*=a[::-1]
  else:sound[:n]*=a
 print('raw peak, rms',np.max(np.abs(sound)),np.mean(sound**2)**.5)
 sound[:]=.24*np.tanh(sound*8.45)
 encode(ROOT/'music'/'Road.flac',sound)
 if not (ROOT/'music'/'Northbound.flac').is_file():sys.exit(0)
 song=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(ROOT/'music'/'Northbound.flac'),'-map','0:a:0','-f','f32le','-']),dtype='<f4').reshape((-1,2))
 assert song.shape==sound.shape
 mix=song*.72+sound
 print('sum peak, rms',np.max(np.abs(mix)),np.mean(mix**2)**.5)
 encode(ROOT/'music'/'WithRoad.flac',mix)
