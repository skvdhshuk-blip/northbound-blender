"""Windshield polarisation and a damp film following the saltwater on the cheek."""
import bpy as b
import numpy as np
from math import pi
D=b.data
def make(t,kind,x,y,**props):
 n=t.nodes.new('ShaderNode'+kind)
 n.location=(x,y)
 for k,v in props.items():setattr(n,k,v)
 return n
def plug(t,val,s):
 if isinstance(val,b.types.NodeSocket):t.links.new(val,s)
 else:s.default_value=val
def calc(t,op,a,c,x,y):
 n=make(t,'Math',x,y,operation=op)
 plug(t,a,n.inputs[0]);plug(t,c,n.inputs[1]);return n.outputs[0]
def animate(port,f,v):
 port.default_value=v;port.keyframe_insert(data_path='default_value',frame=f)
def glass(scale):
 t=D.materials['AE86 | wet glass'].node_tree
 bs=t.nodes['Principled BSDF']
 color=bs.inputs['Base Color']
 old=tuple(color.default_value)
 for f,k in [(650.31,1.),(650.69,scale),(745.31,scale),(745.69,1.)]:
  animate(color,f,tuple(q*k for q in old[:3])+(1.,))
def moisture():
 bead=next(o for o in D.objects['Single tear'].children if o.name.startswith('Bead'))
 shine=next(o for o in D.objects['Single tear'].children if o.name.startswith('Catchlight'))
 # Cross-section flattens against the cheek and tapers toward the upper edge.
 for v in bead.data.vertices:
  z=v.co.z/.00282
  taper=1.-.49*max(z,0.)+.056*min(0.,z)
  v.co.x=v.co.x*.902*taper-.000175*max(0.,z)
  v.co.y*=.79*taper
  if z>0:v.co.z+=.00153*z*z
 bead.data.update();bead.visible_shadow=False
 shine.scale=(.64,.46,.91);shine.location=(.00052,-.00092,.000485);shine.visible_shadow=False
 t=bead.active_material.node_tree
 bs=t.nodes['Principled BSDF']
 bs.inputs['Metallic'].default_value=0.
 bs.inputs['Roughness'].default_value=.061
 bs.inputs['Emission Strength'].default_value=.023
 bs.inputs['Emission Color'].default_value=(.82,.54,.35,1.)
 tr=make(t,'BsdfTransparent',190,-295)
 tr.inputs[0].default_value=(1.,.983,.962,1.)
 mix=make(t,'MixShader',460,50,label='Water film')
 mix.inputs[0].default_value=.408
 t.links.new(tr.outputs[0],mix.inputs[1]);t.links.new(bs.outputs[0],mix.inputs[2])
 out=t.nodes['Material Output'];out.location=(700,50);t.links.new(mix.outputs[0],out.inputs[0])
 # Store signed transverse distance on the deforming Meshy face. Body and hair stay dry.
 face=D.objects['Ren'];mesh=face.data
 points=np.empty(len(mesh.vertices)*3,dtype='f')
 mesh.vertices.foreach_get('co',points);x,y,z=points.reshape(-1,3).T
 u=(1.5911-z)/.065
 dx=x-(.0305+.0093*u+.0027*np.sin(pi*u))
 valid=(y<-.033)&(y>-.13)&(x>.008)&(x<.068)
 data=np.stack([dx,u,valid.astype('f')],axis=1)
 attr=mesh.attributes.new('tear_route','FLOAT_VECTOR','POINT')
 attr.data.foreach_set('vector',data.ravel());mesh.update()
 t=mesh.materials[0].node_tree;bs=t.nodes['Principled BSDF']
 sep=make(t,'SeparateXYZ',-2040,1420)
 a=make(t,'Attribute',-2260,1420,attribute_name=attr.name)
 t.links.new(a.outputs['Vector'],sep.inputs[0]);d,u,allowed=sep.outputs
 amt=make(t,'Value',-2030,1130,label='Tear front').outputs[0]
 animate(amt,5999,-1.)
 for f in range(6004,6160,2):
  q=min(1.,max(0.,((f-1)/24.-252.08)/4.754))
  animate(amt,f,q*q*(3.-2*q))
 animate(amt,6245,-1.)
 side=calc(t,'ABSOLUTE',d,0.,-1830,1550)
 width=make(t,'MapRange',-1610,1530,interpolation_type='SMOOTHERSTEP')
 for i,v in enumerate((side,.00014,.00098,1.,0.)):plug(t,v,width.inputs[i])
 on=calc(t,'GREATER_THAN',u,.003,-1800,1190)
 behind=calc(t,'LESS_THAN',u,amt,-1810,1000)
 mask=calc(t,'MULTIPLY',calc(t,'MULTIPLY',allowed,on,-1580,1200),behind,-1360,1190)
 wet=calc(t,'MULTIPLY',mask,width.outputs[0],-1120,1390)
 col=bs.inputs['Base Color'];src=col.links[0].from_socket
 mix=make(t,'MixRGB',-252,1275,blend_type='MULTIPLY')
 for i,v in enumerate((wet,src,(.901,.89,.87,1.))):plug(t,v,mix.inputs[i])
 plug(t,mix.outputs[0],col)
 coat=bs.inputs['Coat Weight'];original=coat.links[0].from_socket
 film=calc(t,'MULTIPLY',wet,.94,-817,1440)
 plug(t,calc(t,'MAXIMUM',original,film,-494,1460),coat)
 ridge=make(t,'Bump',-274,1640)
 for k,v in [('Strength',.93),('Distance',.00017),('Height',wet)]:plug(t,v,ridge.inputs[k])
 plug(t,ridge.outputs['Normal'],bs.inputs['Coat Normal'])
 return bead
EV={10:1.11,35:.50,52:.18,53:.10,55:.58,56:.4,57:.68,58:.25,59:.76,60:.30,62:1.07,63:.85,77:1.11}
def grade():
 # Protect the blacks on the empty seat and retain separation in the night chase.
 s=b.context.scene
 starts=sorted(m.frame for m in s.timeline_markers)+[s.frame_end+1]
 for n,(a,z) in enumerate(zip(starts,starts[1:]),1):
  s.view_settings.exposure=EV.get(n,0.)
  for f in (a-.285,z-1+.285):
   s.view_settings.keyframe_insert(data_path='exposure',frame=f)
def refine():
 glass(.107)
 moisture()
 grade()
