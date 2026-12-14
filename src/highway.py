"""Two-lane carriageway, shoulder furniture, switchbacks and the bore."""
from stage import *
from route import main,branch,WALLS
def tarmac():
 m=pbr('Asphalt • rain','asphalt_04',4.18,.31,.315,(.46,.505,.49),'UV')
 t=m.node_tree;bs=pbs(m);bs.location=(460,0);t.nodes.get('Material Output').location=(790,40)
 co=coords(t);wet=node(t,'Value',-1200,-820,label='Wet road');wet.outputs[0].default_value=1.
 gr=noise(t,co,1.24,5,.66,x=-1120,y=-600)
 puddle=node(t,'MapRange',-730,-680);puddle.clamp=True;puddle.interpolation_type='SMOOTHERSTEP'
 for i,v in enumerate([gr,.41,.63,.29,1.]):link(t,v,puddle.inputs[i])
 rain=op(t,'MULTIPLY',puddle.outputs[0],wet.outputs[0],x=-410,y=-660)
 rough=op(t,'MULTIPLY_ADD',rain,-.584,.688,x=-132,y=-629)
 raw=image_tex(t,A/'asphalt_04_Rough.jpg',node(t,'VectorMath',-1080,730,operation='MULTIPLY').outputs[0],True,x=-856,y=672)
 uv=next(n for n in t.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('asphalt_04_Diffuse'))
 link(t,uv.inputs[0].links[0].from_socket,raw.inputs[0])
 grit=op(t,'MULTIPLY_ADD',raw.outputs[0],.16,-.1,x=-510,y=691)
 link(t,op(t,'ADD',grit,rough,x=210,y=-345),bs.inputs['Roughness'])
 coat=op(t,'MULTIPLY',rain,.89,x=-70,y=-740)
 link(t,coat,bs.inputs['Coat Weight'])
 link(t,op(t,'MULTIPLY_ADD',rain,-.249,.307,x=140,y=-609),bs.inputs['Coat Roughness'])
 col=bs.inputs['Base Color'].links[0].from_socket
 link(t,blend(t,rain,col,(.37,.406,.44,1),'MULTIPLY',150,280),bs.inputs['Base Color'])
 fine=noise(t,co,44,3,.55,x=-620,y=-960)
 n=node(t,'Bump',70,-885);assign(t,n,Height=fine,Distance=.00095,Strength=.38)
 link(t,n.outputs[0],bs.inputs['Coat Normal'])
 return m,wet.outputs[0]
def strip(label,rd,ab,profile,mats,step=1.,flip=False,smooth=True):
 start,end=ab;n=int(math.ceil((end-start)/step))
 ss=np.linspace(start,end,n+1);L=len(profile)
 vs=[];uv=[];fs=[];matids=[]
 for j,s in enumerate(ss):
  for i,(x,h) in enumerate(profile):
   if callable(x):x=x(s)
   if callable(h):h=h(s)
   vs.append(rd.pt(s,x,h));uv.append((x,s))
   idx=j*L+i
   if j and i:
    q=(idx-L-1,idx-1,idx,idx-L)
    fs.append(q[::-1] if flip else q);matids.append(i-1 if type(mats)==list else 0)
 return geo(label,vs,fs,mats,smooth=smooth,uv=uv,uvvert=True,indices=matids)
def width(s,mark):
 return (105<s<160 if mark=='station' else 1790<s<1970)
def night_light_material(name,c,mul,matlist):
 m=surface(name,c,.21,.08,mul,c);bs=pbs(m)
 matlist.append((bs.inputs['Emission Strength'],mul));m.cycles.emission_sampling='NONE'
 return m
