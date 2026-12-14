"""Lenses, rig arcs, tracking positions and optical focal pulls for each setup."""
from stage import *
from route import main,branch
from drive import rise
def camera(film,shot,n,t,u,p,d,m,f):
 cam=film.cam;pa=d.mat;pb=m.mat;a=film.body;b=film.sedan
 r=film.reye;g=film.meye;ra=film.man;ga=film.girl;dock=film.dock;jet=film.jet
 v=film.ren;w=film.mio
 def aim(eye,target,mm,stop=4.,focus=None,roll=0):
  dist=None if focus==None else (float(focus) if isinstance(focus,(float,int)) else (V(focus)-V(eye)).length)
  lens(cam,eye,target,mm,stop,dist,roll,f)
 def rig(root,eye,target,mm,stop=4.,focus=None,roll=0):
  aim(root@V(eye),root@V(target),mm,stop,focus,roll)
 def face(root,eye,target,mm,down=.029,stop=3.5,dx=0,roll=0,inset=0.):
  origin=root@V(eye)
  look=target-down*Z+root.to_3x3()@V((dx,0,0))
  # Move the rig into the cabin to clear the blade, preserving the subject's scale.
  if inset:origin=origin.lerp(look,inset)
  aim(origin,look,mm*(1.-inset),stop,target,roll)
 def A(eye,target,mm,stop=4.8,focus=None,roll=0):rig(a,eye,target,mm,stop,focus,roll)
 def B(eye,target,mm,stop=4.8,focus=None,roll=0):rig(b,eye,target,mm,stop,focus,roll)
 def fly(s,x,z,look,lateral,h,mm,stop=5.6,focus=None,roll=0):
  aim(main.pt(s,x,z),main.pt(look,lateral,h),mm,stop,focus,roll)
 def chase(rd,q,dx,ds,dz,ax,bs,az,mm,stop=5.6,roll=0):
  aim(rd.pt(q+ds,dx,dz),rd.pt(q+bs,ax,az),mm,stop,roll=roll)
 # A wet road. Start with a planted telephoto, then release into the moving car.
 if n==1:
  cam0=main.pt(1102.7,1.278,1.121+.297*p)
  tg=main.pt(d.s,1.872,.838)
  aim(cam0,tg,107.-63.*p,4.36,tg)
 elif n==2:
  fly(d.s-7.-3.*u,1.783-.958*p,9.4+6.4*u,d.s+.42,1.67,.334,37.-4.*p,5.6,roll=-.037+.055*p)
 elif n==3:A((1.787-.41*p,-3.694+.468*p,.441+.425*u),(.405,-1.806,.567),57+8*p,4.8,roll=.024)
 elif n==4:A((-1.687-.314*u,-.741-.33*p,.248+.131*u),(-.727,-1.178,.286),33.,5.,roll=-.032)
 elif n==5:chase(main,d.s,.071-.62*p,-9.51+3.533*u,1.42-.763*p,d.x,d.v*.017,.72,50.-11.*p,5.5,-.021*sin(pi*u))
 elif n==6:face(a,(.306-.067*u,-.332-.062*p,1.094),r,57+7.*p,.024,3.7,-.017)
 elif n==7:A((-.306+.061*p,.011,.927+.028*u),(-.358,-.516,.792),47+11*p,5.32,a@V((-.365,-.52,.789)),roll=.008)
 elif n==8:chase(main,d.s,-.908+.58*p,-12.344+3.119*p,2.59-1.314*u,1.51,3.,1.296,36+4*p,6.1)
 elif n==9:face(a,(-.394+.196*p,-2.351+.119*u,1.181),r,117+14*p,.019,5.4,.041,-.023)
 elif n==10:A((-.283+.113*p,-.373-.057*u,1.068),(.379,.233,.919),30+10*p,3.54)
 # An encounter and the memory of the journey they once shared.
 elif n==11:
  q=V((.008,-.157,1.171))
  A((.209+.013*p,.191,1.083),q,64.+20.*p,7.15,.417+.45*ramp(.084,.563,u))
 elif n==12:
  eye=V((6.721-.643*p,-77.861+.806*u,1.436+.115*u))
  aim(eye,g-Z*(.192-.084*p)+V((-.093,0,0)),58+6*p,3.51,g)
 elif n==13:
  eye=a@V((-.318+.039*p,-.367,1.015+.063*p))
  tg=w.right.lerp(g-Z*.027,.54+.46*ramp(.373,.857,u))
  aim(eye,tg,28.45+10.65*p,4.73,w.right.lerp(g,ramp(.322,.756,u)))
 elif n==14:face(a,(.082-.075*p,-1.565,1.127),.5*(r+g),38.4,.051,5.2)
 elif n==15:face(a,(-.353+.014*u,-.233-.146*p,1.049),g,48+4.*p,.024,3.85,-.044)
 elif n==16:face(a,(.321+.09*p,-.271+.043*u,1.052),r,54-5.*p,.024,3.539,.039)
 elif n==17:chase(main,d.s,-1.471+1.41*p,-6.834-5.228*u,1.278+1.394*p,1.719,1.17,.86,40.,5.7)
 elif n in (18,85):
  eye=dock@V((1.41+1.02*p,-.668+.226*p,1.549))
  target=dock@V((13.039,.11,1.116))
  aim(eye,target,36.+8.*p,6.7,(r+g)*.5 if n==18 else target)
 elif n==19:
  eye=jet@V((-.381+.279*p,-2.611+.664*u,1.491))
  aim(eye,g-Z*.069+V((0,.041,0)),72.+4.*p,3.11,g)
 # Across the road. The door closes at the first chorus.
 elif n==20:
  eye=a@V((.093,-.108,1.008))
  aim(eye,g-Z*.128,71.+28.*p,4.73,1.18+14.44*ramp(.14,.737,u))
 elif n==21:
  eye=V((-3.386+.695*u,-241.36+.776*u,.785+.574*p))
  aim(eye,(8.111,-225.7,1.715),38.2+3.993*u,5.42,g)
 elif n==22:
  eye=V((4.782+.833*p,-225.779-.168*p,1.507))
  aim(eye,g-Z*.091+V((0,.062,0)),79.+6.*p,3.46,g)
 elif n==23:face(a,(.112+.109*p,-.534-.035*u,1.076),r,63+4.1*u,.024,3.6,.041,inset=.20)
 elif n==24:
  eye=V((3.061+.563*p,-231.177+.695*p,.433+.266*p))
  aim(eye,(m.centre*.802+g*.198)+Z*.461,54.-19.*p,4.86,m.centre+Z*.733)
 elif n==25:
  eye=V((9.628+.294*u,-223.863-.282*p,1.514))
  aim(eye,g.lerp(b@V((.652,.009,.983)),.147+.292*p),46.+11.*p,3.82,g)
 elif n==26:
  # Inside the windscreen, kept clear of the curved pane as the shot edges in.
  eye=b@V((.046-.069*p,-.84+.031*p,1.058+.024*p))
  q=b@V((-.018+.026*p,.008,1.02+.026*p))
  aim(eye,q,21.35+1.01*p,5.6,film.driver_eye.lerp(g,ramp(.26,.96,u)))
 elif n==27:face(b,(1.886+.237*p,.092+.111*u,1.225-.039*u),g,53.+8.*p,.051,3.83,.026)
 elif n==28:
  eye=V((4.219-.254*p,-219.338-.436*u,.623+.336*p))
  aim(eye,m.centre+Z*.679,43.+23.*p,4.51,m.centre+Z*.747)
 elif n==29:
  face(a,(.193-.019*p,-.483+.021*p,1.049+.048*u),r,61.+11.*p,.032,3.518,.022-.02*p,inset=.15)
 elif n==30:
  point=v.left.lerp(a@V((0,-.301,.55)),.879)
  aim(a@V((.215,.068,1.047)),point,42.4+3.*p,4.98,point)
 elif n==31:A((-1.18-.73*p,2.792+1.585*u,.36+.318*p),(-.45,1.845,.581),41.,4.3,roll=-.031)
 elif n==32:chase(main,d.s,4.326-.546*p,8.312+1.714*u,.556+.81*p,1.709,-.44,.81,51.5,5.)
 elif n==33:fly(411.-16.*u,-15.51+12.8*p,7.945-3.11*p,d.s+1.344,1.423,.621,37.7+6.24*u,6.,roll=.009)
 elif n in (34,35):
  q=ramp(.0,1.,u)
  target=(a@V((.354,.119,.977))) if n==35 else g-Z*.036
  aim(a@V((-.281+.025*q,-.309-.101*q,1.086)),target,38.+2.*q,3.92,g if n==34 else target)
 elif n==36:chase(main,d.s,1.038+1.45*p,-7.934+.972*u,1.141+.96*p,d.x,.516,.733,41.+2.75*u,4.94)
 elif n==37:fly(495.743+.47*p,14.779-.84*p,1.137,d.s,d.x,.804,57.-25*p,4.6)
 elif n==38:
  fly(481.89-3.*p,5.375-2.61*u,3.211+3.644*u,490.51,11.831,.775,47.-4.*p,6.6)
 elif n in (39,52):face(a,(.383-.052*p,-.317-.079*u,.994-.028*p),r,49.+9.*p,.043,3.462,.019)
 elif n in (40,53):
  cr=film.print0.to_translation()
  eye=a@V((-.151+.052*p,-.018,1.003+.017*u))
  aim(eye,cr+Z*.001,42.+9.*(p if n==40 else 1.-p),5.21,cr)
 # The location and the print share the same camera axis.
 elif n==41:
  eye=film.snap@V((-1.423+.732*p,-2.749+.959*p,1.409+.204*p))
  aim(eye,.487*r+.513*g-Z*.131,47.+6.*p,4.3)
 elif n==42:
  rig(film.snap,(.0,-1.602+.132*p,1.54),(.013,0,1.415),41.8+3.99*p,5.6)
 elif n==43:
  aim(dock@V((19.98+.59*p,-3.41,1.082+.115*p)),V((627.66,-1285.,57.9)),74.+8.1*p,5.,12.+34.*p)
 elif n==44:
  eye=dock@V((5.312-5.86*p,1.063-.577*u,1.358))
  aim(eye,(r+g)*.5-Z*.55,69.-7.*p,6.41)
 elif n==45:
  eye=dock@V((7.107-3.31*u,-.562+.156*u,.218+.103*u))
  aim(eye,(r+g)*.5-Z*1.272,67.+4.*u,4.61)
 elif n==46:
  eye=jet@V((1.088+.616*u,-2.856+.269*p,1.412+.187*u))
  aim(eye,.376*r+.624*g-Z*.143,49.+5.71*p,3.78,g)
 elif n==47:
  eye=jet@V((-.618-.104*u,-1.764+.247*p,1.569))
  aim(eye,g-Z*.037+V((0,-.029,0)),79.+6.36*u,3.71,g)
 elif n==48:
  eye=jet@V((-.849+.19*p,1.264+.095*u,1.611-.018*p))
  aim(eye,g-Z*.082,48.+4.*u,3.88,g)
 elif n==49:
  eye=dock@V((10.72+1.27*p,4.16-2.085*u,1.643))
  aim(eye,.452*r+.548*g-Z*.361,50+4.*p,6.31)
 elif n==50:
  eye=jet@V((1.091-.218*p,-1.38-.052*u,1.56))
  aim(eye,g-Z*.015+V((0,.039,0)),91.-6.1*p,4.97,g)
 elif n==51:
  eye=jet@V((-.337-.39*u,-1.948-.064*p,1.382))
  aim(eye,g-Z*.146-.025*X,45.+4.*p,4.82,g)
 elif n==54:A((-.185-.098*p,.038,.921-.027*u),(-.342,-.51,.781),50.+2.21*p,4.86)
 elif n==55:face(b,(-.301+.057*u,-.391-.02*u,1.151),g,49.+6.314*p,.041,3.918,-.014)
 elif n==56:fly(482.665-2.39*p,8.92+1.038*u,1.099+.943*p,d.s,d.x,.811,48.+2.*p,5.67)
 elif n==57:chase(main,d.s,d.x-2.826-.6*p,-10.543-2.389*u,3.612+2.052*p,d.x*.52+.82,6.41,1.02,42.-1.57*p)
 elif n in (58,66):
  eye=a@V((-.228+.047*u,-.032,1.078))
  target=b@V((.06,.536,1.099))
  if n==66:target=target.lerp(main.pt(920,0,6.38),.312+.239*p)
  aim(eye,target,32+5.*p if n==58 else 39.+6.*u,4.79,target,.003*sin(t*1.439))
 elif n==59:
  fly(d.s-21.073+3.26*u,1.81+.62*p,10.44+1.24*p,d.s+6.71,1.89,.697,29.+1.8*u,7.)
 elif n==60:face(b,(.288-.183*u,-.732+.225*p,1.208),g,45.+1.74*p,.044,4.46,.019)
 elif n==61:face(a,(.295-.052*u,-.437+.121*p,1.121),r,68.+4.*p,.021,4.1,.013,inset=.15)
 elif n==62:chase(main,d.s,-1.757+.719*p,3.881+3.031*u,.583+.149*u,d.x,-.29,.614,41.+5.*p,4.1,-.037)
 elif n==63:
  fly(822.43+1.466*u,-18.41-.691*u,7.71+2.693*p,d.s+9.369,1.873,.818,31.15,6.758)
 elif n in (64,65):
  face(a,(.071-.062*u,-1.486,1.101),r.lerp(a@V((.365,.104,1.017)),.503),36.7,.043,5.17)
 elif n==67:B((-.931-.217*p,5.813-.627*p,.644+.288*u),(-.311,2.177,.693),64.+7.*p,4.29)
 elif n==68:face(a,(.097+.051*p,-.591-.049*p,1.124),r,79.+3.558*p,.013,4.4)
 elif n==69:
  # Follow the midpoint of the two real road alignments as the gap opens.
  mid=(d.centre+m.centre)*.5+Z*.314
  q=main.pt(945)
  eye=q+V((.92-3.521*p,25.-41.64*u,32.63+71.4*(.45*u+.55*u*u)))
  aim(eye,mid+V((0,.491-1.443*p,0)),41.1-5.914*p,7.46,mid,.013-.024*p)
 elif n==70:A((.247+.056*p,.271,1.029+.049*p),(-.36,-.263,.781),40.+4.1*p,4.35,roll=-.027*p)
 elif n==71:
  fly(d.s-6.11,1.51+.86*p,16.63+3.*p,d.s,1.861,.509,32.7+3.311*p,6.41,roll=.076-.133*u)
 elif n==72:
  point=v.left.lerp(a@V((-.006,-.304,.557)),.918)
  aim(a@V((.409,-.136,.827+.058*u)),point,36.-2.18*p,4.98,point,.027)
 elif n==73:A((1.321+.817*p,-3.499-1.441*u,.298+.331*p),(.28,-1.69,.504),42.3+4.2*p,5.28,roll=.023)
 elif n==74:chase(main,d.s,3.349-.64*p,-6.487-1.589*p,.641+1.421*p,d.x,.419,.641,38.+6.*u,4.76,.036*sin(pi*u))
 elif n==75:chase(main,d.s,-.659+.615*u,-7.234-1.659*p,1.836-.327*u,1.583,3.198,1.483,34.+3.422*u,5.43)
 elif n in (76,77):
  target=a@V((.376,.087,1.021)) if n==77 else g
  face(a,(-.198-.034*u,-.278,1.056),target,35.5,.046,3.58)
 elif n==78:face(a,(-.104+.143*u,-.461+.088*u,1.072),r,63.66+5.26*p,.024,3.69)
 elif n==79:
  target=v.face@V((.0291,.0,-.018-.018*p))
  aim(a@V((.192-.068*p,-.333+.037*p,1.113-.044*p)),target,95.+5.*p,6.75,target)
 elif n==80:chase(main,d.s,.16+1.644*p,-7.132-1.396*p,1.466+.19*p,d.x,1.46,.871,43.-9.*p,5.26)
 elif n==81:
  fly(1844.707-.852*u,17.49+1.783*u,2.34-.749*p,d.s+1.01,d.x,.882,70.-42.*p,6.11)
 elif n==82:
  fly(1854.56+2.631*u,19.124-.817*p,1.071-.222*p,d.s,d.x,.711,51.8-9.1*p,4.281)
 elif n==83:
  c=film.print0.to_translation()
  aim(a@V((-.013+.17*p,-.223,1.071+.035*p)),c,53.71+14.13*p,5.27,c)
 elif n==84:
  A((.406+.161*p,.021,1.004-.075*p),(.523,-.446,.751),46.+9.*p,5.6)
 elif n==86:face(a,(.212+.068*p,-.448+.027*p,1.112),r,52.+7.16*p,.029,3.92,.016)
 elif n==87:
  fly(1845.04-1.128*u,19.02+.451*p,1.443+.719*p,d.s+.64,d.x,.766,42.73+4.716*p,5.494)
 elif n==88:
  fly(1939.6,-.75,1.04,1993.,4.3,.9,76.,7.72,38.8+21.*ramp(.012,.374,u))
 else:raise ValueError(n)
