from stage import *
# sky amount, temperature, key, direction, fog, visibility, rain strength, practicals
STATES={
 'summer':(0.,.0,(.675,.762,.814),4.5,(1.,.709,.395),(.87,-.38,.54),(.54,.642,.725),1430,.0,.06),
 'gold':(.84,.0,(.61,.53,.455),3.3,(1.,.523,.224),(.89,-.31,.24),(.664,.445,.345),1430,.0,.18),
 'gray':(.02,.85,(.185,.224,.242),.64,(.72,.84,.99),(.29,-.83,.54),(.256,.307,.33),640,.60,.73),
 'blue':(0.,.22,(.073,.119,.173),.315,(.596,.78,1.),(-.83,-.3,.58),(.114,.161,.224),396,.98,1.),
 'night':(0.,.16,(.038,.06,.106),.245,(.49,.704,1.),(.52,-.44,.669),(.058,.092,.151),348,.85,1.),
 'dawn':(.22,.00,(.208,.288,.373),.8,(.95,.72,.547),(.89,-.31,.21),(.36,.434,.51),885,.10,.71),
 'sunup':(.87,.00,(.505,.5,.495),2.1,(1.,.626,.342),(.89,-.31,.235),(.75,.576,.466),1430,0.,.24)
}
def lighting():
 group('Light • weather')
 S.world=D.worlds.new('Kanto • sky dome');S.world.use_nodes=True
 t=S.world.node_tree
 bg=t.nodes.get('Background')
 co=coords(t,'Generated')
 mapping=node(t,'Mapping',-1140,0);assign(t,mapping,Vector=co,Rotation=(0.,0.,-.30))
 textures=[]
 for i,s in enumerate(['qwantani_dusk_1','qwantani_sunrise','kloofendal_overcast']):
  n=node(t,'TexEnvironment',-845,340-350*i)
  n.image=D.images.load(str(A/(s+'_puresky_hdri.hdr')))
  link(t,mapping.outputs[0],n.inputs[0]);textures.append(n.outputs[0])
 sky=blend(t,.4,*textures[:2],x=-570,y=225)
 cloud=blend(t,0.,sky,textures[2],x=-375,y=180)
 tint=blend(t,1.,cloud,(.6,.68,.78,1),'MULTIPLY',-170,100)
 bg.location=(70,0);t.nodes.get('World Output').location=(310,0)
 link(t,tint,bg.inputs[0])
 sun=lamp('Sky key','SUN',(0,0,400),(1,.74,.5),2.3,4)
 # Use 3D depth in camera space, including material transparency and motion blur.
 S.view_layers[0].use_pass_mist=True
 S.world.mist_settings.start=3
 S.world.mist_settings.falloff='LINEAR'
 S.world.mist_settings.depth=410
 S.render.use_compositing=True;S.render.compositor_device='GPU'
 comp=b.data.node_groups.new('Northbound | emulsion','CompositorNodeTree')
 S.compositing_node_group=comp
 comp.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 rl=comp.nodes.new('CompositorNodeRLayers');rl.location=(-800,0)
 out=comp.nodes.new('NodeGroupOutput');out.location=(740,70)
 soft=comp.nodes.new('CompositorNodeBlur');soft.location=(-685,-350);soft.inputs['Size'].default_value=(6.,6.)
 link(comp,rl.outputs['Mist'],soft.inputs['Image'])
 fogmul=op(comp,'MULTIPLY',soft.outputs[0],.77,x=-435,y=-210)
 fog=blend(comp,fogmul,rl.outputs['Image'],(.53,.69,.815,1.),x=-260,y=0)
 bloom=comp.nodes.new('CompositorNodeGlare');bloom.location=(60,60)
 bloom.inputs['Type'].default_value='Fog Glow';bloom.inputs['Quality'].default_value='Low'
 bloom.inputs['Threshold'].default_value=1.06;bloom.inputs['Size'].default_value=.51
 bloom.inputs['Smoothness'].default_value=.39;bloom.inputs['Strength'].default_value=.30
 link(comp,fog,bloom.inputs[0]);link(comp,bloom.outputs[0],out.inputs[0])
 def update(state,second=None,amount=0,f=None):
  vals=STATES[state]
  if second:
   vals=[mix(aa,bb,amount) if type(aa)!=tuple else tuple(mix(a,c,amount) for a,c in zip(aa,bb)) for aa,bb in zip(vals,STATES[second])]
  sunrise,overcast,clr,power,warm,angle,air,limit,rain,pract=vals
  valkey(sky.node.inputs[0],sunrise,f);valkey(cloud.node.inputs[0],overcast,f)
  valkey(tint.node.inputs[2],rgba(clr),f)
  valkey(fog.node.inputs[2],rgba(air),f)
  sun.rotation_euler=(-V(angle)).to_track_quat('-Z','Y').to_euler()
  sun.data.energy=power;sun.data.color=warm;sun.data.angle=rad(2.5+overcast*21)
  S.world.mist_settings.depth=limit
  if f!=None:
   key(sun,'rotation_euler',f=f);key(sun.data,'energy','angle','color',f=f);key(S.world.mist_settings,'depth',f=f)
  return rain,pract
 return update
