"""Contacts for the stock steering wheel, T50 gear lever, print and air vent."""
from stage import *
from drive import shift
RIM=(
 (0.917463, 1.186882, 0.740684, 1.147405, 1.386406, 0.793395, 1.165406, 1.265355, 0.74421, 0.981169, 0.903303, 0.596747),
 (0.076, 0.028, -0.031, -0.09),
 (0.352891, 0.199793, -0.594492, 0.0, 0.349163, 0.017242, 0.0, 0.346574, 0.05))
GEAR=(
 (0.75685, 1.09639, 0.392184, 0.594583, 1.010426, 0.296023, 0.668831, 0.892111, 0.414669, 0.851, 1.06, 0.792),
 (0.122, 0.065, -0.079, -0.071),
 (0.581086, 0.363612, -0.024142, 0.0, 0.520113, 0.286556, 0.0, 0.300947, 0.07))
def mix(a,b,t):
 return tuple(tuple(p+(q-p)*t for p,q in zip(va,vb)) for va,vb in zip(a,b))
def steering(s,turn,t,pull):
 # Reflect the fitted left hand over the steering column for the opposite side.
 tilt=Euler((.314506,0.,0.)).to_quaternion()@Euler((0.,turn,0.)).to_quaternion()
 mirror=M.Diagonal((s,1.,1.))
 palm=tilt@(mirror@M(((-0.097941, 0.480032, 0.871766), (-0.979814, -0.199911, 0.0), (0.174276, -0.854169, 0.489922)))@mirror).to_quaternion()
 wrist=V((.0003,-.37983,.36512))+tilt@(mirror@V((0.177633, 0.076752, 0.070157)))
 fingers=RIM
 if s>0 and pull>0.:
  lever=Euler((shift(t),0.,0.)).to_quaternion()
  hold=lever@Euler((-0.054632, -0.018124, -0.99973)).to_quaternion()
  target=V((.365,-.411,.036))+lever@V((0.,.0347,.0852))-hold@V((0.093328, -0.014956, -0.047752))
  reach=ramp(.079,.867,pull)
  arc=4.*reach*(1.-reach)
  wrist=wrist.lerp(target,reach)+arc*V((.031,.073,.048))
  palm=palm.slerp(hold,reach)
  angles,spread,thumb=mix(RIM,GEAR,reach)
  opened=ramp(.0,.186,pull)*(1.-ramp(.734,1.,pull))
  fingers=tuple(a*(1.-opened*.696) for a in angles),spread,thumb
 return wrist,palm,fingers

PRINT=(
 (0.277722, 0.797849, 0.343693, 0.644739, 0.889793, 0.297318, 0.828867, 0.977815, 0.344418, 0.863075, 1.01634, 0.387996),
 (0.11, 0.047, -0.049, -0.139),
 (0.695612, 0.214415, 0.293335, 0.0, 0.177291, 0.291551, 0.0, 0.224173, 0.052939))
def keepsake(t,q):
 # The emulsion faces the driver. Hold the two sides above the lower margin.
 return M.Translation((0.,-.282812+.028*q,.25123+.065*q))@Rz(pi+.044*sin(1.142*t))@Rx(-1.17+.414*q+.043*cos(1.613*t))
def hold_print(s,t,q):
 card=keepsake(t,q);mirror=M.Diagonal((s,1.,1.))
 hand=card.to_quaternion()@(mirror@M(((0.363222, -0.172828, -0.915533), (0.703478, 0.695166, 0.147864), (0.610892, -0.697764, 0.37408)))@mirror).to_quaternion()
 return card@(mirror@V((-0.128942, -0.05474, -0.084823))),hand,PRINT

TAB=(
 (.061,.142,.095,.724,1.153,.668,.84,1.243,.731,.95,1.21,.7),
 (.106,.049,-.034,-.122),
 (.41,.355,.19,0.,.15,.424,0.,.141,.064))
LOOSE=(
 (.0888,.12705,.0624,.1119,.1401,.0723,.1311,.1605,.081,.14625,.1815,.0915),
 (.041,.008,-.029,-.094),
 (.116,.241,-.112,0.,.217,.046,0.,.137,.007))
def outlet(t,action,start,hand):
 slide=ramp(272.05,273.5,t)
 target=V((.42125+.00731*slide-.00045*slide*(1.-slide),-.21065+.01015*slide,.2679-.0004*slide))
 reach=M(((.7915691,-.0256044,.610543),(-.6101889,-.0870446,.7874597),(.032982,-.9958753,-.0845254))).to_quaternion()
 wrist=start.lerp(target,action)
 wrist.z+=.183*action*(1.-action)
 return wrist,hand.slerp(reach,action),mix(LOOSE,TAB,action)
