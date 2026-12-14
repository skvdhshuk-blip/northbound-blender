from stage import *
from drive import rise
T=M.Translation

# Door-local metres at the front hinge. Her free right hand comes over the pull.
TAKE=(
 (0.10095, 0.82097, 0.33227),
 (-0.02865, 0.40391, -0.12087),
 (0.22084, 0.49179, 0.23273, 0.18628, 0.81695, 0.25192, 0.20499, 0.54634, 0.21901, 0.19263, 0.13666, 0.15699),
 (0.067294, 0.010502, -0.040664, -0.120634),
 (0.292644, 0.087556, -0.278979, 0.06844, -0.027926, 0.296253, -0.006438, 0.083895, 0.171708),
)
LIFT=(
 (0.10195, 0.82094, 0.33643),
 (-0.01933, 0.37263, -0.08727),
 (0.16511, 0.44176, 0.1701, 0.14523, 0.71465, 0.04426, 0.14561, 0.49337, 0.13898, 0.15674, 0.08094, 0.12981),
 (0.069815, 0.00062, -0.043524, -0.119548),
 (0.259761, 0.068609, -0.298705, 0.096364, -0.017799, 0.340056, -0.0184, 0.042713, 0.17196),
)
def release(t):
 return ramp(84.225,84.454,t)
def stroke(x,y,z):
 if not .197<z<.225:return 0.
 return .011*clip((y-.772)/.026)*clip((.884-y)/.021)*clip((x-.021)/.005)
def latch_key(door):
 handle=next(o for o in door.children if o.name.startswith('Object_8.'))
 handle.shape_key_add(name='Basis')
 shape=handle.shape_key_add(name='Outside handle')
 for pt in shape.data:pt.co.x+=stroke(*pt.co)
 return shape
def opening(t):
 return .427*ramp(84.36,85.91,t)
def approach(t):
 opened=opening(t)
 local=T((.826,-.872,.609))@Rz(-rad(57)*opened)
 p=ramp(81.83,84.10,t)
 start=V((2.343,.068,.884))
 pos=start.lerp(local@V((.377,.70,.275)),p)
 facing=-1.247-(.5*pi-1.247)*ramp(82.,83.713,t)-rad(57)*opened
 step=.688*rise(81.86,82.59,83.31,84.065,t)+.252*rise(84.39,84.946,85.56,86.2,t)
 return T(pos)@Rz(facing),local,step,.42*ramp(83.26,84.068,t)
def pull(m,t,goal,base,curl):
 reach=ramp(83.462,84.176,t)
 hold=ramp(83.422,84.18,t)
 progress=release(t)
 point,pose,flex,spread,thumb=[tuple(x+(y-x)*progress for x,y in zip(start,end)) for start,end in zip(TAKE,LIFT)]
 point=V(point)
 posture=Euler(pose,'XYZ').to_matrix()@M(((0,0,1),(0,-1,0),(1,0,0)))
 high=rise(83.58,83.966,84.00,84.176,t)
 aim=m@(point+V((.04,0,.039))*high)
 hand=(m.to_3x3()@posture).to_quaternion()
 def blend(a,b):return tuple(x+(y-x)*hold for x,y in zip(a,b))
 loose=[curl*k for k in (.592,.847,.416,.746,.934,.482,.874,1.07,.54,.975,1.21,.61)]
 digits=(blend(loose,flex),blend((.041,.008,-.029,-.094),spread),blend((.116,.241,-.112,0.,.217,.046,0.,.137,.007),thumb))
 return goal.lerp(aim,reach),base.slerp(hand,reach),digits
