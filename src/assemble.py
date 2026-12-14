"""Encode the native 4K image sequence. No interpolation, duplication or scaling."""
import subprocess,sys
from pathlib import Path
from timeline import shots,COUNT,FPS
ROOT=Path(__file__).resolve().parents[1]
music=ROOT/'music'
film=ROOT/'film'
frames=ROOT/'frames'
film.mkdir(exist_ok=True)
for directory in ('work','review'):(ROOT/directory).mkdir(exist_ok=True)
credit=('Toyota AE86 Sprinter Trueno Zenki by Martin Trafas (Bexxie) '
 'https://sketchfab.com/3d-models/toyota-ae86-sprinter-trueno-zenki-a5737bf3cc9b4179a6e5ebe173ff70d9 and '
 'Mercedes Benz 300d W123 by lazercar '
 'https://sketchfab.com/3d-models/mercedes-benz-300d-w123-8ba814a14e2e41dab69f127bdbf222d8 '
 'under CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . '
 'Modified materials, lighting, plates, interior, rigging and animation. '
 'Unofficial animated music video. Song performed by 周杰伦.')
def run(*args):
 subprocess.run(['ffmpeg','-hide_banner','-y','-loglevel','warning','-stats',*map(str,args)],check=True)
def info(label):
 return ['-map_metadata','-1','-metadata','title=一路向北 · '+label,'-metadata','comment='+credit,
  '-metadata','artist=周杰伦','-metadata','genre=Music Video','-movflags','+faststart']
def encode(start,end,path):
 files=[frames/f'North_{j:04}.jpg' for j in range(start,end+1)]
 for p in files:
  if not p.is_file():raise FileNotFoundError(p)
  with p.open('rb') as v:
   v.seek(-2,2)
   if v.read(2)!=b'\xff\xd9':raise ValueError(p)
 cuts=','.join(f'{(q.start-start)/FPS:.6f}' for q in shots if start<q.start<=end)
 keys=['-force_key_frames',cuts] if cuts else []
 # JPEG full-range YCbCr to video-range Rec.709. Dimensions remain unchanged.
 resample='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le'
 run('-framerate',FPS,'-start_number',start,'-i',frames/'North_%04d.jpg','-frames:v',end-start+1,
     '-map','0:v:0','-vf',resample,'-an','-c:v','libx265','-crf','15','-preset','medium',
     '-x265-params','pools=9:frame-threads=3:log-level=error:aq-mode=3:aq-strength=0.85:open-gop=0:keyint=144:min-keyint=1',
     *keys,'-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-tag:v','hvc1',path)
def version(video,out,title,start=1,end=COUNT,lossless=False):
 section=['-ss',f'{(start-1)/FPS:.9f}','-t',f'{(end-start+1)/FPS:.9f}'] if (start,end)!=(1,COUNT) else []
 inputs=['-i',video,*section,'-i',music/'Northbound.flac']
 streams=['-map','0:v:0','-map','1:a:0']
 if lossless:
  codecs=['-c:a','alac','-sample_fmt','s32p','-bits_per_raw_sample:a','24']
 else:
  inputs.extend([*section,'-i',music/'WithRoad.flac'])
  streams.extend(['-map','2:a:0'])
  codecs=['-c:a','aac','-b:a','320k','-filter:a:0','volume=-1.5dB','-disposition:a:1','0',
          '-metadata:s:a:1','language=zho','-metadata:s:a:1','handler_name=歌曲与雨夜环境声']
 run(*inputs,*streams,'-c:v','copy','-tag:v','hvc1',*codecs,'-disposition:a:0','default',
     *info(title),'-metadata:s:a:0','language=zho','-metadata:s:a:0','handler_name=纯歌曲',out)
def clip(first,last):
 a=shots[first-1].start;b=shots[last-1].end
 video=ROOT/'work'/'take.mp4'
 encode(a,b,video)
 name=f'{first:02d}-{last:02d}'
 version(video,ROOT/'review'/('Take-'+name+'.mp4'),'镜头 '+name,a,b)
def finish():
 video=ROOT/'work'/'Picture-4K.mp4'
 encode(1,COUNT,video)
 version(video,film/'Northbound-4K.mp4','Northbound')
 version(video,film/'Northbound-4K-ALAC.mov','Northbound • 24-bit',lossless=True)
if __name__=='__main__':
 if len(sys.argv)==3:clip(int(sys.argv[1]),int(sys.argv[2]))
 else:finish()
