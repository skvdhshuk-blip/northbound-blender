"""Vehicle prep, cabin lighting, procedural glass, signals and rig."""
from stage import *
import bmesh
from drive import shift
def prune(o,mask):
 bm=bmesh.new();bm.from_mesh(o.data)
 doomed=[v for v in bm.verts if not mask(*v.co)]
 if doomed:bmesh.ops.delete(bm,geom=doomed,context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
def separate(o,mask):
 dup=o.copy();dup.data=o.data.copy();o.users_collection[0].objects.link(dup)
 prune(dup,mask);prune(o,lambda *p:not mask(*p))
 return dup
def relocate(o,par,p=(0,0,0)):
 o.parent=par;o.matrix_parent_inverse=I;o.matrix_basis=I.copy();o.data.transform(M.Translation(-V(p)))
def read(name,sc,par,offset=(0,0,0)):
 before=set(D.objects);b.ops.import_scene.gltf(filepath=str(A/(name+'.glb')),import_pack_images=True)
 b.context.view_layer.update()
 add=set(D.objects)-before
 meshes=sorted([o for o in add if o.type=='MESH'],key=lambda o:o.name)
 worlds={o:sc@M.Translation(offset)@o.matrix_world for o in meshes}
 for o in meshes:
  o.data.transform(worlds[o]);relocate(o,par)
  for c in list(o.users_collection):c.objects.unlink(o)
  par.users_collection[0].objects.link(o)
 for o in add-set(meshes):D.objects.remove(o,do_unlink=True)
 return meshes
def emission_mask(m,col,level):
 t=m.node_tree;p=pbs(m)
 p.inputs['Emission Color'].default_value=rgba(col)
 p.inputs['Emission Strength'].default_value=level
 return p.inputs['Emission Strength']
def rain_glass(name,shade,amount=.05):
 m=lightfilm(name,shade,amount,.044);t=m.node_tree;bs=pbs(m)
 local=coords(t)
 flow=node(t,'Mapping',-1624,-411);assign(t,flow,Vector=local)
 for f,p in [(1,(0.,0.,0.)),(7062,(.015,.031,.766))]:valkey(flow.inputs['Location'],p,f)
 co=flow.outputs[0]
 co=socket(t,'VectorMath',co,(1.,1.,.72),x=-1020,y=-70).outputs[0];co.node.operation='MULTIPLY'
 n=node(t,'TexVoronoi',-845,-170);assign(t,n,Scale=107.,Randomness=1.,Vector=co)
 q=noise(t,co,22,2,.54,-800,-550)
 # Irregular condensate, most drops below a 2 mm radius.
 d=op(t,'MULTIPLY_ADD',q,-.49,n.outputs[0],x=-576,y=-320)
 s=node(t,'MapRange',-380,-300);s.clamp=True;s.interpolation_type='SMOOTHERSTEP'
 for i,v in enumerate([d,-.17,-.045,1.,0.]):link(t,v,s.inputs[i])
 wet=node(t,'Value',-370,-560,label='Rainfall')
 wet.outputs[0].default_value=0.
 a=op(t,'MULTIPLY',wet.outputs[0],s.outputs[0],x=-170,y=-410)
 if name.startswith('AE86'):
  # The exact same spindle angles drive both rubber blades and the clear arcs.
  sweep=node(t,'Value',-1982,-901,label='Linkage');sweep.name='Sweep'
  parts=node(t,'SeparateXYZ',-2080,-1282);link(t,local,parts.inputs[0])
  ox,oy,oz=parts.outputs
  dy=op(t,'MULTIPLY_ADD',oy,.854,op(t,'MULTIPLY_ADD',oz,.51,.215,x=-1840,y=-1440),x=-1592,y=-1230)
  for j,px in enumerate([-.02,.531]):
   y0=-970-j*535
   dx=op(t,'SUBTRACT',px,ox,x=-1398,y=y0)
   angle=op(t,'ARCTAN2',dy,dx,x=-1126,y=y0)
   mag=op(t,'MULTIPLY_ADD',dx,dx,op(t,'MULTIPLY',dy,dy,x=-1228,y=y0-191),x=-921,y=y0-205)
   inarc=op(t,'MULTIPLY',op(t,'LESS_THAN',angle,1.47,x=-887,y=y0),op(t,'GREATER_THAN',angle,.188,x=-877,y=y0-94),x=-681,y=y0)
   cleared=op(t,'MULTIPLY',inarc,op(t,'LESS_THAN',mag,.279,x=-692,y=y0-175),x=-487,y=y0-131)
   delta=op(t,'ABSOLUTE',op(t,'SUBTRACT',angle,sweep.outputs[0],x=-937,y=y0-354),None,x=-661,y=y0-339)
   clean=op(t,'MULTIPLY',cleared,op(t,'MULTIPLY_ADD',delta,-.358,.914,x=-476,y=y0-338),x=-269,y=y0-178)
   a=op(t,'MULTIPLY',a,op(t,'SUBTRACT',1.0,clean,x=-64,y=y0-212),x=144,y=y0-46)
 h=node(t,'Bump',-13,-470);assign(t,h,Height=a,Strength=.87,Distance=.0017)
 link(t,h.outputs[0],bs.inputs['Normal'])
 fres=next(z for z in t.nodes if z.type=='LAYER_WEIGHT');link(t,h.outputs[0],fres.inputs['Normal'])
 mx=next(z for z in t.nodes if z.type=='MIX_SHADER')
 g=node(t,'NewGeometry',-1140,655)
 dt=node(t,'VectorMath',-830,700,operation='DOT_PRODUCT')
 link(t,h.outputs[0],dt.inputs[0]);link(t,g.outputs['Incoming'],dt.inputs[1])
 d=op(t,'ABSOLUTE',dt.outputs['Value'],None,x=-610,y=700)
 r=op(t,'POWER',op(t,'SUBTRACT',1.,d,x=-425,y=640),4.,x=-225,y=635)
 reflection=op(t,'MULTIPLY_ADD',r,.45,amount*.76,x=0,y=620)
 link(t,reflection,mx.inputs[0])
 refraction=node(t,'BsdfRefraction',180,-210)
 assign(t,refraction,Color=(.87,.96,.97,1),IOR=1.335,Roughness=.088,Normal=h.outputs[0])
 tr=next(z for z in t.nodes if z.type=='BSDF_TRANSPARENT')
 sq=socket(t,'MixShader',a,tr.outputs[0],refraction.outputs[0],460,-120)
 link(t,sq.outputs[0],mx.inputs[1]);mx.location=(720,70);t.nodes.get('Material Output').location=(930,70)
 return m,wet.outputs[0]
def paint(m,col,wet=False):
 bs=pbs(m);t=m.node_tree
 assign(t,bs,Base_Color=rgba(col),Metallic=.38 if not wet else .72,Roughness=.222 if not wet else .164,Coat_Weight=.55,Coat_Roughness=.105)
 # Thin orange peel on the clear coat.
 h=noise(t,coords(t),385,2.5,.61)
 n=node(t,'Bump',-185,-250);assign(t,n,Height=h,Distance=.000028,Strength=.55)
 link(t,n.outputs[0],bs.inputs['Coat Normal'])
def plate(root,sedan=False,front=False):
 white=surface('Enamel number plates',(.7,.74,.68),.29,.36,.075)
 green=surface('Vehicle registration',(.004,.047,.029),.38)
 side=-1 if front else 1
 y=(-2.36 if front else 2.28) if sedan else (-2.112 if front else 2.046)
 h=(.453 if front else .669) if sedan else (.388 if front else .647)
 pa=obj('Gunma | private',pos=(0,y,h),parent=root,rot=(0,0,pi if not front else 0))
 box('plate rim',(0,.008,0),(.347,.027,.177),surface('Bumper inset',(.008,.012,.015),.25,.06),pa,.009)
 box('Plate',(0,-.008,0),(.333,.007,.166),white,pa,.003)
 lettering('Region','群馬  ３３' if sedan else '群馬  ５５',(0,-.013,.048),.15,green,pa,stretch=1.21)
 lettering('Number','さ  28-47' if sedan else 'ゆ  07-21',(-.001,-.013,-.027),.29,green,pa,stretch=1.28)
 for x in (-.116,.116):rod('Bolt',(x,-.02,.053),(x,-.011,.053),.007,green,pa,n=6)
def dash(parent):
 # Tangible, illuminated tachometer in the instrument binnacle.
 mask=surface('Bakelite',(.005,.007,.009),.38,.12)
 bright=surface('Instrument ink',(.76,.68,.5),.43,.04,1.4,(1,.52,.19))
 red=surface('Red range',(.52,.018,.003),.44,0,1.45,(1,.04,.005))
 marks=surface('Copper pip',(.285,.24,.165),.37,.2,.74)
 cluster=obj('Optitron',pos=(-.365,-.524,.787),parent=parent,rot=(rad(-18),0,pi))
 box('Lens frame',(0,.015,-.002),(.333,.041,.126),mask,cluster,.019)
 needles=[]
 for dial,x in enumerate((-.072,.065)):
  ring=obj('Tachometer' if dial==0 else 'Speedometer',pos=(x,-.011,0),parent=cluster)
  rod('Rim',(0,.002,0),(0,-.005,0),.057,marks,ring,n=72)
  rod('Dial',(0,-.005,0),(0,-.007,0),.056,mask,ring,n=72)
  batch=Batch()
  for i in range(46):
   a=rad(-132+264*i/45);factor=1. if i%5==0 else .55
   batch.box((.049*sin(a),-.0077,.049*cos(a)),(.00135*factor,.0007,.007*factor),red if i>=38 and dial==0 else bright,Ry(a).to_3x3())
   if i%5==0:
    lettering('Digit',str(i//5 if dial==0 else i*4),(.038*sin(a),-.0082,.038*cos(a)),.0087 if dial==0 else (.015 if i>20 else .0104),bright,ring,depth=.0001)
  batch.finish('Cloisonné scale',ring)
  lettering('Unit','x1000 r/min' if dial==0 else 'km/h',(0,-.009,.017),.033 if dial==0 else .02,marks,ring,depth=.0001)
  if dial==1:
   box('Odometer case',(0,-.0081,-.022),(.047,.002,.011),marks,ring,.001)
   for k,digit in enumerate('086721'):
    box('Drum',((k-2.5)*.0071,-.0092,-.022),(.00683,.001,.009),mask,ring)
    lettering('Distance',digit,((k-2.5)*.0071,-.0099,-.022),.0083,bright,ring,depth=.00004)
  needle=obj('Sweep',pos=(0,-.010,0),parent=ring)
  box('Needle',(0,0,.018),(.0019,.0012,.056),red,needle,.00035)
  rod('Boss',(0,-.002,0),(0,-.005,0),.005,marks,needle)
  needles.append(needle)
 return needles
def seat(parent,sgn):
 leather=weather('Saddle leather',(.073,.044,.032),.44,.04,105,.16,.00042)
 piping=surface('Chestnut stitch',(.187,.101,.047),.455)
 seat=obj('Leather bucket',pos=(sgn*.401,.026,.48),parent=parent)
 box('Padded seat',(0,-.1,-.038),(.517,.55,.166),leather,seat,.064)
 box('Backrest',(0,.236,.233),(.5,.16,.66),leather,seat,.069,(-.205,0,0))
 for a in [-1,1]:
  rod('Headrest post',(a*.094,.29,.49),(a*.094,.324,.68),.009,piping,seat)
  box('Bolster',(.206*a,.168,.196),(.093,.172,.516),leather,seat,.034,(-.192,0,0))
  wire('Double welt',[(.137*a,.102,.07),(.145*a,.132,.19),(.138*a,.158,.32),(.143*a,.18,.45)],.0016,piping,seat)
 box('Head restraint',(0,.331,.628),(.34,.166,.206),leather,seat,.071,(-.14,0,0))
 for height in [.117,.19,.263,.34,.418]:
  box('Stitched pleat',(0,.098+height*.208,height),(.312,.052,.078),leather,seat,.024,(-.194,0,0))
def sedan_controls(parts,turn):
 # Separate the stock rim by loose part. The left-hand column, trim and binnacle
 # belong to this assembly, not to the passenger door or passenger footwell.
 count=0;rim=0
 for ob in parts:
  if ob.name not in ('Object_7','Object_9','Object_10'):continue
  me=ob.data;bm=bmesh.new();bm.from_mesh(me)
  seen=set();removed=[];control=[]
  for v in bm.verts:
   if v in seen:continue
   seen.add(v);piece=[v]
   for p in piece:
    for edge in p.link_edges:
     q=edge.other_vert(p)
     if q not in seen:seen.add(q);piece.append(q)
   box=np.array([p.co[:] for p in piece])
   lo=box.min(0);hi=box.max(0)
   if np.all(lo>(.115,-.732,.668)) and np.all(hi<(.506,-.473,1.033)):
    removed.extend(piece)
    if ob.name=='Object_9':control.extend(piece)
   elif np.all(lo>(.0,-.79,.83)) and np.all(hi<(.562,-.669,1.01)) and len(piece)>300:
    for p in piece:p.co.x-=.685
  if control:
   allowed={p.index for p in control}
   datablock=me.copy()
   detail=obj('Original W123 wheel',datablock,parent=turn)
   wheel=bmesh.new();wheel.from_mesh(datablock)
   bmesh.ops.delete(wheel,geom=[p for p in wheel.verts if p.index not in allowed],context='VERTS')
   wheel.to_mesh(datablock);wheel.free()
   datablock.transform(Rx(-.384)@M.Translation((-.310,.556,-.850)))
   rim+=len(datablock.vertices)
  if removed:bmesh.ops.delete(bm,geom=removed,context='VERTS')
  count+=len(removed)
  bm.to_mesh(me);bm.free();me.update()
 log('RHD',rim,count)
 assert rim==2691 and count==2821
def mb_cabin(par):
 ebony=surface('Cabin ebony',(.014,.013,.013),.5)
 chrome=surface('Interior nickel',(.44,.47,.46),.21,.88)
 elm=weather('Veneer',(.162,.051,.014),.21,.21,46,.75,.00023)
 ash=surface('Parcel shelf',(.044,.042,.04),.7)
 for side in (-1,1):
  seat(par,side)
  box('Door card',(side*.746,-.043,.692),(.095,1.926,.443),ebony,par,.056)
  box('Walnut',(side*.703,-.03,.827),(.043,1.9,.054),elm,par,.012)
  box('Door pull',(side*.678,.061,.767),(.03,.234,.032),chrome,par,.01)
  box('B pillar',(side*.71,.164,1.12),(.065,.099,.5),ebony,par,.02,(0,-.259*side,0))
  box('Rear headrest',(side*.362,1.21,.969),(.30,.145,.20),ebony,par,.056)
 box('Rear shelf',(0,1.25,.838),(1.46,.68,.146),ash,par,.045)
 box('Rear sofa',(0,.95,.647),(1.46,.262,.502),ebony,par,.089)
 box('Console',(0,-.242,.453),(.25,.9,.4),ebony,par,.035)
 box('Dashboard',(0,-.913,.753),(1.606,.597,.309),ebony,par,.062)
 box('Dashboard veneer',(0,-.606,.748),(1.52,.067,.097),elm,par,.018)
 box('Black carpet',(0,.09,.223),(1.55,2.38,.06),ebony,par)
 box('Headliner',(0,.19,1.346),(1.224,1.222,.031),ash,par,.029)
 direction=obj('Steering shaft',pos=(-.402,-.404,.833),parent=par,rot=(.384,0,0))
 rod('Column',(-.402,-.728,.714),(-.402,-.405,.833),.047,ebony,par,32,.037,.002)
 return direction
def fluted(optic,head=False):
 # Fluted moulded glass diffuses the bulb across the reflector.
 m=optic.node.id_data;t=m
 bs=optic.node
 axis=node(t,'SeparateXYZ',-1540,-468);link(t,coords(t),axis.inputs[0])
 x=axis.outputs['X'];z=axis.outputs['Z']
 grid=op(t,'MULTIPLY',x,771.,x=-1263,y=-315)
 flute=op(t,'SINE',grid,None,x=-1062,y=-369)
 bands=op(t,'SINE',op(t,'MULTIPLY',z,1096. if not head else 348.,x=-1272,y=-746),None,x=-1061,y=-732)
 emboss=op(t,'MULTIPLY_ADD',flute,.31,op(t,'MULTIPLY_ADD',bands,.19,.5,x=-857,y=-718),x=-662,y=-524)
 shine=op(t,'POWER',emboss,.92,x=-431,y=-663)
 if head:
  ax=op(t,'SUBTRACT',op(t,'ABSOLUTE',x,None,x=-1342,y=-996),.51,x=-1125,y=-915)
  dz=op(t,'SUBTRACT',z,.069,x=-1123,y=-1216)
  radial=op(t,'MULTIPLY_ADD',ax,ax,op(t,'MULTIPLY',dz,dz,x=-921,y=-1187),x=-717,y=-983)
  hot=op(t,'DIVIDE',.672,op(t,'MULTIPLY_ADD',radial,706.,1.,x=-509,y=-964),x=-311,y=-980)
  shine=op(t,'ADD',op(t,'MULTIPLY_ADD',shine,.271,.025,x=-226,y=-671),hot,x=-8,y=-754)
  tint=(1.,.736,.405,1.)
 else:
  shine=op(t,'MULTIPLY_ADD',shine,.672,.314,x=-232,y=-520)
  tint=bs.inputs['Emission Color'].links[0].from_socket if bs.inputs['Emission Color'].is_linked else tuple(bs.inputs['Emission Color'].default_value)
 link(t,blend(t,1.,tint,shine,'MULTIPLY',x=-126,y=-381),bs.inputs['Emission Color'])
 bump(t,bs,emboss,.00035,.453)
 return optic
def adjust_lenses(o,col,s):
 m=o.data.materials[0]
 if m.users>1:m=m.copy();o.data.materials[0]=m
 bs=pbs(m)
 if bs is not None:
  t=m.node_tree
  for k in ('Alpha','Roughness','Metallic','Transmission Weight'):
   for ln in list(bs.inputs[k].links):t.links.remove(ln)
  assign(t,bs,Alpha=1.,Roughness=.235,Metallic=.26,Transmission_Weight=.0)
  src=bs.inputs['Base Color']
  if src.links:
   rgb=src.links[0].from_socket
   link(t,blend(t,.80,rgb,rgba(col),'MULTIPLY',-190,-180),bs.inputs['Emission Color'])
  else:bs.inputs['Emission Color'].default_value=rgba(col)
  bs.inputs['Emission Strength'].default_value=s
  return bs.inputs['Emission Strength']
 return None
class Car:
 def __init__(self,mb=False):
  self.mb=mb;name='W123' if mb else 'AE86'
  group(name+' • drivetrain and shell')
  self.base=obj(name+' | trajectory')
  self.body=obj('Suspension',parent=self.base)
  self.axles={};self.wheels={};self.steer=None;self.front=[];self.rear=[];self.signals=[];self.flares=[]
  self.headlight=[];self.tail=[];self.wipers=[];self.needles=[];self.extras=[]
  self.glass,self.rain=rain_glass(name+' | wet glass',(.81,.88,.90) if mb else (.93,.956,.95),.061 if mb else .043)
  for a in [-1,1]:
   for front in [True,False]:
    ident=(a,front);x=a*(.724 if mb else .7126)
    y=(-1.575 if front else 1.253) if mb else (-1.231 if front else 1.169)
    z=(.324 if front else .306) if mb else .310
    self.axles[ident]=obj('Knuckle',pos=(x,y,z),parent=self.base)
    self.wheels[ident]=obj('Driven' if not front else 'Free rolling',parent=self.axles[ident])
  if mb:self.w123()
  else:self.trueno()
  plate(self.body,mb,True);plate(self.body,mb,False)
  for a in [-1,1]:
   x=.52*a;yl=-2.258 if mb else -2.009;zl=.667 if mb else .73
   l=lamp('Halogen','SPOT',(x,yl,zl),(1,.82,.56),175,.096,(x*3,-10,.1),self.body,True,44);self.front.append(l)
   l=lamp('Tail spill','AREA',(.525*a,2.309 if mb else 2.08,.653),(1,.013,.003),1.6,.31,(.52*a,3.7,-.5),self.body,True);self.rear.append(l)
  # Card lights, rigged outside the windscreen, for the on-board shots.
  self.board=lamp('Dashboard practical','AREA',(0,-.3,.914),(.47,.708,.72),.2,.4,(-.22,.201,1.068),self.body,False)
  self.board.visible_glossy=False;self.board.visible_camera=False
  self.fill=lamp('Window bounce','AREA',(.39,-1.114,1.45),(1,.81,.58),6.,1.1,(0,.04,1),self.body,False)
  self.fill.visible_camera=False;self.fill.visible_glossy=False
  self.rim=lamp('Streetlight sweep','AREA',(-1.22,.0,1.55),(1,.42,.16),1.,.69,(-.14,.06,1.04),self.body,False)
  self.rim.visible_camera=False;self.rim.visible_glossy=False
 def rear_lenses(self,part,col):
  # Re-use the real wraparound diffuser. Split the two amber sections in lamp space.
  src=adjust_lenses(part,col,6)
  bs=src.node;t=bs.id_data
  axes=node(t,'SeparateXYZ',-1700,920)
  link(t,coords(t),axes.inputs[0])
  signal=node(t,'Value',-1050,1040,label='Stop and tail').outputs[0]
  self.tail.append(signal)
  tint=bs.inputs['Emission Color']
  c=tint.links[0].from_socket if tint.is_linked else tuple(tint.default_value)
  edge=.656 if self.mb else .596
  for side in [-1,1]:
   mask=op(t,'LESS_THAN' if side<0 else 'GREATER_THAN',axes.outputs['X'],side*edge,x=-1380,y=420+side*230)
   bulb=node(t,'Value',-1150,610+side*230,label='Turn R' if side<0 else 'Turn L').outputs[0]
   self.signals.append(bulb)
   delta=op(t,'SUBTRACT',bulb,signal,x=-850,y=810+side*160)
   signal=op(t,'MULTIPLY_ADD',mask,delta,signal,x=-622+side*115,y=525)
   c=blend(t,mask,c,(1.,.185,.003,1.),x=-721+side*115,y=320)
  link(t,c,tint);link(t,signal,src)
  fluted(src)
 def trueno(self):
  par=self.body
  # Dimensions calibrated with Toyota's original 4205 mm / 2400 mm data.
  sc=M.Translation((0,0,-.006))@M.Diagonal((.00994,.010046,.01037,1.))
  parts=read('trueno',sc,par)
  paint(D.materials['Primary'],(.755,.771,.738))
  paint(D.materials['Secondary'],(.022,.023,.025))
  self.steer=obj('Steering axis',pos=(-.3647,-.30983,.78612),parent=par,rot=(.314506,0,0))
  self.turn=obj('Wheel turn',parent=self.steer)
  self.gear=obj('T50 gearshift',pos=(0,-.341,.457),parent=par)
  self.hoods=obj('Retracting headlamps',pos=(0,-1.774,.655),parent=par)
  for o in parts:
   n=o.name;mat=o.data.materials[0].name
   if n[:2] in ['FL','FR','RL','RR'] and n[2]=='_':
    a=(1 if n[1]=='L' else -1,n[0]=='F');ax=self.axles[a]
    relocate(o,ax if 'Caliper' in n else self.wheels[a],ax.location)
    for v in o.data.vertices:v.co.z=(v.co.z/1.037-.01145)*1.0047
   elif n.startswith('SteeringWheel'):
    relocate(o,self.turn,self.steer.location)
    o.data.transform(Rx(-.314506))
   elif n.startswith('Headlights_'):
    relocate(o,self.hoods,self.hoods.location)
    if mat=='LampCovers':self.headlight.append(fluted(adjust_lenses(o,(1,.83,.53),35),True))
   elif n.startswith('Interior_Interior') and mat in ['InteriorPlastic','Interior']:
    prune(o,lambda x,y,z:not(abs(x)<.106 and -.21<y<-.112 and 1.13<z<1.238))
    lever=separate(o,lambda x,y,z:abs(x)<.033 and -.374<y<-.276 and .452<z<.575)
    relocate(lever,self.gear,self.gear.location)
   elif mat=='LicensePlate':
    D.objects.remove(o,do_unlink=True);continue
   elif mat=='Windows':
    o.data.materials[0]=self.glass;o.visible_shadow=False
   elif mat=='LampCovers':
    back=separate(o,lambda x,y,z:y>0)
    self.rear_lenses(back,(1,.03,.006));adjust_lenses(o,(1,.36,.091),.33)
   elif mat=='Mirror':
    o.data.materials[0]=surface('Wing mirrors',(.78,.79,.78),.036,.97)
  # Satin cap, engraved T50 gate and leather grip.
  knob=obj('Five speed insert',pos=(0,.0365,.092),parent=self.gear,rot=(-.259,0,0))
  leather=surface('Gear lever leather',(.043,.032,.028),.35,.04,Coat_Weight=.27)
  satin=surface('Gear lever cap',(.318,.293,.25),.32,.679)
  etch=surface('Gear engraving',(.012,.011,.01),.663)
  ball('Lever grip',(0,0,-.007),(.0218,.022,.0287),leather,knob,36)
  rod('Cap',(0,0,.012),(0,0,.022),.0168,satin,knob,48,.0156,.0016)
  box('Gate',(0,0,.02204),(.017,.00079,.00016),etch,knob)
  for ix,k in enumerate((1,0,-1)):
   box('Gate',(k*.0085,0,.02204),(.00073,.0081,.00016),etch,knob)
   for j in (0,1):
    lettering('Gear','135'[ix] if j==0 else '24R'[ix],(k*.0085,j*.0158-.0079,.02209),.00261,etch,knob,rot=(0,0,pi),depth=.00006)
  # A real rear view mirror. Reflection changes under camera moves.
  chrome=surface('Mirror silver',(.76,.78,.82),.019,1.)
  plastic=surface('PVC',(.012,.013,.016),.372,.15)
  mir=obj('Rear view mirror',pos=(.008,-.174,1.171),parent=par,rot=(.068,0,.201))
  self.mirror=mir
  box('Housing',(0,0,0),(.23,.029,.078),plastic,mir,.014)
  box('Silvered glass',(0,.015,0),(.216,.004,.062),chrome,mir,.0019)
  rod('Bracket',(0,-.031,.09),(0,-.011,.019),.008,plastic,mir)
  # Blades pivot in the actual plane of the windscreen.
  for a in [-1,1]:
   base=V((-.02 if a<0 else .531,-.80,.919))
   joint=obj('Wiper motor',pos=base,parent=par,rot=(.535,0,0))
   pivot=obj('Wiper',parent=joint)
   rod('Arm',(0,0,0),(-.302,.064,.008),.0054,plastic,pivot)
   rod('Blade',(-.529,.078,-.002),(-.075,.081,-.002),.0067,plastic,pivot)
   self.wipers.append(pivot)
  self.needles=dash(par)
  # Small, physical analog vents and the passenger vent pointer.
  self.vent=obj('Passenger vent louver',pos=(.558,-.478,.743),parent=par)
  frame=surface('HVAC',(.023,.029,.034),.39,.16)
  box('HVAC',(0,-.018,0),(.121,.043,.066),frame,self.vent,.008)
  self.slat=obj('Outlet',parent=self.vent)
  for k in range(-3,4):
   box('Slat',(k*.014,.005,0),(.003,.01,.045),plastic,self.slat,.001)
  box('Tab',(0,.014,0),(.021,.014,.009),chrome,self.slat,.002)
  self.upholstery=surface('Seatbelt weave',(.017,.021,.022),.62)
 def w123(self):
  par=self.body
  parts=read('sedan',M.Scale(1.11,4),par,(0,0,.647))
  self.turn=mb_cabin(par);sedan_controls(parts,self.turn)
  for o in parts:
   n=o.data.materials[0].name
   if n in ('background','whitelight','license_plate'):
    D.objects.remove(o,do_unlink=True);continue
   if n=='window':
    o.data.materials[0]=self.glass;o.visible_shadow=False
   if n=='headlight':self.headlight.append(adjust_lenses(o,(1,.776,.457),18))
   if n=='tailight':self.rear_lenses(o,(1,.023,.001))
   if n=='body':o.data.materials[0]=surface('Obsidian',(.008,.011,.016),.164,.63,Coat_Weight=.62,Coat_Roughness=.09)
   if n=='chrome':o.data.materials[0]=surface('W123 chrome',(.655,.684,.754),.116,.96)
   if n=='blacktrim':
    o.data.materials[0]=surface('W123 seals',(.009,.01,.015),.37,.19)
    if o.name=='Object_9':D.objects['Original W123 wheel'].data.materials[0]=surface('Bakelite',(.026,.021,.019),.313,.105,Coat_Weight=.26)
   if n=='rough_silver':
    prune(o,lambda x,y,z:abs(x)<1.04 and z>=-.002)
    o.data.materials[0]=surface('W123 metal',(.47,.49,.53),.28,.72)
   if n=='tire' or o.name=='Object_18':
    for (sgn,front),wheel in self.wheels.items():
     ax=self.axles[sgn,front]
     sect=separate(o,lambda x,y,z:sgn*x>0 and (y<0)==front)
     relocate(sect,wheel,ax.location)
     if not front:sect.data.transform(M.Translation((0,.00035,-.00435)))
    D.objects.remove(o,do_unlink=True);continue
  # Tapered upright bonnet badge and radiator fin detail.
  nickel=D.materials['W123 chrome']
  anchor=V((0,-2.13,.934))
  wire('Star | ring',[anchor+V((.037*x,0,.037*z)) for x,z in circle(52)],.0026,nickel,par,True,False)
  for k in range(3):
   phi=k*pi*2/3
   rod('Spoke',anchor,anchor+V((.036*sin(phi),0,.036*cos(phi))),.0033,nickel,par,8,.0016)
  rod('Star foot',(0,-2.13,.833),(0,-2.13,.90),.006,nickel,par)
  for z in np.linspace(.579,.806,15):
   box('Radiator fin',(0,-2.249+(z-.58)*.112,z),(.502,.012,.0032),nickel,par)
  # Separate the glass and metal of the passenger door along the B pillar.
  self.door=obj('Front left door',pos=(.826,-.872,.609),parent=par)
  # Use the panel centre to retain the full frame and edge faces.
  for o in list(par.children):
   if o.type!='MESH' or not o.name.startswith('Object_') or len(o.data.polygons)==0:continue
   if o.data.materials[0].name not in ['W123 | wet glass','Obsidian','W123 seals','W123 chrome','W123 metal']:continue
   def belongs(x,y,z):return x>.55 and -.91<y<.183 and .382<z<1.347
   if not any(belongs(*v.co) for v in o.data.vertices):continue
   dup=o.copy();dup.data=o.data.copy();o.users_collection[0].objects.link(dup)
   for ob,door in [(dup,True),(o,False)]:
    bm=bmesh.new();bm.from_mesh(ob.data)
    del_faces=[f for f in bm.faces if belongs(*f.calc_center_median())!=door]
    bmesh.ops.delete(bm,geom=del_faces,context='FACES')
    bm.to_mesh(ob.data);bm.free();ob.data.update()
   relocate(dup,self.door,self.door.location)
  # Finished door edges and lining, rotating with the door.
  edge=surface('Interior seals',(.014,.012,.011),.5)
  box('Door thickness',(-.070,.531,.082),(.055,.93,.39),edge,self.door,.023)
  box('Door interior pull',(-.129,.49,.11),(.06,.24,.045),edge,self.door,.018)
 def move(self,base,dist,curvature,vel,acc,tm,wet,night,steer_extra=0.,brake=0.,signal=0,door=0,air=0,inside=False,f=None):
  # Local forward is -Y. Positive yaw curves to the left in driver coordinates.
  wb=2.828 if self.mb else 2.4
  steer=math.atan(wb*curvature)+steer_extra
  a=clip(curvature*vel*vel,-7.,7.)
  pose=xyz((0,0,.002*sin(dist*1.6)+.0014*cos(dist*4.3)-.002*abs(a)),(-acc*.0037,-a*.0061,0))
  place(self.base,base,f);place(self.body,pose,f)
  for (sgn,front),wheel in self.wheels.items():
   r=(.3267 if front else .3089) if self.mb else .3129
   ax=wheel.parent
   ax.rotation_euler.z=math.atan(math.tan(steer)/(1-sgn*.705*curvature)) if front else 0
   wheel.rotation_euler.x=dist/r
   if f!=None:key(ax,'rotation_euler',f=f);key(wheel,'rotation_euler',f=f)
  rot=-clip(steer*10.,-1.115,1.115)
  self.turn.rotation_euler.y=rot
  if f!=None:key(self.turn,'rotation_euler',f=f)
  if self.mb:
   self.door.rotation_euler.z=-door*rad(57)
   if f!=None:key(self.door,'rotation_euler',f=f)
  else:
   self.gear.rotation_euler.x=shift(tm);key(self.gear,'rotation_euler',f=f)
   self.slat.rotation_euler.z=air*rad(27)
   self.hoods.rotation_euler.x=.91*(1-night)
   self.hoods.location.z=.655+.043*(1-night)
   self.hoods.location.y=-1.774+.081*(1-night)
   if f!=None:key(self.slat,'rotation_euler',f=f);key(self.hoods,'rotation_euler','location',f=f)
   arc=1.32*wet*(.5-.5*cos(2*pi*tm/1.68))
   valkey(self.glass.node_tree.nodes['Sweep'].outputs[0],arc+.178,f)
   for o in self.wipers:
    o.rotation_euler.z=-arc
    if f!=None:key(o,'rotation_euler',f=f)
   gear=1 if vel<8 else 2 if vel<15 else 3 if vel<23 else 4
   rev=clip(vel*60/(.311*2*pi)*4.3*[1.,3.587,2.022,1.384,1.0][gear]+115*acc+31*sin(tm*26),920,7800)
   for q,val in zip(self.needles,(rev/9000,vel/50)):
    q.rotation_euler.y=rad(-132+264*val)
    if f!=None:key(q,'rotation_euler',f=f)
  valkey(self.rain,wet,f)
  for v in self.headlight:valkey(v,(22. if not self.mb else 29.)*night+.13,f)
  for v in self.tail:valkey(v,((5.3 if self.mb else 6.92)*night+12.6*brake+.14),f)
  for i,v in enumerate(self.signals):
   valkey(v,6.95 if ((i==1 and signal>0) or (i==0 and signal<0)) and sin(tm*9)>0 else night*.226,f)
  for l in self.front:prop(l.data,'energy',(260 if not self.mb else 179)*night,f)
  for l in self.rear:prop(l.data,'energy',(.95*night+4*brake),f)
  prop(self.board.data,'energy',(.67 if inside else .14)*night,f)
  prop(self.fill.data,'energy',(3.6 if inside else .76)*night+(1-night)*(9 if inside else 2),f)
  pulse=.15+.85*(.5+.5*cos(dist*.255+.25))**4
  prop(self.rim.data,'energy',pulse*(8 if inside else 1.5)*night,f)
  return base@pose,rot