def masonry(rd,a,z,side,h):
 # Battered retaining masonry. Recessed joints separate irregular basalt blocks.
 bat=Batch()
 rng=random.Random(int(a*89));r=rng.uniform
 stone=[weather('Facing basalt '+str(k),c,.779,scale=6.49,amount=.74,dist=.013) for k,c in enumerate([(.111,.099,.081),(.147,.139,.118),(.101,.125,.092),(.095,.091,.086),(.154,.154,.135)])]
 rows=round(h/.505)
 def p(s,t,d):
  ht=h*min(1,(s-a)/9,(z-s)/9)
  return rd.pt(s,side*(5.85+t*1.17-d),ht*t)
 for j in range(rows):
  s=a+1.25
  while s<z-1.35:
   e=min(z-1.18,s+r(.851,1.471))
   t0=(j+.033)/rows;t1=(j+.958)/rows;d=r(.069,.157)
   verts=[p(q,t,dd) for dd in (-.033,d) for q,t in [(s,t0),(e,t0),(e,t1),(s,t1)]]
   faces=FACES if side>0 else [tuple(reversed(f)) for f in FACES]
   bat.add(verts,faces,rng.choice(stone))
   s=e+r(.023,.05)
 bat.finish('Interlocking basalt courses',be=.019)
def roadworks():
 group('Infrastructure • Kamihara pass')
 asphalt,wet=tarmac()
 # Small variations break apart repeated stripes in long-lens views.
 white=weather('Old porcelain white',(.57,.545,.466),.315,.075,35,.72,.0011)
 orange=weather('Ochre thermoplastic',(.74,.338,.043),.31,.055,30,.54,.00089)
 red=weather('Rumble bars',(.278,.046,.019),.42,.1,51,.7,.0016)
 curb=pbr('Verge | concrete','concrete_wall_006',3,.522,.24,(.39,.43,.44))
 grit=pbr('Verge | soil','forest_ground_05',3.9,.74,.23,(.45,.501,.35))
 old=pbr('Cut stone','rock_wall_05',3.44,.689,.31,(.216,.251,.229))
 nickel=weather('W-beam galvanised',(.39,.432,.422),.378,.71,11,.41)
 oxide=weather('Painted white steel',(.57,.54,.454),.39,.32,5.8,.33)
 dark=surface('Dark bolt',(.071,.079,.083),.39,.74)
 carbon=surface('Rubber bitumen',(.009,.01,.014),.42)
 amber=surface('Amber reflectors',(.796,.231,.019),.2,.39,.38,(1,.214,.009))
 pearl=surface('Glass bead',(.853,.75,.55),.25,.08,.187,(1,.74,.48))
 railred=surface('Hazard reflector',(.72,.015,.005),.38,.07,.085)
 masses=[];sodium=night_light_material('Low pressure sodium',(1,.475,.135),13,masses)
 lampwhite=night_light_material('Ceramic streetlamp',(.81,.952,1),10,masses)
 for rd in [main,branch]:
  lo,hi=rd.low,rd.hi
  part=rd.branch
  l=lo if not part else 7
  shift=-.008 if part else 0.
  strip('Two directions',rd,(l,hi),[(-4.36,shift),(4.36,shift)],asphalt,1.25)
  for side in (-1,1):
   x=side*3.68
   gaps=( [(44,hi)] if side>0 else [(6,hi)] ) if part else ([(lo,948),(978,hi)] if side<0 else [(lo,hi)])
   for u,v in gaps:
    strip('Edge stripe',rd,(u,v),[(x-.061,.003+shift),(x+.061,.003+shift)],white,1.65)
   ranges=([(39,hi)] if side==1 else [(14,hi)]) if part else ([(319,456),(528,937),(982,1472),(1646,hi)] if side<0 else [(319,1458),(1650,1783),(1973,hi)])
   for u,v in ranges:
    if side>0 and u==319 and not part:
     intervals=[(319,454),(532,1458)]
    else:intervals=[(u,v)]
    for a,z in intervals:
     strip('Roadside gravel',rd,(a,z),[(side*4.23,-.017),(side*4.44,-.037),(side*6.6,-.164),(side*9.6,-.671)],grit,2.4,side<0)
     profile=[(4.35,.42),(4.26,.46),(4.26,.52),(4.339,.55),(4.347,.603),(4.26,.64),(4.26,.699),(4.35,.74)]
     strip('Pressed double guardrail',rd,(a,z),[(x*side,h) for x,h in profile],nickel,1.92,side<0)
     batch=Batch()
     for i,s in enumerate(np.arange(a+.2,z,3.84)):
      pos=rd.pt(s,4.45*side)
      batch.rod(pos-Z*.18,pos+Z*.766,.069,oxide,n=9)
      batch.rod(pos+Z*.75,pos+Z*.773,.073,dark,9)
      p=rd.pt(s,side*4.311,.572)
      batch.rod(p,p+(pos-rd.pt(s,side*4.2)),.021,dark,6)
      if not i%2:
       u=pos+Z*.986
       batch.rod(pos+Z*.68,u,.022,oxide)
       tilt=V((sin(rd.yaw(s)),-cos(rd.yaw(s)),0))
       batch.rod(u-.034*tilt,u+.034*tilt,.077,dark,9)
       batch.rod(u-.037*tilt,u+.037*tilt,.066,pearl if side==1 else amber,10)
     batch.finish('Safety posts')
  if part:
   strip('Branch marking',rd,(34,hi),[(-.059,-.003),(.059,-.003)],orange,1.3)
  else:
   for a,z in [(lo,319),(326,962),(976,hi)]:strip('Centre amber',rd,(a,z),[(-.064,.004),(.064,.004)],orange,1.21)
   batch=Batch()
   for s in range(lo+2,hi,6):
    ang=rd.yaw(s)
    if 918<s<983:continue
    batch.box(rd.pt(s,0,.012),(.093,.142,.015),amber,ang)
    if (670<s<740 or 1007<s<1113 or 1191<s<1279 or 1688<s<1735):
     for x in [-3.26,-.45,.45,3.26]:
      t=rd.frame(s,x)
      batch.box(t@V((0,0,.006)),(.275,2.98,.005),white,t.to_3x3())
   batch.finish('Studs • approach chevrons')
   for a,z in [(653,665),(1061,1078),(1225,1240),(1372,1382),(1688,1696)]:
    for s in np.arange(a,z,1.88):
     strip('Vibration band',rd,(s,s+.823),[(.18,.006),(3.42,.006)],red,.43)
   # Two level aprons lead to the lookout and the old timber jetty.
   for a,z,w in [(454,532,16.6),(1782,1973,24.1)]:
    strip('Pull-off',rd,(a,z),[(4.27,-.009),(w,-.012)],asphalt,1.0)
    strip('Stone kerb',rd,(a,z),[(w-.062,-.12),(w-.06,.103),(w+.18,.108),(w+.184,-.47)],curb,1.)
    batch=Batch()
    for s in np.arange(a+6,z-4,2.94):
     if not (481<s<499 or 1840<s<1877):
      q=rd.frame(s)
      batch.box(q@V((w-3.25,0,.002)),(5.7,.08,.009),white,q.to_3x3())
      batch.box(q@V((w-1.06,1.43,.066)),(.20,1.52,.135),curb,q.to_3x3())
    batch.finish('Riverside parking')
   for a,z,side,h in WALLS:
    def height(s):return h*min(1,(s-a)/9,(z-s)/9)
    strip('Mossy retaining wall',rd,(a,z),[(side*5.8,-.7),(side*5.85,0),(side*7.02,height),(side*8.12,height),(side*13,-2)],old,1.5,side<0)
    masonry(rd,a,z,side,h)
    bat=Batch()
    for s in np.arange(a+6,z-6,4.3):
     pt=rd.pt(s,side*5.99,.733)
     bat.rod(pt,rd.pt(s,side*6.12,.733),.069,carbon,10)
    bat.finish('Drainage')
   tunnel(asphalt,curb,sodium)
   for a,z in [(353,427),(810,865)]:
    strip('Bridge underdeck',rd,(a,z),[(-4.6,.0),(-4.61,-1.1),(4.61,-1.1),(4.6,0.)],curb,1.22)
    for s in range(a+6,z,15):
     p=rd.pt(s);rod('Bridge column',p-Z*18,p-Z*.384,1.25,curb,n=12)
   road_signs(oxide,nickel,white,railred,amber)
   # Reflective split markings and a tapered nose of flexible marker posts.
   for dx in [1,-1]:
    path=rd if dx==1 else branch
    start=974.5 if dx==1 else 29.5
    off=.008 if dx==1 else .001
    for j in range(7):
     q=2.84+j*.116
     strip('Hatched median',path,(start+1.22*j,start+.36+1.22*j),[(-dx*q-.45,off),(-dx*q+.45,off)],white,.32)
   for i in range(5):
    pos=main.pt(977.12+i*1.521,-4.225,.028)
    rod('Flexible post',pos,pos+Z*.777,.072,amber,n=10,r1=.064)
    for h in [.581,.685]:rod('Reflector',pos+Z*h,pos+Z*(h+.061),.07,pearl,n=10)
 street=[]
 for r,seq,style in [(main,list(range(-30,338,30))+[356,397,449,477,524,567,629,708,756,827,882,907,937,957,975,985,1001,1035,1088,1143,1201,1284,1330,1385,1441,1475,1663,1732,1798,1842,1883,1945,2023,2084,2157],0),(branch,[46,77,109,148,196,226,264,303,344,390,423],1)]:
  for j,s in enumerate(seq):
   side=-1 if s<331 and r==main or 445<s<528 or 1779<s<1970 else (1 if j%3 else -1)
   if s in (907,937,957,985):side=1
   if style:side=-1
   u=5.04 if s<331 and not style else 4.88
   mat=lampwhite if not style and (j%4==0 or s in (957,477,1842)) else sodium
   p=r.pt(s,side*u);tip=r.pt(s,side*(u-2.1),7.46)
   bat=Batch()
   bat.rod(p-Z*.53,p+Z*6.91,.112,nickel,10,.078)
   bat.rod(p+Z*6.886,tip,.079,nickel,9,.057)
   bat.rod(p+Z*5.89,(p+Z*6.92).lerp(tip,.71),.034,nickel)
   bat.box(tip,(.987,.343,.165),oxide,r.yaw(s))
   bat.box(tip-Z*.093,(.814,.297,.048),mat,r.yaw(s))
   bat.finish('Cobra lamp',be=.018)
   light=lamp('Overhead','AREA',tip-Z*.132,(.78,.925,1.) if mat==lampwhite else (1,.47,.161),74,.91,r.pt(s,side*1.71),shadow=True)
   light.data.spread=rad(126);light.visible_camera=False;street.append((light,94 if s<338 else 138))
 def state(rain,night,f=None):
  valkey(wet,rain,f)
  for socket,energy in masses:valkey(socket,energy*night,f)
  for l,v in street:prop(l.data,'energy',v*night,f)
 return state
