"""Extra-sample publicity frames rendered from the same camera animation."""
import os,sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import ROOT,S,metal,render
from timeline import shots
out=ROOT/'review'/'Stills'
out.mkdir(exist_ok=True,parents=True)
metal()
bpy.context.preferences.addons['cycles'].preferences.metalrt='OFF'
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_depth='16'
S.render.image_settings.compression=40
S.cycles.samples=48
S.cycles.use_adaptive_sampling=True
S.cycles.adaptive_min_samples=12
S.cycles.adaptive_threshold=.024
S.cycles.denoising_prefilter='ACCURATE'
S.cycles.denoising_quality='HIGH'
stills=[(1,.193),(8,.79),(13,.123),(15,.92),(18,.53),(22,.31),(24,.733),(26,.465),(30,.645),(31,.46),(40,.381),
        (42,.753),(47,.444),(50,.593),(60,.327),(69,.483),(79,.487),(84,.36),(85,.231),(88,.332)]
selection={int(n) for n in os.getenv('SHOTS','').split()}
for n,u in stills:
 if selection and n not in selection:continue
 sh=shots[n-1];f=sh.at(u)
 target=out/f'{n:02d}-{sh.slug.replace(" ","-")}.png'
 if target.is_file():continue
 S.frame_set(f)
 render(out/'exposing.png')
 (out/'exposing.png').replace(target)
