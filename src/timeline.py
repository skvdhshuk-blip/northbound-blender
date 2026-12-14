"""Edit decision list. 01:00:00:00 source starts at frame 1, 24.000 fps."""
from math import sin,cos,pi
from pathlib import Path
import csv
FPS=24;DURATION=294.24;COUNT=round(DURATION*FPS)
# Names describe the setups, not titles added to the image.
CUT=[
(0.,'Switchback','雾里的第一束车灯','blue'),
(4.18,'Rain line','山路俯拍','blue'),
(7.42,'Halogen','弹起的车灯','blue'),
(10.95,'Contact','轮胎切开积水','blue'),
(13.54,'Runner','跟车掠过弯道','blue'),
(17.19,'No sleep','他看着前方','blue'),
(20.31,'Clock','转速攀升','blue'),
(23.79,'Portal','驶入隧道','blue'),
(27.09,'Pulses','钠灯间隔','blue'),
(31.04,'Right seat','空下来的位置','blue'),
(35.57,'Glass','店门前的反射','summer'),
(38.94,'Soda','她带着汽水回头','summer'),
(42.92,'Buckle','安全带轻轻弹回','summer'),
(45.59,'Pair','短暂的对视','summer'),
(47.40,'Warm side','她转向车窗','summer'),
(50.74,'Answer','没有说出口的回答','summer'),
(53.94,'Road trip','午后街区','summer'),
(56.72,'Two shadows','码头上两个人','gold'),
(60.29,'Turn','湖面反光','gold'),
(64.39,'Streak','雨水隔开她的脸','gray'),
(67.81,'Stop','加油站的白光','blue'),
(71.45,'Umbrella','透明伞下','blue'),
(75.99,'Across','隔着一条街','blue'),
(78.94,'Obsidian','一辆黑车缓缓靠近','blue'),
(82.14,'Threshold','车门前的犹豫','blue'),
(85.89,'Other buckle','相同的动作','blue'),
(88.53,'Seal','车窗合上','blue'),
(90.10,'First departure','尾灯在雨里远去','blue'),
(93.92,'After','他看向空位','blue'),
(97.35,'Select','挂入一挡','blue'),
(99.27,'Release','起步','blue'),
(101.22,'Passing shops','街灯后退','blue'),
(104.46,'Viaduct','桥上的车','blue'),
(107.23,'Then','阳光里的她','summer'),
(109.56,'Now','同一把座椅','blue'),
(112.58,'Braking','减速入弯','blue'),
(116.22,'Refuge','离开车道','blue'),
(119.72,'Afterglow','停在山腰','blue'),
(123.24,'Still','雨刷间歇','blue'),
(126.81,'Print','手里的相片','blue'),
(130.41,'Behind the print','拍下照片之前','gold'),
(134.02,'Click','两人靠近','gold'),
(136.94,'Surface','水面和倒影','gold'),
(139.67,'Rear glass','远去的码头','gold'),
(143.34,'On foot','相伴的脚步','gold'),
(147.09,'Wait','晚风停了一下','gold'),
(151.38,'Away','她慢慢转过身','gold'),
(154.97,'Distance','从他的肩后看去','gold'),
(157.79,'Backlight','靠近又停下','gold'),
(161.48,'Eyes','垂下的目光','gold'),
(165.05,'Falling hand','没有挥完的手','gold'),
(168.22,'Dissolve','山腰的雨','night'),
(172.03,'Lower','相片放下','night'),
(175.84,'Restart','仪表重新亮起','night'),
(180.06,'Passenger','她回望窗外','blue'),
(182.64,'Merge','重新汇入车道','night'),
(185.96,'Hunt','另一对尾灯','night'),
(189.65,'Gap','雨刷扫过前挡','night'),
(194.03,'Together','同向行驶','night'),
(197.64,'Side window','她看着灯光掠过','night'),
(201.40,'Hold','他握紧方向盘','night'),
(204.99,'Flank','湿路并线','night'),
(208.44,'Bridge','第二座桥','night'),
(211.12,'Summer reprise','笑声的记忆','summer'),
(213.79,'Alone','无人回应','night'),
(216.45,'Choice','指路牌','night'),
(219.34,'Signal','转向灯','night'),
(221.32,'Resolve','他的目光收回','night'),
(222.73,'Divide','分岔','blue'),
(230.,'Unwind','方向盘回转','blue'),
(232.51,'Apex','第一道发夹弯','blue'),
(235.47,'Lower gear','换挡','blue'),
(237.49,'Throttle','加速出弯','blue'),
(239.87,'Countercurve','第二道发夹弯','blue'),
(242.93,'Tunnel mouth','隧道入口','blue'),
(245.25,'Echo','回忆里的副驾','gold'),
(247.87,'Silence','灯影穿过空座','blue'),
(250.13,'Salt','眼角的光','blue'),
(252.32,'Breath','泪水落下','blue'),
(256.23,'Daybreak','隧道出口','dawn'),
(260.21,'Shore','湖边拂晓','dawn'),
(264.03,'Arrival','停在原地','dawn'),
(267.69,'Keepsake','留给副驾的照片','dawn'),
(271.36,'Vent','风口拨回原位','dawn'),
(274.51,'No shadows','没有人的码头','sunup'),
(278.17,'Peace','再看一眼','sunup'),
(282.43,'Leave','重新出发','sunup'),
(285.78,'North','空镜','sunup'),
]
def frame(t):return round(t*FPS)+1
def secs(f):return (f-1)/FPS
class Shot:
 def __init__(self,i):
  self.index=i;self.num=i+1
  self.cue,self.slug,self.name,self.sky=CUT[i]
  self.start=frame(self.cue)
  self.end=frame(CUT[i+1][0])-1 if i+1<len(CUT) else COUNT
  self.count=self.end-self.start+1
  self.t0=secs(self.start);self.t1=secs(self.end+1)
  self.duration=self.count/FPS
 def local(self,f):return (f-self.start)/max(1,self.count-1)
 def at(self,u):return self.start+round((self.end-self.start)*u)
 def __repr__(self):return f'{self.num:02} • {self.slug} / {self.name}'
shots=[Shot(i) for i in range(len(CUT))]
def shot_at(f):return next(q for q in shots if q.start<=f<=q.end)
def tc(f):
 d,s=divmod(f-1,FPS);m,d=divmod(d,60)
 return f'00:{m:02}:{d:02}:{s:02}'
def manifest():
 root=Path(__file__).resolve().parents[1]
 with (root/'shots'/'Edit.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['镜号','入点','出点(不含)','首帧','尾帧','帧数','镜头','内容','光线'])
  for sh in shots:w.writerow([f'{sh.num:02}',tc(sh.start),tc(sh.end+1),sh.start,sh.end,sh.count,sh.slug,sh.name,sh.sky])
if __name__=='__main__':manifest()
