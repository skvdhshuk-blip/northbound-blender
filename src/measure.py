"""Local song analysis, no network or audio copies needed."""
import subprocess, numpy as np,json, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
src=ROOT/'music'
song=ROOT/"music"/"Northbound.flac"
def audio(rate=11025,ch=1):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(song),'-map','0:a:0','-f','f32le','-ac',str(ch),'-ar',str(rate),'-']),dtype='<f4').reshape(-1,ch)
def measure():
 sr=11025
 a=audio(sr).ravel();d=len(a)/sr
 lrc=[int(m)*60+float(s) for m,s in re.findall(r'\[(\d+):(\d+\.\d+)\]',next(src.glob('*.lrc')).read_text())]
 step=110
 chunks=np.lib.stride_tricks.sliding_window_view(a,1024)[::step]
 stamps=(np.arange(len(chunks))*step+512)/sr
 env=np.sqrt((chunks**2).mean(axis=1))
 onsets=[]
 for b in range(0,len(chunks),800):
  vals=np.abs(np.fft.rfft(chunks[b:b+800]*np.hanning(1024),axis=1))
  onsets.extend(np.log1p(vals[:,:380]*3).astype('f'))
 x=np.array(onsets)
 flux=np.maximum(0,x[1:]-x[:-1]).mean(axis=1);flux=np.r_[0,flux]
 tt=np.linspace(0,d,int(round(d*100))+1)
 f=np.interp(tt,stamps,flux)
 g=f-np.convolve(f,np.ones(51)/51,'same')
 acc=np.fft.irfft(np.abs(np.fft.rfft(g,2*len(g)))**2)[:400]
 print('rhythm peaks (lags)',[(i,round(acc[i]/acc[0],2)) for i in sorted(range(35,175),key=lambda i:-acc[i])[:12]])
 best=(-1,0,0)
 for beat in np.arange(.435,.465,.000015):
  for phase in np.arange(0,beat,.01):
   four=np.arange(phase,d,beat)
   corr=np.interp(four,tt,g).mean()
   if corr>best[0]:best=(float(corr),beat,phase)
 _,beat,phase=best
 beats=np.arange(phase,d,beat)
 print('duration',d,len(a),'grid',60/beat,phase)
 print('landmarks')
 for i,t in enumerate(lrc):
  idx=int(np.argmin(abs(beats-t)))
  inside=np.where(abs(stamps-t)<.23)[0]
  print(f'{i:>2}   {t:7.2f}   {idx:>3}    nearest beat {beats[idx]:7.3f}   transient {stamps[inside[np.argmax(flux[inside])]]:7.3f}')
 out={'source':song.name,'duration':d,'frames':round(24*d),'tempo':float(60/beat),'phase':float(phase),'lrc':lrc,'beat_times':np.round(beats,4).tolist(),'rms_db_10Hz':np.round(20*np.log10(env[::10].astype(float)+1e-7),2).tolist(),'attacks':np.round(stamps[np.where((flux>np.percentile(flux,93))&(flux>=np.roll(flux,-1))&(flux>np.roll(flux,1)))],4).tolist()}
 (ROOT/'timing.json').write_text(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':measure()
