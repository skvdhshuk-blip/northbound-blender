"""Decode the film, verify the two deliveries and measure audio alignment."""
from pathlib import Path
from fractions import Fraction
import json, subprocess, sys
import numpy as np
from timeline import shots,DURATION,FPS,COUNT
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'music'/'Northbound.flac'
def read(*args):
 return subprocess.check_output(list(map(str,args)))
def ff(*args):
 return read('ffmpeg','-v','error','-xerror','-nostdin',*args)
def digest(path,stream,codec,fmt):
 return ff('-i',path,'-map',stream,'-c',codec,'-f','hash','-hash',fmt,'-').decode().strip().split('=')[1]
def stream(path):
 return json.loads(read('ffprobe','-v','error','-show_streams','-show_format','-of','json',path))['streams']
def wave(path,start,channel='0:a:0'):
 return np.frombuffer(ff('-ss',f'{start:.9f}','-t','0.96','-i',path,'-map',channel,'-ac','1','-f','f32le','-'),dtype='<f4')
def alignment(path,start,when,track):
 source=SOURCE if track==0 else ROOT/'music'/'WithRoad.flac'
 a=wave(source,start+when);b=wave(path,when,f'0:a:{track}');d=min(len(a),len(b));w=np.hanning(d)
 a=a[:d]*w;b=b[:d]*w
 x=np.fft.irfft(np.fft.rfft(a)*np.conj(np.fft.rfft(b)),n=d)
 peak=x.argmax();delay=int(peak if peak<d//2 else peak-d)
 return {'t':when,'delay_samples':delay,'correlation':round(float(x.max()/np.sqrt((a*a).sum()*(b*b).sum())),6)}
def verify(path,count,start,duration,master):
 video,*audio=stream(path)
 assert (video['codec_name'],video['codec_tag_string'],video['width'],video['height'])==('hevc','hvc1',3840,2160)
 assert (video['color_space'],video['pix_fmt'],video['color_range'])==('bt709','yuv420p10le','tv')
 assert int(video['nb_frames'])==count and Fraction(video['avg_frame_rate'])==FPS
 assert float(video['start_time'])==0 and abs(float(video['duration'])-count/FPS)<.0001
 assert len(audio)==(1 if master else 2)
 for i,st in enumerate(audio):
  assert st['codec_name']==('alac' if master else 'aac')
  assert st['disposition']['default']==int(i==0)
  assert st['channels']==2 and int(st['sample_rate'])==44100
  assert abs(float(st['duration'])-min(duration,DURATION-start))<.001 and abs(float(st['start_time']))<.001
 result={'name':path.name,'bytes':path.stat().st_size,'video_frames':count,'duration':float(video['duration']),
         'audio':[dict(codec=s['codec_name'],title=s['tags']['handler_name'],duration=float(s['duration'])) for s in audio],
         'HEVC_sha256':digest(path,'0:v:0','copy','sha256')}
 if master:
  assert int(audio[0]['bits_per_raw_sample'])==24
  result['pcm24_md5']=digest(path,'0:a:0','pcm_s24le','md5')
  assert result['pcm24_md5']==digest(SOURCE,'0:a:0','pcm_s24le','md5')
  ff('-i',path,'-map','0:a:0','-f','null','-')
 else:
  ff('-i',path,'-map','0:v:0','-map','0:a','-f','null','-')
  marks=[.4,13.,90.,186.,222.,285.,292.8] if count==COUNT else [.1,duration-1.07]
  for track,record in enumerate(result['audio']):
   record['alignment']=[alignment(path,start,t,track) for t in marks]
   assert all(abs(r['delay_samples'])<5 and r['correlation']>.96 for r in record['alignment']),record
 print(result,flush=True)
 return result
if __name__=='__main__':
 (ROOT/'review').mkdir(exist_ok=True)
 if len(sys.argv)==3:
  first,last=map(int,sys.argv[1:])
  a=shots[first-1];b=shots[last-1];n=b.end-a.start+1
  verify(ROOT/'review'/f'Take-{first:02d}-{last:02d}.mp4',n,a.t0,n/FPS,False)
 else:
  film=ROOT/'film'
  report=[verify(film/'Northbound-4K.mp4',COUNT,0,DURATION,False),verify(film/'Northbound-4K-ALAC.mov',COUNT,0,DURATION,True)]
  assert report[0]['HEVC_sha256']==report[1]['HEVC_sha256']
  (ROOT/'review'/'Delivery.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
