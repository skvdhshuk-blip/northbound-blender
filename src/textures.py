"""Download the small set of Poly Haven CC0 lighting and surface maps used here."""
import subprocess,json,pathlib,hashlib,concurrent.futures
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'assets'
def get(url):
 return subprocess.check_output(['curl','-H','User-Agent: Northbound-film/1.0','-fsSL','--max-time','120','--retry','2',url])
def fetch(args):
 name,dim,channels=args
 result=json.loads(get('https://api.polyhaven.com/files/'+name))
 for k in channels.split():
  filetype='hdr' if k=='hdri' else 'jpg'
  link=result[k][dim][filetype]
  p=base/(name+'_'+k+'.'+filetype)
  if p.exists() and hashlib.md5(p.read_bytes()).hexdigest()==link['md5']:continue
  data=get(link['url'])
  assert hashlib.md5(data).hexdigest()==link['md5']
  p.write_bytes(data);print(p,len(data),flush=True)
if __name__=='__main__':
 jobs=[(n,'2k','hdri') for n in ['qwantani_sunrise_puresky','kloofendal_overcast_puresky','qwantani_dusk_1_puresky']]
 jobs+=[('asphalt_04','2k','Diffuse nor_gl Rough'),('japanese_cedar_bark','1k','Diffuse'),('forest_ground_05','1k','Diffuse nor_gl'),('concrete_wall_006','1k','Diffuse nor_gl'),('rock_wall_05','1k','Diffuse nor_gl')]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(fetch,jobs))
