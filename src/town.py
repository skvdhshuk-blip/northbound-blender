"""Kitasawa shopping street, a family's soybean workshop and a service plaza."""
from stage import *
from route import main,branch
from highway import strip,night_light_material
from land import instances,verge_clump,canopy_mats,canopy_tree
def joinery(a,u,z,w,h,d,frame,fill):
 a.box((u,d+.063,z),(w,.11,h),fill)
 for x in [u-w/2,u,u+w/2]:a.box((x,d,z),(.051,.078,h+.071),frame)
 for v in [z-h/2,z+h/2]:a.box((u,d,v),(w+.12,.09,.054),frame)
 a.box((u,d,z-h/6),(w,.053,.033),frame)
def town(floor):
 group('Town • Kitasawa')
 rng=random.Random(604);r=rng.uniform;choice=rng.choice
 lamps=[];fixtures=[]
 def emit(n,col,p):return night_light_material(n,col,p,lamps)
 def light(par,point,c,energy,d,target,stretch=0,always=.0):
  o=lamp('Local light','AREA',point,c,energy,d,target,par)
  if stretch:o.data.shape='RECTANGLE';o.data.size_y=stretch
  fixtures.append((o,energy,always));return o
 curb=D.materials['Verge | concrete'];white=D.materials['Old porcelain white'];steel=D.materials['W-beam galvanised']
 carbon=D.materials['Rubber bitumen'];asphalt=D.materials['Asphalt • rain']
 timber=weather('Cedar joinery',(.155,.071,.033),.389,.04,21,.84,.0018)
 charcoal=weather('Charcoal wood',(.039,.027,.018),.566,.037,38,.74,.0023)
 pale=weather('Painted pine',(.562,.466,.333),.564,.03,10.54,.49,.0025)
 paper=weather('Shōji',(.8,.721,.592),.49,.03,59,.29,.0002)
 panes=surface('Shop glass',(.048,.081,.09),.148,.79,Coat_Weight=.37)
 tinted=surface('Tinted pane',(.129,.17,.158),.158,.61,Coat_Weight=.27)
 warm=[emit('Room '+str(i),c,p) for i,(c,p) in enumerate([((.809,.422,.148),.82),((.761,.655,.42),.88),((.789,.877,.89),.42),((.953,.55,.214),1.74)])]
 lit=emit('Lantern',(1.,.484,.141),5.2)
 ice=emit('White neon',(.772,.955,1.),4.1)
 milky=emit('Case lighting',(.77,.923,1.),1.21)
 red=emit('Carmine enamel',(.65,.014,.009),.5)
 teal=emit('Turquoise',(.007,.422,.327),.62)
 persimmon=emit('Persimmon',(.942,.29,.009),.72)
 indigo=weather('Indigo',(.012,.031,.059),.68,0.,131,.37,.0005)
 aluminium=surface('Brushed steel',(.49,.503,.463),.33,.757)
 walls=[weather('Stipple '+str(i),c,.691,0,5.45,.6,.011) for i,c in enumerate([(.541,.473,.333),(.332,.37,.356),(.531,.547,.511),(.289,.214,.144),(.781,.651,.591),(.315,.361,.437)])]
 roofs=[weather('Roof ceramic '+str(i),c,.31,.237,6.29,.67,.0021) for i,c in enumerate([(.067,.086,.096),(.109,.098,.093),(.082,.133,.165),(.183,.058,.036)])]
 # Pavement remains level with the driving lane at every driveway.
 for side in [-1,1]:
  strip('Aprons',main,(-134,329),[(side*4.32,-.003),(side*39.,-.009)],asphalt,17,side<0)
  batch=Batch()
  for i in np.arange(-129,325,.752):
   if side>0 and (67<i<90 or 196<i<255) or side<0 and 207<i<241:continue
   batch.box((4.439*side,-i,.044),(.218,.742,.116),curb)
   if int(i)%8!=0:batch.box((5.252*side,-i,.051),(1.415,.747,.139),curb)
   else:
    batch.box((5.252*side,-i,.038),(1.414,.746,.121),curb)
    for j in range(16):batch.box((4.608*side+side*.04*j,-i,.105),(.022,.613,.048),steel)
  batch.finish('Kerbstones')
 for s in [45,159,267]:
  a=Batch()
  for i in range(-5,6):a.box((i*.705,-s,.005),(.365,3.17,.002),white)
  for c in [-1,1]:a.box((c*1.88,-s+c*2.98,.005),(3.53,.38,.009),white)
  a.finish('Pedestrian crossing')
 def house(x,s,a,w,d,h,hero=False):
  root=obj('Workshop' if hero else 'House',pos=(x,-s,0),rot=(0,0,a))
  batch=Batch();wall=walls[2] if hero else choice(walls);fr=charcoal if hero else choice([charcoal,charcoal,steel,pale])
  pitch=.287 if hero else r(.201,.425);rf=roofs[0] if hero else choice(roofs)
  batch.box((0,d/2,.154),(w+.12,d+.11,.54),curb)
  bottom=2.66 if hero else .39
  batch.box((0,d/2,(bottom+h)/2),(w,d,h-bottom),wall)
  for j in [-1,1]:
   for k in [0,d]:batch.box((j*w*.5,k,h*.5),(.145,.166,h),fr)
   batch.box((j*w*.5,d*.5,h),(.094,d,.137),fr)
   batch.polygon([(j*w*.5,0,h),(j*w*.5,d,h),(j*w*.5,d*.5,h+pitch*d*.5)],wall)
   u=d*.5+j*(d*.25+.21)
   batch.box((0,u,h+.216*d*pitch+.022),(w+1.22,(d*.5+.59)*sqrt(1+pitch**2),.153),rf,Rx(-j*math.atan(pitch)).to_3x3())
   for l in np.arange(-w*.5-.49,w*.5+.49,.185 if hero else .352):
    batch.rod((l,d*.5,h+.5*d*pitch+.087),(l,d*.5+j*(d*.5+.523),h-.05),.054,rf,6)
   batch.box((0,d*.5+j*(d*.5+.43),h-.208),(w+.968,.119,.182),fr)
  batch.rod((-w*.5-.672,d*.5,h+.5*d*pitch+.156),(w*.5+.672,d*.5,h+.5*d*pitch+.156),.119,rf,9)
  batch.rod((-w*.5-.533,-.603,h-.218),(w*.5+.533,-.603,h-.218),.064,steel,9)
  for j in [-1,1]:
   u=j*(.5*w-.156)
   batch.rod((u,-.109,-.04),(u,-.109,h-.49),.044,steel)
   batch.rod((u,-.109,h-.49),(u,-.56,h-.195),.045,steel)
  if h>4:
   batch.box((0,-.117,2.859),(w+.087,.256,.171),fr)
   for u in [-w*.26,w*.26]:
    joinery(batch,u,h-1.316,w*.306,1.45,-.083,fr,choice([panes,panes,tinted]+warm))
    batch.box((u,-.168,h-2.11),(w*.323,.479,.102),curb)
    for v in np.arange(u-w*.158,u+w*.159,.159):
     batch.rod((v,-.41,h-2.11),(v,-.41,h-1.428),.012,fr,5)
    batch.box((u,-.41,h-1.42),(w*.336,.053,.048),fr)
   if rng.random()<.49:
    q=r(-.27,.27)*w
    batch.rod((q,d*.5,h),(q,d*.5,h+3.3),.024,steel)
    batch.rod((q-.903,d*.5,h+3.201),(q+.9,d*.5,h+3.201),.021,steel)
    for y in np.arange(-.814,.82,.183):batch.rod((q+y,d*.5-.49,h+3.19),(q+y,d*.5+.49,h+3.19),.012,steel,5)
  if not hero:
   joinery(batch,-w*.244,1.28,1.24,2.24,-.088,fr,choice([timber,panes,pale]))
   joinery(batch,w*.161,1.478,w*.343,1.381,-.09,fr,choice([panes,panes,tinted]+warm))
   batch.box((-w*.244,-.439,.087),(1.76,.739,.214),curb)
   batch.box((0,-.433,2.56),(w*.967,1.025,.106),rf,Rx(.141).to_3x3())
   if rng.random()<.9:
    u=choice([-.376,.387])*w
    batch.box((u,-.255,.462),(.87,.46,.658),pale)
    batch.rod((u,-.488,.452),(u,-.512,.452),.256,carbon,14)
    for ix in np.arange(-.244,.26,.043):batch.box((u+ix,-.521,.46),(.012,.013,.526),steel)
    batch.rod((u-.367,-.225,.36),(u-.367,-.225,2.43),.023,pale)
   if rng.random()<.54:
    batch.box((-w*.142,-.191,2.144),(.129,.154,.241),lit)
   if rng.random()<.42:
    u=-w*.35
    batch.box((u,-1.62,.537),(1.976,.174,1.09),curb)
    for y in [.23,.47,.71,.95]:batch.box((u,-1.71,y),(1.97,.009,.008),carbon)
  batch.finish('Row house',root,be=.005 if hero else 0)
  return root
 # Old buildings on deep lots. Leave the two forecourts unobstructed.
 for side in [-1,1]:
  s=-86
  while s<320:
   w=r(6.321,10.81);s+=r(1.144,4.112)+w*.5
   if not(side==1 and (abs(s-78)<6.91+w/2 or abs(s-225)<29+w/2)) and not(side==-1 and abs(s-225)<15+w*.5):
    root=house(side*r(7.81,11.141),s,-side*pi/2,w,r(6.512,9.612),choice([5.614,5.496,5.919,3.261,5.867]))
    if rng.random()<.31:
     n=choice(['駅前薬局','珈 琲','食堂','旅 館','お米','写真館','理 容','文 具','やきとり','喫 茶','そば'])
     box('Shop sign',(0,-.289,2.974),(3.02,.212,.71),choice([red,teal,indigo,timber]),root,.039)
     lettering('Shop name',n,(0,-.398,2.979),min(2.463,.488*len(n)),ice,root)
   s+=w*.5
  for s in np.arange(-65,318,14.45):
   w=r(8.1,13.13);x=side*r(23.62,26.8)
   if side>0 and abs(s-225)<28:continue
   house(x,s,-side*pi/2,w,r(6.5,9.5),choice([5.1,6.1,8.813]))
 # Nearby garden trees, clipped to actual gaps.
 foliage=canopy_mats()
 for i in range(5):
  tree=canopy_tree(rng,D.materials['Cedar bark'],foliage,r(4.2,7.9),True)
  ps=[]
  for k in range(22):
   s=r(-48,300);x=choice([-1,1])*r(18.4,22.)
   if not(x>0 and abs(s-225)<35):ps.append((x,-s,-.021))
  instances('Garden',tree,ps)
 # Service lines, parallel phases, transformer cans and house drops.
 for side in [-1,1]:
  a=Batch();prev=None
  for i,s in enumerate(range(-95 if side>0 else -81,350,32)):
   x=side*5.78
   if side>0 and 199<s<251:continue
   p=V((x,-s,0));a.rod(p-Z*.51,p+Z*10.916,.17,curb,12,.097)
   a.box(p+Z*10.006,(2.225,.091,.084),steel);a.box(p+Z*6.596,(1.242,.071,.057),steel)
   for j in range(7):a.rod(p+Z*(.818+j*.12),p+Z*(.868+j*.12),.169,carbon if j%2==0 else persimmon,11)
   if i%3!=0:
    a.box(p+Z*8.161,(1.32,.319,.102),steel)
    for k in [-1,1]:
     a.rod(p+X*.417*k+Z*8.209,p+X*.417*k+Z*8.966,.241,steel,12)
     a.rod(p+X*.417*k+Z*8.94,p+X*.417*k+Z*8.98,.26,carbon,12)
     a.rod(p+X*.417*k+Z*8.94,p+X*.417*k+Z*9.166,.066,paper,10)
   for j,(dx,h) in enumerate([(-1,10.22),(0,10.22),(1,10.22),(-.383,6.842),(.52,6.842),(.42,6.31),(.23,5.677)]):
    start=p+X*dx+Z*h
    a.rod(start,start-Z*.21,.069,paper if j<3 else carbon,6)
    if prev is not None:
     end=prev+X*dx+Z*h;span=(end-start).length
     pts=[start.lerp(end,t)-Z*(r0*4*t*(1-t)) for r0 in [(.331+j*.043)*span/32] for t in np.linspace(0,1,13)]
     for l,h1 in zip(pts[:-1],pts[1:]):a.rod(l,h1,.012 if j<3 else .019,carbon,5)
   prev=p
  a.finish('Power distribution')
 shop=house(10.92,78,-pi/2,9.24,8.6,6.224,True)
 a=Batch()
 a.box((0,8.36,1.52),(9.223,.42,3.04),timber)
 for side in (-1,1):a.box((side*4.556,4.14,1.52),(.142,8.23,3.04),timber)
 a.box((0,3.68,.145),(9.34,8.62,.302),curb)
 a.box((0,0,2.791),(9.65,.553,1.017),charcoal)
 for x in np.arange(-4.54,4.59,.151):a.box((x,-.296,2.797),(.13,.069,.911),timber)
 for u in [-4.54,-2.776,-1.502,1.482,2.776,4.54]:
  a.box((u,-.119,1.382),(.13,.182,2.762),charcoal)
 for u in [-3.647,-2.134,2.134,3.647]:
  joinery(a,u,1.415,1.46 if abs(u)>3 else 1.226,2.19,-.062,timber,tinted)
  a.box((u,-.128,.642),(1.58 if abs(u)>3 else 1.218,.123,.686),charcoal)
  for j in range(-4,5):a.box((u+.156*j,-.151,1.403),(.026,.076,2.143),timber)
 a.box((0,-.612,2.487),(9.921,1.743,.129),roofs[0],Rx(.191).to_3x3())
 for j in np.arange(-4.862,4.95,.161):a.rod((j,.09,2.716),(j,-1.482,2.429),.066,roofs[0],8)
 a.box((0,-1.438,2.259),(9.863,.133,.142),charcoal)
 a.box((0,1.09,.775),(3.241,1.4,1.12),timber)
 a.box((0,1.084,1.36),(3.409,1.494,.094),aluminium)
 for h in [.52,1.321,2.12]:
  a.box((0,3.442,h),(7.38,.72,.077),timber)
  for k in range(-12,13):
   a.box((k*.286,3.427,h+.17),(.26,.342,.225),paper if k%2 else pale)
 for u in [-1.124,-.51,.195,.84,1.198]:
  for j in range(4):a.box((u,.631,1.456+.093*j),(.216,.321,.083),paper)
 a.finish('Bean shop',shop,be=.007)
 box('Lintel sign',(0,-.359,3.176),(5.943,.165,.911),paper,shop,.017)
 lettering('Kitazawa','北　沢　豆　腐　店',(0,-.449,3.183),5.059,charcoal,shop,stretch=1.095)
 rod('Curtain rod',(-1.68,-.351,2.275),(1.68,-.351,2.275),.032,timber,shop)
 for j,ch in enumerate('手造りとうふ'):
  u=(j-2.5)*.507
  v=[];fs=[]
  for k in range(10):
   for i in range(17):
    x=u+.0308*(i-8);y=-.348+.032*sin(i*.859+.67*j)+.067*sin(k*.329)*cos(.2*i+.533*j)
    v.append((x,y,2.289-k*.071+.022*sin(i*.32+j)*k/9))
    a0=k*17+i
    if k*i:fs.append((a0-18,a0-17,a0,a0-1))
  geo('Noren',v,fs,indigo,shop,True)
  lettering('Noren print',ch,(u,-.462,1.951),.318,paper,shop)
 for sign in [-1,1]:
  u=1.976*sign
  rod('Chochin wire',(u,-.757,2.568),(u,-.757,2.061),.011,carbon,shop)
  ball('Lantern',(u,-.757,1.849),(.19,.19,.333),lit,shop,24)
  for h in [1.532,2.127]:rod('Frame',(u,-.757,h),(u,-.757,h+.052),.128,charcoal,shop,20)
  for j in range(-5,6):
   rr=.191*sqrt(1-(.05*j/.335)**2)
   wire('Rib',[(u+rr*c,-.757+rr*s,1.849+.05*j) for c,s in circle(18)],.0023,charcoal,shop,True,False,res=0)
  light(shop,(u,-.982,1.963),(1.,.536,.226),13,.43,(u,-2.544,1.34),always=.23)
 light(shop,(0,1.,2.375),(1,.619,.351),107,1.7,(0,1.82,.81),always=.68)
 for u in [-2.624,-1.991,-1.497]:
  rod('Pot',(u,-.935,.279),(u,-.936,.62),.143,timber,shop,18,r1=.212)
  obj('Potted rush',verge_clump(rng,foliage,True),(u,-.936,.614),shop).scale=(.254,.249,.69)
 def vending(par,point,col):
  root=obj('Cold drinks',pos=point,parent=par)
  box('Case',(0,0,.963),(1.014,.676,1.826),col,root,.047)
  box('Light box',(-.026,-.352,1.369),(.893,.063,.858),milky,root,.014)
  for k in (-1,1):box('Foot',(k*.346,.0,.044),(.101,.679,.087),carbon,root,.012)
  a=Batch()
  for z in [1.113,1.378,1.641]:
   a.box((-.026,-.409,z-.099),(.873,.101,.067),paper)
   for j in range(10):
    u=-.411+j*.0861;h=r(.124,.159);c=choice([red,paper,teal,indigo,lit,persimmon])
    a.rod((u,-.418,z-.061),(u,-.418,z-.061+h),.033,c,14)
    for l in [-.06,h-.063]:a.rod((u,-.418,z+l),(u,-.418,z+l+.004),.034,aluminium,14)
    a.box((u,-.451,z+.009),(.047,.004,.023),paper if c!=paper else red)
    a.box((u,-.463,z-.103),(.061,.012,.026),carbon)
    a.box((u,-.471,z-.102),(.041,.009,.014),ice)
  a.box((0,-.353,.331),(.659,.054,.207),carbon)
  a.box((0,-.394,.348),(.631,.038,.139),aluminium)
  a.box((.306,-.362,.761),(.259,.098,.259),panes)
  a.rod((.306,-.416,.789),(.306,-.441,.789),.071,aluminium,21)
  a.box((.306,-.444,.789),(.009,.009,.047),carbon)
  a.box((.306,-.427,.689),(.186,.038,.029),lit)
  a.finish('Thirty chilled cans',root,be=.002)
  lettering('Label','天然水',(-.111,-.351,.75),.51,paper,root)
  light(root,(0,-.502,1.357),(.77,.953,1.),23,.81,(0,-2.2,.71),always=.57)
 vending(shop,(-3.779,-1.263,.013),teal)
 vending(shop,(-4.818,-1.263,.013),red)
 # A second address opposite the stop. The canopy and its reflections frame the two cars.
 stop=obj('Filling station',pos=(18.4,-225,0),rot=(0,0,-pi/2))
 a=Batch()
 a.box((0,8.79,1.79),(25.67,.42,3.768),walls[2])
 for side in [-1,1]:
  a.box((12.728*side,4.43,1.76),(.29,8.9,3.74),walls[2])
 a.box((0,4.45,3.446),(25.614,8.9,.49),walls[2])
 a.box((0,4.53,.126),(25.614,9.11,.258),curb)
 glazing=lightfilm('Shopfront',(.865,.959,.963),.14,.039)
 for j in [-2,-1,0,1,2]:
  light(stop,(j*4.58,1.39,3.12),(.989,.818,.578),117,2.4,(j*4.58,2.49,.739),.49,.38)
  a.box((j*4.58,1.39,3.15),(2.46,.39,.104),ice)
  for shelf in [1,2]:
   y=1.95 if shelf==1 else 5.615
   h=1.619 if shelf==1 else 2.359
   a.box((j*4.58,y,h*.5),(4.211,.81,h),pale)
   for z in np.arange(.414,h+.04,.366):
    a.box((j*4.58,y-.629,z),(4.21,.443,.052),paper)
    for k in range(26):
     a.box((j*4.58-.153*(k-12),y-.61,z+.119),(.136,.256,r(.14,.31)),choice([red,indigo,teal,timber,ice,pale,persimmon,lit]))
 a.box((0,4.48,3.819),(26.45,9.84,.425),roofs[1])
 for i in range(-6,7):joinery(a,i*1.901,1.512,1.846,2.704,-.116,aluminium,glazing)
 for h in [.441,1.879]:
  a.box((0,-.178,h),(24.776,.031,.081),teal)
  a.box((0,-.178,h+.056),(24.782,.032,.027),persimmon)
 for i in [-5,-3,-2,0,2,4,5]:
  a.box((i*1.901,-.19,1.414),(.61,.018,.771),choice([persimmon,red,teal,indigo]))
  lettering('Offer',choice(['夏割','点検','洗車','新着']),(i*1.901,-.204,1.531),.517,paper,stop)
  lettering('Shop detail','365',(i*1.901,-.204,1.267),.314,paper,stop)
 for i in [-1,1]:
  a.box((12.989*i,-7.58,2.36),(.71,.711,4.74),white)
  a.box((12.989*i,-7.58,.86),(.732,.732,1.78),teal)
  a.box((12.989*i,-7.58,.105),(1.641,5.87,.22),curb)
  for j in (-1,1):
   u=12.989*i;v=-7.58+j*1.882
   a.box((u,v,1.023),(.639,.613,1.718),white)
   a.box((u,v,.944),(.664,.631,1.328),teal)
   a.box((u,v-.339,1.424),(.542,.061,.283),carbon)
   a.box((u,v-.373,1.449),(.444,.014,.121),ice)
   for k in [-1,1]:
    wire('Hose',[(u+k*.192,v,1.78),(u+k*.535,v,1.298),(u+k*.611,v,.613),(u+k*.408,v,.514),(u+k*.352,v,1.21)],.027,carbon,stop)
    a.box((u+k*.352,v,1.188),(.091,.111,.271),red if k<0 else persimmon)
 for x in [-9,-3,3,9]:
  for y in [-3.1,-8.05]:
   a.box((x,y,4.167),(2.448,.335,.083),ice)
   light(stop,(x,y,4.09),(.767,.947,1.),93,2.466,(x,y-.485,0),.51,.142)
 a.box((0,-5.607,4.462),(33.,11.791,.499),paper)
 a.box((0,-5.608,4.583),(33.05,11.826,.326),teal)
 a.box((0,-5.608,4.323),(33.09,11.869,.093),persimmon)
 a.box((0,-11.597,4.555),(10.622,.19,.898),teal)
 a.finish('Service area',stop,be=.024)
 lettering('Gas station','H A R U N A    O I L',(0,-11.701,4.56),8.104,ice,stop)
 for i in [-1,1]:
  for j in range(5):
   box('Parking stripe',(i*(4.489+j*2.68),-3.773,.0002),(.084,4.164,.008),white,stop)
 for x in [-5.34,6.71]:
  light(stop,(x,-.376,2.451),(1,.81,.529),69,2.143,(x,-4.53,.51),.486)
 vending(stop,(1.146,-.766,.01),teal);vending(stop,(2.245,-.766,.01),red)
 for i in [-1,1]:
  sign=obj('Totem',pos=(7.449,-225+i*18.951,0),rot=(0,0,pi if i>0 else 0))
  rod('Post',(0,0,-.073),(0,0,7.863),.19,white,sign)
  box('Lightbox',(0,0,6.54),(2.72,.47,2.75),teal,sign,.054)
  box('Lightbox',(0,0,4.192),(2.7,.47,1.895),carbon,sign,.053)
  for face in [-1,1]:
   for legend,z,w,ma in [('H',6.793,1.041,ice),('HARUNA OIL',5.614,2.28,ice),('レギュラー',4.741,1.72,paper),('1 3 6',3.912,1.893,lit)]:
    lettering('Totem type',legend,(0,.241*face,z),w,ma,sign,0 if face<0 else pi)
 # At the overlook the road on the valley floor is picked out by window lights.
 group('Valley • Nagano road')
 a=Batch()
 for i in range(733):
  x=r(-436,-74);y=r(-1215,-542);z=floor(x,y)
  if z>16 or -1028<y<-970 or -1079<y<-1020 and x<-99 or y<-1070 and x<-161:continue
  w=r(4.27,11.06);d=r(4.613,10.22);h=choice([3.08,5.573,8.417,11.84])
  a.box((x,y,z+h*.5-1.7),(w,d,h+3.4),choice(walls));a.box((x,y,z+h),(w+.38,d+.387,.365),choice(roofs))
  for sign in [-1,1]:
   for j in np.arange(1.88,h-.69,2.886):
    if rng.random()<.54:a.box((x+sign*(w*.5+.02),y,z+j),(.067,d*.481,1.048),choice(warm))
    if rng.random()<.48:a.box((x,y+sign*(d*.5+.02),z+j),(w*.438,.067,1.048),choice(warm))
 a.finish('Valley buildings')
 def change(rain,night,f=None):
  for socket,mul in lamps:valkey(socket,mul*night,f)
  for o,p,always in fixtures:prop(o.data,'energy',p*max(always,night),f)
 return change
