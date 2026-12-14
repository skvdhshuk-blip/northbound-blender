"""Fit the webbing around the baked shoulder poses. Keep the grip under the hand."""
from math import exp
from mathutils import Vector as V
def shape(mio,suited=False):
 sign=1 if mio else -1
 if mio:
  zy=[(-26,-31),(28,-50),(81,-72),(127,-83),(178,-89),(234,-95),(289,-98),(324,-102),(360,-97),(400,-53),(435,-13),(465,10),(479,45),(485,83),(504,163)]
 else:
  zy=[(-26,-31),(48,-53),(127,-79),(178,-86),(234,-112),(301,-100),(360,-82),(400,-62),(439,-37),(468,-18),(495,2),(518,26),(533,62),(539,107),(545,181)]
 if suited:
  zy=[(-26,-128),(30,-159),(79,-164),(140,-164),(225,-155),(263,-144),(302,-132),(340,-113),(375,-100),(409,-81),(442,-55),(469,-24),(497,-5),(516,38),(526,121)]
 path=[]
 for h,y in zy:
  x=-191.+.705*h if mio else -191.+.671*h
  if suited:
   # The wider suit and pleated trousers move the latch outboard.
   x-=83.0*max(0.,min(1.,1.-h/250.))**1.36
   y-=3.0*max(0.,1.-abs(h-104.)/142.)
  path.append(V((x*sign,y,h))*.001)
 path.extend((V((sign*.245,.327,.547)),V((sign*.293,.372,.598)),V((sign*.32,.407,.607))))
 verts=[]
 for i,p in enumerate(path):
  along=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
  width=V((.818,0.,-sign*.57*max(0.,min(1.,(.47-p.z)/.086))))
  cross=(width-along*along.dot(width)).normalized()*.022
  verts.extend((p-cross,p-V((0,.0018,0)),p+cross))
 return verts
def seam(ob,mio,verts):
 me=ob.data;keys=me.shape_keys.key_blocks
 grip_offset=[0,-.003,-.011,-.018,-.027,-.036,-.042,-.04,-.035,-.032,-.02,-.005,0,0,0,0,0,0]
 if mio:grip=ob.shape_key_add(name='Holding strap',from_mix=False)
 for k,v in enumerate(verts):
  pull=exp(-((v.z-.335)/.089)**2)
  keys['Slack'].data[k].co=v+V((-.01,-.041,0))*pull
  if mio:grip.data[k].co=v+V((0,grip_offset[k//3],0))
 if mio:
  for f,x in ((1030.31,0),(1030.69,1),(1094.31,1),(1094.69,0),(2061.31,0),(2061.69,1),(2125.31,1),(2125.69,0)):
   grip.value=x;grip.keyframe_insert(data_path='value',frame=f)
 me.update()
