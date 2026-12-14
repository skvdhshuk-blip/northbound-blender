"""Topography, distant ranges, groves, roadside understory and a lakeshore."""
from stage import *
from route import main,branch,smooth,WALLS
from collections import defaultdict
def heightlookup():
 # A local height grid cut by the surveyed road ribbons, the valley and a volcanic lake.
 cx,cy=828.,-1286.
 def bowl(x,y):return ((x-cx)/235)**2+((y-cy)/289)**2
 def hill(x,y):
  return .31*np.cos(.0182*x-.0031*y)+.32*np.sin(.021*y+.0051*x)+.17*np.cos(.032*(x-y))+.09*np.cos(.066*(x+.5*y))+.07*np.sin(.136*y+.093*x)+.025*np.sin(.391*x-.14*y)+.023*np.cos(.467*y)
 step=6;xs=np.arange(-888,1620,step);ys=np.arange(-2112,672,step)
 x,y=np.meshgrid(xs,ys)
 routes=np.vstack([main.p[::18],branch.p[::18]])
 tr=np.r_[main.t[::18],branch.t[::18]-9999]
 rho=np.full(x.shape,1e12);near=np.zeros(x.shape);s=np.zeros(x.shape)
 for i in range(0,x.shape[0],8):
  d2=(x[i:i+8,:,None]-routes[:,0])**2+(y[i:i+8,:,None]-routes[:,1])**2
  q=np.argmin(d2,axis=2);rho[i:i+8]=np.sqrt(np.min(d2,axis=2));near[i:i+8]=routes[q,2];s[i:i+8]=tr[q]
 h=hill(x,y)
 u=near-.512+smooth((rho-8)/109)*(23+h*51)
 u+=smooth((rho-62)/275)*(57+149*h)
 u-=smooth((rho-18)/87)*(67*np.exp(-((x+128)/182)**2-((y+688)/286)**2))
 u-=smooth((rho-26)/72)*(64*np.exp(-((x+178)/292)**2-((y+1200)/304)**2))
 # Town and parking lots sit on graded terraces.
 town=(x>-74)&(x<74)&(y>=-342)
 u=np.where(town,-.127,u)
 u-=smooth((s-351)/11)*smooth((428-s)/11)*8.2
 u-=smooth((s-808)/11)*smooth((866-s)/11)*6.8
 # The tunnel has a separate rock roof above the lining, cut out below.
 u+=smooth((s-1480)/20)*smooth((1650-s)/23)*smooth((rho-11)/16)*24.
 u=np.where((s>444)&(s<545)&(rho<25),np.minimum(u,4.87),u)
 u=np.where((s>1754)&(s<2004)&(rho<32),np.minimum(u,54.5),u)
 dock=(x>566)&(x<598)&(y<-1121)&(y>-1400);u=np.where(dock,54.83,u)
 b0=bowl(x,y)
 u=np.where(b0<1.43,52.6+smooth((b0-1.04)/.45)*(u-52.6),u)
 u=np.where(dock,54.91,u)
 # Away from the road cut, the mountains were formed by broad volcanic slopes.
 z0=54.37+smooth((b0-1.03)/.93)*(24.+17*h)
 z0+=72*np.exp(-((x-1262)/147)**2-((y+1406)/183)**2)*(1+.106*h)
 z0+=32*np.exp(-((x-1138)/133)**2-((y+1140)/187)**2)*(1+.26*h)
 z0+=18*np.exp(-((x-967)/121)**2-((y+1660)/87)**2)*(1+.27*h)
 u+=smooth((x-663)/184)*smooth((b0-1.05)/.3)*(z0-u)
 blurred=u.copy()
 for i in range(28):
  gate=(np.roll(blurred,1,0)+np.roll(blurred,-1,0)+np.roll(blurred,1,1)+np.roll(blurred,-1,1))*.25
  blurred=.38*blurred+.62*gate
 u+=smooth((rho-54)/78)*(blurred-u)*smooth((b0-1.08)/.3)
 u-=smooth((rho-93)/196)*smooth((656-x)/248)*np.maximum(0,u-42)*.495
 u+=smooth((rho-77)/79)*smooth((b0-1.11)/.71)*h*3.48
 nx=len(xs);ny=len(ys)
 id0=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
 ids=np.stack([id0,id0+1,id0+nx+1,id0+nx],1)
 verts=np.stack([x.ravel(),y.ravel(),u.ravel()],axis=1)
 mat=pbr('Forest earth','forest_ground_05',6.52,.7,.14,(.359,.519,.338))
 geo('Haruna basin • road cut',verts.tolist(),ids.tolist(),mat,smooth=True)
 def floor(a,b):
  i=clip((a-xs[0])/step,0,nx-1.001);j=clip((b-ys[0])/step,0,ny-1.001);k=int(i);l=int(j);i-=k;j-=l
  return mix(mix(u[l,k],u[l,k+1],i),mix(u[l+1,k],u[l+1,k+1],i),j)
 def safe(a,b):
  i=int(clip(round((a-xs[0])/step),0,nx-1));j=int(clip(round((b-ys[0])/step),0,ny-1))
  if -64<a<118 and -1001<b<-870:return False
  return rho[j,i]>(10 if s[j,i]>335 else 46) and bowl(a,b)>1.095 and not(450<s[j,i]<545 and rho[j,i]<24) and not(1778<s[j,i]<1985 and rho[j,i]<32)
 return floor,safe