def road_signs(oxide,steel,white,red,amber):
 blue=surface('Highway ultramarine',(.016,.1,.255),.47,.114,.041)
 stripe=surface('Retroreflective white',(.65,.745,.731),.305,.164,.156)
 for s,sign,lower in [(300,'榛名湖    ↑    伊香保','HARUNAKO      IKAHO'),(859,'榛名山    ↑    高崎','HARUNASAN   TAKASAKI'),(920,'↖  榛名湖        高崎  ↗','HARUNAKO            TAKASAKI'),(1449,'北峠隧道','KITATOGE    178 m'),(1758,'榛名湖     300 m','LAKE  HARUNA')]:
  parent=obj('Road gantry',pos=main.pt(s),rot=(0,0,main.yaw(s)))
  for x in (-4.79,4.79):
   rod('Steel', (x,0,-.32),(x,0,7.25),.123,steel,parent)
  for z in [5.351,6.88]:
   rod('Steel',(-4.79,-.123,z),(4.79,-.123,z),.084,steel,parent)
  box('Guide border',(0,.04,6.17),(6.61,.16,1.962),stripe,parent,.06)
  box('Route marker',(0,.132,6.17),(6.512,.04,1.871),blue,parent,.017)
  lettering('Destination',sign,(0,.168,6.48),5.295,stripe,parent,pi)
  lettering('Destination Latin',lower,(0,.168,5.717),4.9,stripe,parent,pi)
 for s in [357,562,681,776,1023,1143,1218,1360,1689,1780,1980]:
  par=obj('Regulatory',pos=main.pt(s,4.86),rot=(0,0,main.yaw(s)))
  rod('Post',(0,0,-1),(0,0,3),.041,oxide,par)
  rod('Ring',(0,0,2.58),(0,.09,2.58),.379,red,par,48)
  rod('Disc',(0,.09,2.58),(0,.095,2.58),.309,stripe,par,48)
  lettering('Limit','40',(0,.098,2.58),.422,blue,par,pi)
 for s in [1100,1113,1126,1139,1151,1266,1278,1290,1302,1313]:
  side=1 if s>1200 else -1
  par=obj('Curve warning',pos=main.pt(s,side*5.23),rot=(0,0,main.yaw(s)-.32*side))
  rod('Post',(0,0,-1),(0,0,1.79),.042,oxide,par)
  box('Curve',(0,0,1.536),(1,.064,.929),amber,par,.026)
  for q in (-1,1):
   box('Chevron',(0,.036,1.536+q*.173),(.609,.028,.167),surface('Black arrow',(.016,.016,.013)),par,.005,(0,q*-side*.659,0))
 for s in [1077,1244,1442,515]:
  side=1 if s==1244 else -1
  par=obj('Convex mirror',pos=main.pt(s,side*4.796),rot=(0,0,main.yaw(s)-.67*side))
  post=surface('Mirror safety orange',(.81,.136,.009),.45,.154)
  rod('Post',(0,0,-.68),(0,0,3.),.051,post,par)
  ball('Hood',(0,0,2.78),(.516,.105,.516),post,par,36)
  ball('Convex silvering',(0,.05,2.78),(.493,.154,.493),surface('Convex glass',(.42,.56,.596),.06,.99),par,56)
