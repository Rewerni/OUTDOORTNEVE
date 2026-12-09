import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/224507875595/scratchpad/rev')
from outer import render
from PIL import Image
from scipy import ndimage
CD='/tmp/claude-0/s/224507875595/scratchpad/cidade/'
P=(-40,1.1,(6300,2550))
for n,st in [('r_brand','cidade_style.json'),('r_mask','mask_style.json'),('r_app','app_style.json')]:
    render(n,*P,style=st,pr=2)
mb=np.asarray(Image.open(CD+'r_brand.png').convert('RGB')).astype(np.float32)/255
mk=np.asarray(Image.open(CD+'r_mask.png').convert('L')).astype(np.float32)/255
land=ndimage.binary_opening(mk<0.5,structure=np.ones((9,9)))
lab,nl=ndimage.label(land); sz=ndimage.sum(land,lab,range(1,nl+1)); land=np.isin(lab,1+np.where(sz>20000)[0])
dist=ndimage.distance_transform_edt(~land)
t=np.clip(dist/1000,0,1); t=t*t*(3-2*t)
sea=np.array([0xC2,0xEA,0xF0])/255*(1-t[...,None])+np.array([0x7F,0xCB,0xDB])/255*t[...,None]
foam=np.exp(-dist/26.0)[...,None]*0.35; sea=sea*(1-foam)+foam*np.array([.93,.98,.99])
out=mb*(1-mk[...,None])+sea*mk[...,None]
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('mapa_externo.jpg',quality=90)
Image.open(CD+'r_app.png').convert('RGB').save('mapa_app_full.png')
print('ok')