def canopy_mats():
 pal=[(.037,.077,.038),(.074,.133,.043),(.122,.184,.046),(.046,.131,.058),(.118,.154,.027),(.048,.083,.035),(.135,.186,.083)]
 mats=[]
 for i,c in enumerate(pal):
  m=surface('Foliage '+str(i),c,.608,0.,Specular_IOR_Level=.24)
  t=m.node_tree;bs=pbs(m)
  r=node(t,'ObjectInfo',-713,105).outputs['Random']
  link(t,blend(t,r,rgba(tuple(a*.63 for a in c)),rgba(tuple(a*1.46 for a in c))),bs.inputs['Base Color'])
  # A portion of the backlight filters through each individual leaf.
  trans=node(t,'BsdfTranslucent',30,270)
  link(t,bs.inputs['Base Color'].links[0].from_socket,trans.inputs[0])
  mix=socket(t,'MixShader',.845,trans.outputs[0],bs.outputs[0],375,140)
  link(t,mix.outputs[0],t.nodes.get('Material Output').inputs[0])
  mats.append(m)
 return mats
def leaf(k,pt,axis,side,bend,col):
 # The two sides fold about the midrib, ending in a slightly drooping apex.
 mid=pt+axis*.442
 k.add([pt,mid+side,mid+bend,mid-side,pt+axis-bend*.77],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],col)
