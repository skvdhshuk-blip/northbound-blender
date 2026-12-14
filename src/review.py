"""Take measurements inside each cut and flag any discontinuities for visual review."""
from pathlib import Path
import sys,json
from PIL import Image
import cv2
import numpy as np
from timeline import shots,COUNT
ROOT=Path(__file__).resolve().parents[1]
cv2.setNumThreads(1)
def inspect(take):
 records=[]
 last=None
 for f in range(take.start,take.end+1):
  p=ROOT/'frames'/f'North_{f:04}.jpg'
  if not p.is_file():continue
  with Image.open(p) as im:
   assert im.size==(3840,2160),f
  raw=cv2.imread(str(p),cv2.IMREAD_REDUCED_COLOR_8)
  assert raw is not None,f
  gray=cv2.cvtColor(raw,cv2.COLOR_BGR2GRAY)
  mad=float(cv2.absdiff(last,raw).mean()) if last is not None else 0.
  records.append((f,float(gray.mean()),float(gray.std()),mad))
  last=raw
 if len(records)<2:return None
 ids,luma,contrast,motion=np.array(records).T
 changes=np.abs(np.diff(luma))
 bad=(changes>max(np.median(changes)*10,11.))|(motion[1:]>max(17.,np.median(motion[1:])*4.5))
 freeze=motion[1:]<.003
 return {'shot':take.num,'name':take.name,'frames':len(ids),'darkest':int(ids[luma.argmin()]),'luma_min':round(luma.min(),2),
  'luma_max':round(luma.max(),2),'contrast_min':round(contrast.min(),2),'motion_median':round(np.median(motion[1:]),3),
  'motion_peak':round(max(motion),3),'peak_frame':int(ids[motion.argmax()]),
  'review':[int(f) for f in ids[1:][bad]],'repeat':[int(f) for f in ids[1:][freeze]]}
if __name__=='__main__':
 (ROOT/'review').mkdir(exist_ok=True)
 selected=set(map(int,sys.argv[1:]))
 rows=[r for take in shots if not selected or take.num in selected if (r:=inspect(take)) is not None]
 n=sum(r['frames'] for r in rows)
 for r in rows:
  if selected or r['luma_min']<12 or r['review'] or r['repeat']:print(r)
 print('Total',n,'frames in',len(rows),'shots')
 if n==COUNT:
  (ROOT/'review'/'Motion.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
