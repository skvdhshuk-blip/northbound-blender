"""Render the photograph that is mounted on the instant print in shots 40, 53 and 83."""
import os,sys,bpy as b
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from film import *
setup(38,100);metal();S.render.use_motion_blur=False
take=Film();cinema()
take.at(shots[41],frame(136.22))
lens(take.cam,take.snap@V((0,-1.47,1.54)),take.snap@V((.013,0,1.415)),48.,5.4)
S.render.resolution_x=S.render.resolution_y=1648
S.render.image_settings.quality=100
render('assets/July21.jpg')