def needle_tree(rng,bark,mats,h,detail):
 # Layered branching, drooping tips and separate twig clusters.
 r=rng.uniform; k=Batch()
 crown=r(.098,.183);base=V((0,0,-1.4))
 top=V((r(-.51,.51),r(-.51,.51),h))
 if detail:
  k.rod(base,top,h*r(.009,.016),bark,10,.025)
  for i in range(10):
   a=r(0,2*pi);k.rod(V((.11*cos(a),.11*sin(a),.31)),V((.59*cos(a),.58*sin(a),-.184)),.074,bark,5,.021)
  layers,n=22,9
 else:
  k.rod(base,top,h*.009,bark,6,.027);layers,n=8,5
 start=r(.195,.41)
 material=rng.choice([mats[0],mats[3],mats[5],mats[1]])
 for j in range(layers):
  t=mix(start,.991,(j+r(0,.61))/layers)
  p=top*t;radius=crown*h*pow((1.-t),.621)+.177
  for i in range(n):
   a=(i+r(-.22,.29))*2*pi/n+j*2.404
   u=V((cos(a),sin(a),0));v=V((-u.y,u.x,0))
   length=radius*r(.65,1.146)
   incline=r(-.3,.2)+t*.22
   tip=p+(u+Z*incline)*length
   col=material if rng.random()<.76 else rng.choice([mats[1],mats[5],mats[3],mats[6]])
   if detail:
    k.rod(p,p.lerp(tip,.775),.034,bark,4,.007)
    for l in range(8):
     f=(l+r(.5,1.5))*.106
     pt=p.lerp(tip,f)-Z*(sin(f*pi)*.061*length)
     span=r(.28,.51)*length*(1.36-f)
     for side in [-1,1]:
      delta=(side*v*r(.39,.71)+u*.68+Z*r(-.76,.16))*span
      q=pt+delta
      s1=(u*.039+v*.03)*span
      k.add([pt,q-s1-Z*.064,pt+u*span*.34+Z*.039,q+s1],[ (0,1,2),(2,1,3)],col)
      droop=r(.062,.26) if l%2 else .144
      # Small cedar sprays grow along both edges of the secondary shoot.
      for m in range(5):
       fr=(m+.62)/5.58
       origin=pt+delta*fr
       x=(u-v*side*.49)*(-1 if m%2==0 else 1)*(1.12-fr*.74)
       tip0=origin+delta*.24+x*(.125+span*.132)-Z*droop*.48
       k.add([origin,tip0+u*.015,tip0+v*.025-Z*.074,origin-Z*.033],[(0,1,2),(0,2,3)],col)
   left=p.lerp(tip,.49)+v*length*.218-Z*length*.16
   right=p.lerp(tip,.54)-v*length*.237-Z*length*.21
   lower=tip+Z*r(-.29,.081)
   if not detail:k.add([p,left,lower,right,p.lerp(tip,.7)+Z*length*.062],[(0,4,1),(0,3,4),(1,4,2),(2,4,3)],col)
   else:k.polygon([tip-u*.31,tip-u*.226-v*.035,lower+u*.109,tip+v*.025],col)
 return mesh('Japanese cedar',k.v,k.f,k.mats,indices=k.ids)
def canopy_tree(rng,bark,pal,h,detail):
 k=Batch();r=rng.uniform
 fine=random.Random(round(h*81093));jitter=fine.uniform
 a=V((0,0,-1.18));root=V((r(-.21,.21),r(-.21,.21),h*r(.27,.41)))
 k.rod(a,root,h*.021,bark,10,h*.014)
 for j in range(9 if detail else 5):
  angle=j*2.3999
  length=h*r(.27,.48)
  end=root+V((cos(angle)*length*.63,sin(angle)*length*.63,length))
  k.rod(root-Z*r(0,.82),end,h*.011,bark,6,.029)
  for i in range(5 if detail else 2):
   t=i*2.399+j;center=end+V((cos(t)*length*.34,sin(t)*length*.34,r(-.7,1.52)))
   k.rod(end,center,.047,bark,4,.009)
   reach=r(.1,.19)*h;col=rng.choice([pal[1],pal[2],pal[3],pal[4]])
   # Forked limbs, short shoots and clusters of folded leaves.
   ring=[center+V((u*r(.64,.91),v*r(.64,.91),r(-.31,.27)))*reach for u,v in circle(9)]
   for ap in ring:k.rod(center,ap,.012,bark,4,.0022)
   for t in range(96 if detail else 12):
    q=r(0,2*pi);d=r(.28,1.09)*reach
    c=center+V((cos(q)*d,sin(q)*d,(r(-.33,.71)-d*.067)*reach))
    size=r(.108,.237) if detail else r(.22,.5)
    u=V((cos(q),sin(q),r(-.96,.56)));v=V((-u.y,u.x,r(-.085,.085)))
    shade=rng.choice(pal) if t%4==0 else col
    join=ring[round(q*9/(2*pi))%9]
    k.rod(center.lerp(join,min(.97,d/reach)),c,.004,bark,3,.001)
    for step in range(4):
     angle=.19+step*1.438+jitter(-.42,.51)
     d0=u*cos(angle)+v*sin(angle)
     d1=v*cos(angle)-u*sin(angle)
     blade=(d0+Z*jitter(-.48,.25))*size*jitter(.73,1.09)
     side=(d1+Z*jitter(-.83,.73))*size*jitter(.18,.32)
     leaf(k,c-u*(step*.052),blade,side,Z*size*jitter(.063,.184),fine.choice(pal) if step==3 else shade)
 return mesh('Broadleaf crowns',k.v,k.f,k.mats,indices=k.ids)
