"""Hand props and a camera-print keepsake used in the second verse."""
from stage import *
def spectacles(root):
 frame=obj('Kei | spectacles',parent=root)
 metal=surface('Rim • brushed titanium',(.179,.133,.097),.24,.76)
 acetate=surface('Arm • dark acetate',(.033,.019,.014),.214,.27,Coat_Weight=.479)
 glass=lightfilm('Reading lenses',(.986,.989,.986),.018,.056)
 # Slightly curved, softened rectangular lenses, with an independent nickel bridge.
 for s in (-1,1):
  ring=[]
  for u,v in circle(52):
   x=.035+.0275*math.copysign(abs(u)**.66,u)
   z=-.001+.0183*math.copysign(abs(v)**.68,v)
   ring.append((s*x,-.019+.009*(x/.065)**2-.118*z,z))
  wire('Titanium rim',ring,.00113,metal,frame,True,False)
  face=[(0,i+1,(i+1)%len(ring)+1)[::s] for i in range(len(ring))]
  lens=geo('Prescription lens',[(s*.035,-.0183,-.001)]+ring,face,glass,frame,True)
  lens.visible_shadow=False
  rod('Hinge',(s*.061,-.011,.007),(s*.073,-.007,.007),.00191,metal,frame)
  wire('Temple',[(s*.073,-.007,.007),(s*.076,.007,.007),(s*.078,.044,.006),(s*.081,.085,.004)],.0018,metal,frame)
  wire('Ear grip',[(s*.081,.081,.004),(s*.082,.113,.004),(s*.08,.127,-.014)],.0024,acetate,frame)
 wire('Bridge',[(-.008,-.019,.004),(0,-.0225,.009),(.008,-.019,.004)],.00126,metal,frame)
 return frame
def umbrella():
 p=obj('Eight-panel umbrella')
 frost=lightfilm('Umbrella TPU',(.819,.924,.923),.213,.173)
 trim=surface('Jade seam',(.055,.182,.166),.342,.16)
 shaft=surface('Nickel ribs',(.556,.535,.493),.255,.781)
 alabaster=surface('Ivory plastic',(.774,.799,.747),.382,.062)
 rod('Shaft',(0,0,-.114),(0,0,.953),.0056,shaft,p)
 rod('Grip',(0,0,-.166),(0,0,.057),.0108,alabaster,p)
 wire('J handle',[(0,0,-.141),(0,.002,-.179),(0,.04,-.206),(0,.078,-.188),(0,.079,-.158)],.0125,alabaster,p)
 for j in range(8):
  vs=[];fs=[]
  for k in range(16):
   t=k/15
   for i in range(13):
    a=(j+i/12)*pi/4
    r=t*.556*(1+abs((i-6)/6)**3*.056)
    z=.829-.285*pow(t,1.97)-.023*pow(t,2.9)*abs((i-6)/6)**2+.006*sin(i*pi/12)
    vs.append((r*cos(a),r*sin(a),z));l=k*13+i
    if k*i:fs.append((l-14,l-1,l,l-13))
  geo('Translucent gore',vs,fs,frost,p,True)
  wire('Sprung rib',vs[::13],.002,shaft,p,bezier=False,res=0)
  wire('Taped seam',vs[-13:],.0024,trim,p,bezier=False,res=0)
  rod('Spreader',(0,0,.465),vs[8*13],.0023,shaft,p,n=7)
  ball('End cap',vs[-13],(.006,.006,.013),alabaster,p,n=10)
 rod('Tip',(0,0,.824),(0,0,.905),.011,alabaster,p,n=9,r1=.007)
 return p
def bottle():
 p=obj('Ramune')
 alu=surface('Anodised',(.641,.663,.663),.28,.82)
 cream=surface('Milk white',(.912,.771,.589),.332,.23)
 label=surface('Lake green',(.013,.434,.381),.227,.34,Coat_Weight=.38)
 dark=surface('Can opening',(.019,.022,.019),.263,.54)
 rod('Aluminium', (0,0,-.058),(0,0,.064),.032,label,p,32,be=.004)
 for d in [-1,1]:
  rod('Rolled edge',(0,0,d*.059),(0,0,d*.068),.031,alu,p,28,.028)
  wire('Rim',[(x*.026,y*.026,.068*d) for x,y in circle(26)],.0013,alu,p,True)
  rod('Label edge',(0,0,d*.045),(0,0,d*.048),.0326,cream,p,32)
 ball('Tab',(0,-.011,.068),(.008,.011,.0009),dark,p,n=16)
 box('Ring',(0,.007,.069),(.011,.018,.001),alu,p,.00036)
 for i,ch in enumerate('ラムネ'):lettering('Cider',ch,(0,-.0323,.022-i*.022),.019,cream,p,depth=.00011)
 return p
def keepsake():
 p=obj('One instant print')
 ivory=surface('Instant film',(.852,.769,.651),.42)
 ink=surface('Ink',(.047,.044,.04),.471)
 printmat=surface('Silver halide',(.551,.426,.286),.245,.092,Coat_Weight=.31,Coat_Roughness=.162)
 path=A/'July21.jpg'
 if path.exists():
  t=printmat.node_tree;bs=pbs(printmat)
  q=image_tex(t,path);link(t,q.outputs[0],bs.inputs['Base Color'])
  link(t,q.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.22
 box('Paper',(0,.00069,0),(.112,.001,.124),ivory,p,.00032)
 vs=[(-.049,0,-.041),(.049,0,-.041),(.049,0,.057),(-.049,0,.057)]
 geo('Exposed',vs,[(0,1,2,3)],printmat,p,uv=[(0,0),(1,0),(1,1),(0,1)])
 lettering('Date',"05   7   21",(.024,-.00014,-.05),.038,ink,p,depth=.000038)
 return p
def cleardrop():
 m=surface('Saltwater',(.773,.846,.865),.097,.061,.057,(.42,.624,.68),Transmission_Weight=.953,IOR=1.333)
 p=obj('Single tear')
 ball('Bead',(0,.00013,0),(.00164,.00133,.00282),m,p,16)
 ball('Catchlight',(.00072,-.00126,.00082),(.00031,.00022,.00042),surface('Moisture glint',(.93,.814,.67),.081,.91,3.21),p,n=12)
 return p
def tearpath(ren):
 vs=np.empty(3*len(ren.ob.data.vertices),dtype='f')
 ren.ob.data.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3)-np.array(ren.eye)
 x,y,z=vs.T;path=[]
 for u in np.linspace(0,1,55):
  qx=.0305+.0093*u+.0027*sin(u*pi)
  qz=-.007-u*.065
  d=(x-qx)**2+(z-qz)**2+(y>.043)
  ids=np.argpartition(d,7)[:7];w=1/(1e-7+d[ids]);w/=w.sum()
  qy=np.dot(w,y[ids])
  path.append(V((qx,qy-.00062,qz)))
 return path
def droppos(path,u):
 a=clip(u)*53.99;i=int(a);return path[i].lerp(path[i+1],a-i)
def conceal(o,f=None):
 place(o,M.Translation((0,0,-82)),f)
class Props:
 def __init__(self,ren):
  group('Personal effects')
  self.can=bottle();self.shade=umbrella();self.print=keepsake();self.tear=cleardrop()
  self.path=tearpath(ren)
  self.card=lamp('Map light','AREA',(0,0,0),(1.,.802,.526),.15,.18,(0,0,-1),self.print,False)
  self.card.location=(0,-.14,.16);self.card.rotation_euler=(V((0,0,0))-self.card.location).to_track_quat('-Z','Y').to_euler()
  self.card.visible_glossy=False
  self.card.visible_camera=False