def tunnel(asphalt,concrete,sodium):
 graphite=surface('Liner black',(.017,.014,.013),.68)
 orange=surface('Constant sodium',(1.,.419,.122),.39,.043,17)
 arch=[(4.86,-.28),(4.86,2.12)]+[(4.86*cos(a),2.12+4.26*sin(a)) for a in np.linspace(0,pi,34)[1:]]+[(-4.86,-.28)]
 strip('Concrete bore',main,(1477,1655),arch,concrete,2.7,False)
 rock=D.materials['Cut stone']
 strip('Overburden',main,(1477,1655),[(-29,-2),(-19,9),(-9,14),(0,14.37),(9,14),(19,9),(29,-2)],rock,3.)
 for side in (-1,1):
  for z in [.72,1.072,1.13,2.01,2.14]:
   strip('Services',main,(1477,1655),[(4.761*side,z),(4.731*side,z+.034)],graphite,2.6)
  strip('Escape strip',main,(1477,1655),[(side*4.04,0),(side*4.04,.188),(side*4.89,.188)],concrete,2.6)
  for s in range(1478,1656,8):
   p=main.pt(s,side*2.893,5.397)
   q=main.yaw(s)
   box('Sodium housing',p,(.349,2.62,.219),graphite,rot=(0,.55*side,q))
   box('Lamp',p-V((0,0,.104))-(main.pt(s,side*.059)-main.pt(s)),(.309,2.542,.093),orange,rot=(0,.55*side,q))
   l=lamp('Tunnel light','AREA',p-Z*.162,(1,.424,.136),67,.593,main.pt(s+1.2,side*1.1),shadow=True)
   l.data.shape='RECTANGLE';l.data.size_y=2.5
 for s in [1477,1655]:
  v=[];fs=[]
  for i,(x,h) in enumerate(arch):
   v.extend([main.pt(s,x,h),main.pt(s,x*(3 if h<=2.12 else 2.7),h*2.27)])
   k=i*2
   if i:fs.append((k-2,k-1,k+1,k))
  geo('Portal',v,fs,concrete)
  for side in [-1,1]:
   box('Tunnel buttress',main.pt(s,side*7.21,2.6),(4.68,2.7,6.),concrete,be=.087,rot=(0,0,main.yaw(s)))
 for s in range(1479,1652,6):
  wire('Lining seam',[main.pt(s,x*.997,z-.013) for x,z in arch],.018,graphite,bezier=False,res=0)