def verge_clump(rng,pal,large):
 k=Batch();r=rng.uniform
 for i in range(69 if large else 39):
  p=V((r(-.79,.8),r(-.758,.758),-.13))
  a=r(0,2*pi);d=V((cos(a),sin(a),0));v=V((-d.y,d.x,0));h=r(.28,.84) if large else r(.18,.48)
  mid=p+d*h*.23+Z*h*.76;end=mid+d*h*r(.3,.67)+Z*h*r(-.13,.35);w=.047 if large else .017
  c=rng.choice(pal)
  k.add([p-v*w*.45,p+v*w*.45,mid+v*w,mid-v*w,end],[(0,1,2,3),(2,4,3)],c)
 return mesh('Reed tussock',k.v,k.f,k.mats,indices=k.ids)
def instances(label,geo0,points):
 if not points:return
 dat=mesh(label,points,[])
 scatter=obj(label,dat)
 scatter.instance_type='VERTS';scatter.show_instancer_for_render=False;scatter.show_instancer_for_viewport=False
 obj(label+' • source',geo0,parent=scatter)
def low_cover(floor,at,pal,bark):
 # Clumps of Sasa and ferns follow the terrain outside the guardrail.
 rng=random.Random(278600);r=rng.uniform
 clumps=[]
 dead=surface('Dried culm',(.207,.133,.052),.851)
 for i in range(9):
  k=Batch();height=r(.31,.65) if i<4 else r(.87,1.79)
  for stem in range(17 if i<4 else 28):
   angle=r(0,2*pi);v=V((cos(angle),sin(angle),0))
   p=v*r(.08,.76)-Z*.24
   tip=p+v*height*r(.07,.62)+Z*(height*r(.61,1.14)+.205)
   k.rod(p,tip,r(.005,.013),dead if stem%8==0 else bark,4,.002)
   for j in range(13):
    u=(j+r(.11,.84))/13.
    origin=p.lerp(tip,.41+u*.59)
    phi=angle+j*2.4+r(-.41,.55)
    ax=V((cos(phi),sin(phi),r(-.62,.31)+u*.58))*r(.11,.31)
    cross=V((-sin(phi),cos(phi),r(-.31,.36)))*r(.018,.056)
    col=dead if rng.random()<.046 else rng.choice(pal[:6] if u<.7 else pal)
    leaf(k,origin,ax,cross,Z*r(.026,.083),col)
  if i<4:
   for j in range(12):
    a=r(0,2*pi);v=V((cos(a),sin(a),0));w=V((-v.y,v.x,0))
    p=v*r(.14,.81)-Z*.055
    for l in range(14):
     u=l/14.;root=p+v*u*.56+Z*(.72*u-.48*u*u)
     for side in [-1,1]:
      axis=(w*side+v*.376+Z*.27)*(.117-.062*u)
      leaf(k,root,axis,v*.014,Z*.023,pal[3] if l%3 else pal[4])
  clumps.append(mesh('Sasa and fern',k.v,k.f,k.mats,indices=k.ids))
 rocky=[]
 stone=weather('Water-darkened basalt',(.117,.105,.077),.73,scale=7.42,amount=.74,dist=.028)
 moss=weather('Moss',(.06,.086,.027),.84,scale=25.,amount=.67,dist=.013)
 for i in range(5):
  k=Batch()
  for j in range(8):
   p=V((r(-1.2,1.2),r(-.81,.84),-.12));size=r(.11,.41)
   ring=[p+V((cos(a),sin(a)*.821,.042))*size*r(.721,1.108) for a in np.linspace(0.,2*pi,10,endpoint=False)]
   top=[p+(q-p)*r(.63,.91)+Z*size*r(.36,.81) for q in ring]
   for k0 in range(10):
    j0=(k0+1)%10
    k.polygon([ring[k0]-Z*.334,ring[j0]-Z*.334,ring[j0],ring[k0]],stone)
    k.polygon([ring[k0],ring[j0],top[j0],top[k0]],stone)
    k.polygon([top[k0],top[j0],p+Z*.873*size],moss if i%2 else stone)
  rocky.append(mesh('Weathered lava',k.v,k.f,k.mats,indices=k.ids))
 for rd in (main,branch):
  for sg in (-1,1):
   for s in np.arange(351 if rd==main else 108,rd.hi-8,.873):
    if rd==main and (351<=s<428 or 803<s<870 or 1455<s<1663 or 893<s<992 or (sg==1 and (447<s<535 or 1752<s<1986))):continue
    if rd==branch and s>314:continue
    # Intermittent patches leave the foot of the trees exposed.
    for band in range(3):
     if rng.random()>(.84 if not band else .626)+.124*sin(s*.253+band*4.03):continue
     x0=r(5.48,6.91) if band==0 else r(7.12,11.3) if band==1 else r(11.32,17.2)
     p=rd.pt(s+r(-.67,.67),sg*x0)
     ht=max(floor(p.x,p.y),p.z-.028-.063*(x0-4.37)-max(x0-6.6,0)*.093)
     if band<2 and rng.random()<.21:at(rng.choice(rocky),p.x,p.y,ht+.041)
     if band==0 and rng.random()<.34:continue
     at(rng.choice(clumps[:5] if not band else clumps[3:]),p.x,p.y,ht-.039)
 for a,z,sg,h in WALLS:
  for s in np.arange(a+.3,z-.3,.67):
   if rng.random()<.116:continue
   q=main.pt(s,sg*r(7.11,8.11),h*min(1,(s-a)/9,(z-s)/9)-.16)
   at(rng.choice(clumps),*q)
