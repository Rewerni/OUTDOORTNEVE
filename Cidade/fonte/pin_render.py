"""Pin 3D renderizado (ray marching em numpy): pin oficial TNEVE (gota com furo branco) extrudado com bisel, material acetinado."""
import numpy as np, sys
from PIL import Image

def hex2rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def srgb2lin(c): return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def lin2srgb(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)

R=1.0; Hc=1.62; T=0.30; B=0.21; r1=0.06   # raio da cabeça, distância ponta→centro, meia espessura, bisel, raio da ponta
HOLE=0.43
def sd_uneven_capsule(px,py,ra,rb,h):
    # iq: ponta (raio ra) em (0,0), círculo (raio rb) em (0,h)
    px=np.abs(px); b=(ra-rb)/h; a=np.sqrt(1-b*b); k=px*(-b)+py*a
    c1=np.sqrt(px*px+py*py)-ra; c2=np.sqrt(px*px+(py-h)**2)-rb; c3=px*a+py*b-ra
    return np.where(k<0,c1,np.where(k>a*h,c2,c3))
def scene(x,y,z):
    d2=sd_uneven_capsule(x,y,r1,R,Hc)
    # extrusão arredondada
    pil=0.07*np.clip(-d2/0.7,0,1)**0.7
    wx=d2+B; wy=np.abs(z)-T-pil+B
    body=np.sqrt(np.maximum(wx,0)**2+np.maximum(wy,0)**2)+np.minimum(np.maximum(wx,wy),0)-B
    # rebaixo do furo na face frontal (z>0)
    dc=np.sqrt(x*x+(y-Hc)**2)
    rec=np.maximum(dc-HOLE*1.12, -(z-T*0.55))
    rec=rec-0.035
    body=np.maximum(body,-rec)
    # pérola branca
    pearl=np.sqrt(x*x+(y-Hc)**2+(z-T*0.18)**2)-HOLE*0.98
    return np.minimum(body,pearl), (pearl<body)

def render(color, out, W=900, Hh=1300, ss=2, yaw=24, pitch=-8):
    """Retorna (imagem RGBA recortada, (x,y) da ponta)."""
    W2,H2=W*ss,Hh*ss
    yawr,pir=np.radians(yaw),np.radians(pitch)
    # câmera ortográfica girada
    cy,sy=np.cos(yawr),np.sin(yawr); cp,sp=np.cos(pir),np.sin(pir)
    def rot(v):  # mundo←câmera
        x,y,z=v; x1=x*cy+z*sy; z1=-x*sy+z*cy; y2=y*cp-z1*sp; z2=y*sp+z1*cp; return x1,y2,z2
    span=3.3/ W * 1.0
    u=(np.arange(W2)-W2/2+0.5)/ss*span; v=(Hh*0.62-(np.arange(H2)+0.5)/ss)*span + 0.0
    U,V=np.meshgrid(u,v)
    o=rot((U,V,np.full_like(U,6.0))); d=rot((np.zeros_like(U),np.zeros_like(U),-np.ones_like(U)))
    ox,oy,oz=o; dx,dy,dz=d
    t=np.zeros_like(U); hit=np.zeros(U.shape,bool); alive=np.ones(U.shape,bool)
    for i in range(140):
        px,py,pz=ox+dx*t,oy+dy*t,oz+dz*t
        dist,_=scene(px[alive],py[alive],pz[alive])
        tt=t[alive]+dist*0.9
        h=dist<1e-4; idx=np.where(alive)
        hit[idx[0][h],idx[1][h]]=True
        t[alive]=tt
        far=tt>12
        a2=alive.copy(); a2[idx]=~(h|far); alive=a2
        if not alive.any(): break
    px,py,pz=ox+dx*t,oy+dy*t,oz+dz*t
    e=1e-3
    def f(x,y,z): return scene(x,y,z)[0]
    nx=f(px+e,py,pz)-f(px-e,py,pz); ny=f(px,py+e,pz)-f(px,py-e,pz); nz=f(px,py,pz+e)-f(px,py,pz-e)
    nl=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx,ny,nz=nx/nl,ny/nl,nz/nl
    _,isp=scene(px,py,pz)
    base=srgb2lin(hex2rgb(color)); white=srgb2lin(hex2rgb('#FBFCFE'))
    alb=np.where(isp[...,None],white,base)
    vx,vy,vz=-dx,-dy,-dz
    def norm(a): a=np.array(a,float); return a/np.linalg.norm(a)
    key=norm([-0.45,0.9,0.5]); fill=norm([0.9,-0.1,0.5]); rim=norm([0.75,0.45,-0.5])
    ndl=lambda L: np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)
    # AO
    ao=np.ones_like(t)
    for k,s in enumerate([0.04,0.09,0.16,0.26]):
        dd=f(px+nx*s,py+ny*s,pz+nz*s); ao-= (s-dd)*(0.9/(k+1))
    ao=np.clip(ao,0.35,1)
    # hemisfério (céu claro, chão petróleo)
    sky=srgb2lin(hex2rgb('#F4FAFC')); gnd=srgb2lin(hex2rgb('#2A4F60'))
    hem=(ny[...,None]*0.5+0.5)*sky+(0.5-ny[...,None]*0.5)*gnd
    diff=(alb*(0.9*ndl(key)[...,None]*np.array([1.0,0.98,0.95])+0.22*ndl(fill)[...,None]*np.array([0.85,0.95,1.0])+0.38*hem)+alb*alb*0.18)*ao[...,None]
    # especular acetinado (blinn) + fresnel
    def spec(L,p):
        hx,hy,hz=L[0]+vx,L[1]+vy,L[2]+vz; hl=np.sqrt(hx*hx+hy*hy+hz*hz); 
        return np.clip((nx*hx+ny*hy+nz*hz)/hl,0,1)**p
    ndv=np.clip(nx*vx+ny*vy+nz*vz,0,1); fres=0.04+0.96*(1-ndv)**5
    gloss=np.where(isp,1.0,0.75)
    sp=(0.42*spec(key,70)+0.10*spec(key,10)+0.12*spec(fill,28))*gloss
    rimc=0.9*ndl(rim)*(1-ndv)**1.5
    # reflexo de softbox (faixa vertical clara)
    rx=2*ndv*nx-vx; ry=2*ndv*ny-vy
    box=np.exp(-((rx+0.5)/0.16)**2)*np.clip(ry*1.4+0.2,0,1)*0.45
    col=diff+(sp+rimc*0.6+box*fres*3)[...,None]*np.array([1,1,1])+fres[...,None]*hem*0.35
    col=lin2srgb(col*1.02)
    rgba=np.zeros((H2,W2,4)); rgba[...,:3]=col; rgba[...,3]=hit
    img=Image.fromarray((rgba*255).astype(np.uint8),'RGBA').resize((W,Hh),Image.LANCZOS)
    # posição da ponta (0,0,0) e do centro da cabeça na imagem
    a=np.asarray(img)[...,3]; ys,xs=np.where(a>8)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    pad=4; img=img.crop((x0-pad,y0-pad,x1+pad+1,y1+pad+1))
    a=np.asarray(img)[...,3]; yb=np.where(a.max(1)>40)[0].max(); xb=np.where(a[yb]>40)[0].mean()
    img.save(out); return img,(float(xb),float(yb))

if __name__=='__main__':
    render(sys.argv[1], sys.argv[2], W=int(sys.argv[3]) if len(sys.argv)>3 else 600, Hh=int(sys.argv[4]) if len(sys.argv)>4 else 860)
