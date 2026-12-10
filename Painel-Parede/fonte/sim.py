import numpy as np, cv2
from PIL import Image
ph=np.asarray(Image.open('/tmp/claude-0/-home-user-OUTDOORTNEVE/063e7248-fee8-5fea-aff6-3e3f3f7a4b34/images/35.webp').convert('RGB')).astype(np.float32)
art=np.asarray(Image.open('w2.png').convert('RGB')).astype(np.float32)
h,w=art.shape[:2]
src=np.float32([[0,0],[w,0],[w,h],[0,h]]); dst=np.float32([[168,384],[1108,340],[1108,1325],[152,1292]])
M=cv2.getPerspectiveTransform(src,dst)
wa=cv2.warpPerspective(art,M,(1200,1600),flags=cv2.INTER_AREA)
quad=cv2.warpPerspective(np.ones((h,w),np.float32),M,(1200,1600))
hsv=cv2.cvtColor(ph.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
wall=((hsv[...,1]<45)&(hsv[...,2]>130)).astype(np.float32)
for x0,y0,x1,y1 in [(455,395,765,545),(205,365,290,445),(360,880,445,945),(935,1235,970,1290)]:
    wall[y0:y1,x0:x1]=0
wall=cv2.morphologyEx(wall,cv2.MORPH_OPEN,np.ones((5,5)))
wall=cv2.GaussianBlur(wall,(5,5),0)*quad
L=cv2.GaussianBlur(ph.mean(2),(61,61),0); shade=np.clip(L/np.percentile(L[quad>0.5],90),0.55,1.05)[...,None]
out=ph*(1-wall[...,None])+wa*shade*wall[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('TNEVE-Painel-Parede-Simulacao.png')
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).resize((600,800)).save('s_small.png')