def forest(floor,safe):
 group('Woodland • Cryptomeria and maple')
 bark=pbr('Cedar bark','japanese_cedar_bark',2.09,.68,0,(.596,.49,.416))
 pal=canopy_mats();r=random.Random(2201)
 woods=[needle_tree(r,bark,pal,r.uniform(12,22),True) for _ in range(6)]
 woods.extend([canopy_tree(r,bark,pal,r.uniform(8,14),True) for _ in range(3)])
 brush=[verge_clump(r,pal,i%2) for i in range(8)]
 far=[needle_tree(r,bark,pal,r.uniform(9,18),False) for i in range(10)]
 locations=defaultdict(list)
 def at(g,x,y,z):locations[g].append((x,y,z))
 for rd in [main,branch]:
  for sg in [-1,1]:
   for s in np.arange(329 if rd==main else 42,rd.hi,2.74):
    if rd==main and (1465<s<1660 or 350<s<429 or 808<s<868 or (sg==1 and (447<s<535 or 1755<s<1985)) or (sg==-1 and 895<s<1000)):continue
    if rd==branch and (s>260 or s<91):continue
    if rd==main and 882<s<1024:continue
    # A second, offset line of mature trees.
    for k in [0,1]:
     station=s+r.uniform(-1.54,1.54)
     offset=r.uniform(6.43+5.1*k,10.65+7.25*k)
     if rd==main and any(a-1<station<z+1 and sg==sign for a,z,sign,h in WALLS):offset+=2.82
     x,y,z=rd.pt(station,sg*offset)
     if rd==main and (570<s<669 or 1078<s<1157):
      # Keep tall branches outside the passing aerial camera corridor.
      if not k:continue
     if r.random()<.818:
      at(r.choice(woods),x,y,min(floor(x,y),z-.12))
   for s in np.arange(305 if rd==main else 44,rd.hi,1.16):
    if rd==main and (1460<s<1660 or 350<s<430 or 803<s<870 or (sg==1 and (445<s<540 or 1756<s<1985)) or (sg==-1 and 905<s<1000)):continue
    if r.random()<.77:
     x,y,z=rd.pt(s+r.uniform(-.66,.66),sg*r.uniform(4.76,6.52))
     at(r.choice(brush),x,y,z-.047)
 # Keep the sightlines clear at the junction and plant a low border.
 for rd,u0,z0 in [(main,884,1026),(branch,48,102)]:
  for s in np.arange(u0,z0,1.41):
   for side in [-1,1]:
    if rd==main and side<0 and 910<s<991:continue
    for j in range(2):
     x,y,z=rd.pt(s,side*r.uniform(5.7,12))
     at(r.choice(brush),x,y,floor(x,y))
    if (rd==main and side==1 or rd==branch and side==-1) and r.random()<.39:
     x,y,z=rd.pt(s,side*r.uniform(15.89,35))
     at(r.choice(woods),x,y,floor(x,y))
 for i in range(965):
  x=r.uniform(-61,113);y=r.uniform(-998,-867)
  # Hedges at the fork, with the grass growing through both verges.
  d2=min(np.min(np.sum((rd.p[::8,:2]-[x,y])**2,axis=1)) for rd in (main,branch))
  if d2<6**2:continue
  z=floor(x,y)
  if d2<9.73**2:
   at(r.choice(brush),x,y,z+.285)
  elif d2>22**2 and r.random()<.55:at(r.choice(woods),x,y,z)
  else:at(r.choice(brush),x,y,z)
 for i in range(39600):
  x=r.uniform(-382,1362);y=r.uniform(-1853,212)
  if safe(x,y):
   z=floor(x,y)
   if -365<x<-18 and -1225<y<-525 and z<13:continue
   if x< -100 and y>-358:continue
   at(r.choice(far),x,y,z-.23)
 # Distant lakeside conifers gathered in stands, not a uniform row skyline.
 for i in range(7100):
  x=r.uniform(750,1251);y=r.uniform(-1660,-960)
  if safe(x,y):
   at(r.choice(far),x,y,floor(x,y)-.166)
 for i in range(570):
  x=r.uniform(-58,58);y=r.uniform(-344,120)
  if abs(x)>36:
   at(r.choice(woods if r.random()<.25 else far),x,y,-.18)
 low_cover(floor,at,pal,bark)
 for i,(me,points) in enumerate(locations.items()):instances(f'Grove {i+1:02}',me,points)
 log('Vegetation',sum(map(len,locations.values())),'instances')
def horizon():
 group('Relief • distant mountains')
 rng=np.random.default_rng(1802)
 for n in range(3):
  c=np.array([270,-728,0]);W=626;L=19
  a=np.linspace(0,2*pi,W)
  h=(156+63*n)+np.sin(5*a+2.71*n)*65+np.sin(13*a+n+.71)*24+np.sin(42*a-n*.63)*9
  v=[]
  for l in range(L):
   d=1360+n*418+l*39+np.sin(a*21+n)*25
   z=(h+rng.normal(0,5,W))*sin(l/(L-1)*pi)-38.
   v.extend(np.stack([np.cos(a)*d,np.sin(a)*d,z],1)+c)
  ids=np.arange(W*L).reshape(L,W)[:-1,:-1].ravel()
  f=np.stack([ids,ids+1,ids+1+W,ids+W],axis=-1)
  geo('Ridgeline',np.asarray(v).tolist(),f.tolist(),weather('Ridge'+str(n),(.059,.137,.104),.73,scale=.107,amount=.71,dist=.18),smooth=True)
def lake(floor):
 group('Lake • landing stage')
 wood=weather('Aged cypress',(.226,.117,.054),.42,.07,22,.796,.00176)
 stain=surface('Black stain',(.05,.031,.021),.46)
 steel=surface('Lake cable',(.121,.14,.16),.372,.636)
 ice=surface('Lake',(.012,.082,.101),.064,.347,Coat_Weight=.39,Coat_Roughness=.082)
 t=ice.node_tree;bs=pbs(ice)
 v=node(t,'Mapping',-1020,90);assign(t,v,Vector=coords(t),Scale=(.916,3.31,1.))
 rip=noise(t,v.outputs[0],1.37,5.,.61);bump(t,bs,rip,.061,.941)
 for f,p in [(1,(0.,0.,0.)),(7062,(42.,12.,0.))]:valkey(v.inputs['Location'],p,f)
 # Geometry and shading both catch the sun and moving sky.
 x,y=np.meshgrid(np.linspace(595,1115,211),np.linspace(-1618,-918,227))
 z=53.96+.051*np.sin(.221*x+.773*y)+.016*np.sin(.98*x-.46*y)
 f=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
 geo('Lake water',np.stack([x,y,z],axis=-1).reshape(-1,3).tolist(),np.stack([f,f+1,f+1+x.shape[1],f+x.shape[1]],axis=1).tolist(),ice,smooth=True)
 p=main.pt(1850,22.8)
 dock=obj('Old landing',pos=p,rot=(0,0,main.yaw(1850)))
 bat=Batch()
 for i in range(97):
  bat.box((.252*i,.0,-.019),(.243,3.203,.107),wood)
 for j in [-1,1]:
  bat.box((12,j*1.218,-.212),(24.41,.241,.32),stain)
  cord=[]
  for i in range(8):
   x=.34+3.31*i
   bat.rod((x,j*1.49,-2.91),(x,j*1.49,.648),.102,wood,14)
   bat.rod((x,j*1.49,.56),(x,j*1.49,.663),.108,steel,14)
   if i:
    wire('Mooring line',[(x-3.31,j*1.49,.506),(x-1.656,j*1.5,.225),(x,j*1.49,.506)],.018,stain,dock)
 bat.finish('Jetty timbers',dock,be=.006)
 for side in [-1,1]:
  rail=Batch()
  for j in range(27):
   y=side*(3+j*3.1)
   rail.rod((1.12,y,-.63),(1.12,y,.793),.097,wood,9)
   if j:
    for z in [.352,.718]:rail.rod((1.12,y,z),(1.12,y-side*3.1,z),.058,wood,8)
  rail.finish('Lakeshore',dock)
 # A small red shrine gate at the waterline.
 vermilion=weather('Shrine lacquer',(.479,.047,.01),.354,.09,8,.22)
 gate=obj('Shrine gate',pos=(628,-1285,53.98),rot=(0,0,.382))
 for x in [-3.1,3.1]:
  rod('Hashira',(x,0,-2),(x*.926,0,6.91),.31,vermilion,gate,n=20,r1=.23)
  rod('Base',(x,0,-1),(x*.98,0,1.2),.344,stain,gate,n=20)
 box('Nuki',(0,0,5.109),(8.43,.263,.343),vermilion,gate,.024)
 box('Gakuzuka',(0,0,5.842),(.593,.363,1.14),vermilion,gate,.024)
 for n in range(-5,6):
  box('Kasagi',(n*.894,0,6.718+.016*n*n),(.943,.58,.471),vermilion,gate,.017,(0,-n*.035,0))
  box('Ridge',(n*.894,0,7.04+.016*n*n),(.944,.765,.19),stain,gate,.011,(0,-n*.035,0))
 for i in range(3):
  boat=obj('Rowboat',pos=(p.x+19+i*2.6,p.y+3.7+i*.38,54.15),rot=(0,0,.126*i))
  paint=surface('Boat'+str(i),[(.064,.198,.254),(.519,.266,.033),(.336,.045,.024)][i],.331,.17)
  ring=circle(26)
  v=[(1.87*x*s,.69*y*s,z) for s,z in [(.41,-.36),(.94,.014),(1.,.175) ] for x,y in ring]
  fs=[(i+j,i+(j+1)%26,i+26+(j+1)%26,i+26+j) for i in [0,26] for j in range(26)]+[tuple(reversed(range(26)))]
  geo('Clinker boat',v,fs,paint,boat,True)
  wire('Gunwale',v[52:],.03,wood,boat,True)
  for x in [-.89,0,.89]:box('Seat',(x,0,.147),(.24,1.26 if x==0 else 1.156,.058),wood,boat,.014)
 # Two benches set back from the dock.
 for sign in [-1,1]:
  p=main.pt(1850+sign*8.5,21.99)
  par=obj('Bench',pos=p,rot=(0,0,main.yaw(1850)))
  for i in range(4):
   box('Slat',(i*.118,0,.434),(.11,1.85,.054),wood,par,.008)
   box('Slat',(-.067-.018*i,0,.576+.114*i),(.053,1.85,.097),wood,par,.008)
  for y in [-.635,.635]:
   for x in [-.033,.361]:rod('Chair leg',(x,y,-.13),(x,y,.429),.029,steel,par)
   rod('Back',(-.046,y,.05),(-.163,y,.93),.029,steel,par)
def land():
 group('Survey • terrain')
 floor,safe=heightlookup();horizon();lake(floor);forest(floor,safe);return floor
