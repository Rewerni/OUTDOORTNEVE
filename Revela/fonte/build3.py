import re, base64, io, sys, numpy as np
sys.path.insert(0,'.')
from geo import T as T0
import math as _m
TH=_m.radians(7); K=1.26; C=(6050,1640); U0=(2005,1535)
def T(u,v):
    du,dv=u-U0[0],v-U0[1]
    return np.array([C[0]+K*(du*_m.cos(TH)-dv*_m.sin(TH)), C[1]+K*(du*_m.sin(TH)+dv*_m.cos(TH))])
e0=T(0,0); M=(K*_m.cos(TH),K*_m.sin(TH),-K*_m.sin(TH),K*_m.cos(TH),e0[0],e0[1])
dmus=T(2560,430)-T0(2560,430); dfood=T(2560,2350)-T0(2560,2350)
from PIL import Image
src=open('user.svg').read()
L=src.split('\n')
def b64(path,fmt='png',im=None):
    if im is None: return base64.b64encode(open(path,'rb').read()).decode()
    b=io.BytesIO(); im.save(b,fmt.upper() if fmt!='jpg' else 'JPEG',quality=88); return base64.b64encode(b.getvalue()).decode()
# --- celular com a área do mapa vazada
ph=Image.open('image5.png').convert('RGBA'); a=np.asarray(ph).copy()
X0,Y0,X1,Y1=1528,941,2422,1884
reg=a[Y0:Y1,X0:X1]; keep=np.zeros(reg.shape[:2],bool)
by0,by1,bx0,bx1=1565-Y0,1812-Y0,2298-X0,2414-X0
lum=reg[...,:3].mean(-1); keep[by0:by1,bx0:bx1]=lum[by0:by1,bx0:bx1]<150
reg[...,3]=np.where(keep,reg[...,3],0); a[Y0:Y1,X0:X1]=reg
Image.fromarray(a).crop((1380,380,2620,2700)).save('celular_tela_vazada.png',optimize=True)
CX,CY=1380,380
m=M; mat=f'matrix({m[0]:.6f} {m[1]:.6f} {m[2]:.6f} {m[3]:.6f} {m[4]:.3f} {m[5]:.3f})'
# --- mapa do app recortado na tela
poly=[T(u,v) for u,v in [(X0-2,Y0-2),(X1+2,Y0-2),(X1+2,Y1+2),(X0-2,Y1+2)]]
pa=np.array(poly); x0,y0=np.floor(pa.min(0)).astype(int); x1,y1=np.ceil(pa.max(0)).astype(int)
app=Image.open('mapa_app_full.png').crop((x0-3600,y0,x1-3600,y1))
pts=' '.join(f'{x:.1f},{y:.1f}' for x,y in poly)
def pin(u,v,c,s=1.0,halo=True):
    g=f'<g transform="translate({u} {v}) scale({s})">'
    if halo: g+=f'<circle cy="-34" r="78" fill="{c}" fill-opacity="0.16"/><circle cy="-34" r="50" fill="{c}" fill-opacity="0.18"/>'
    g+=(f'<ellipse cy="2" rx="16" ry="6" fill="#0B1A24" fill-opacity="0.25"/>'
        f'<path d="M0 0C-6-14-30-34-30-58a30 30 0 0 1 60 0C30-34 6-14 0 0Z" fill="{c}" stroke="#fff" stroke-width="3"/>'
        f'<circle cy="-58" r="11" fill="#fff"/></g>')
    return g
pins=''.join([pin(1690,1080,'#F45B88',1.35),pin(2030,1040,'#1C3E52'),pin(1880,1300,'#28BCD3',1.15),
              pin(2200,1190,'#EAC168',1.15),pin(1640,1420,'#1C3E52'),pin(2120,1460,'#F45B88',0.95)])
pins+='<circle cx="1960" cy="1180" r="34" fill="#4A90E2" fill-opacity="0.22"/><circle cx="1960" cy="1180" r="15" fill="#3B82F6" stroke="#fff" stroke-width="5"/>'
btn=''
screen=(f'<g id="Interface-mapa-revelado"><clipPath id="clipTela"><polygon points="{pts}"/></clipPath>'
 f'<image id="Mapa-no-app" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" clip-path="url(#clipTela)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64(0,"jpg",app)}"/></g>')
phone=(f'<g id="Smartphone" filter="url(#phSh)"><image transform="{mat}" x="{CX}" y="{CY}" width="1240" height="2320" href="data:image/png;base64,{b64("celular_tela_vazada.png")}"/></g>'
 f'<g id="Pins-no-app" transform="{mat}">{pins}</g>')
# --- luz suave em volta do celular (o app "acende" a região)
glow=('<filter id="phSh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="-50" dy="70" stdDeviation="70" flood-color="#06222E" flood-opacity="0.5"/></filter>'
      '<radialGradient id="glowRev" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.22"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>'
      '<ellipse id="Luz-do-app" cx="6050" cy="1600" rx="2300" ry="1700" fill="url(#glowRev)"/>')
# --- headline editável
hl=('<g id="Headline" font-family="Poppins" font-weight="700" font-size="352" letter-spacing="-5" fill="#FFFFFF">'
    '<text x="470" y="893">O seu <tspan fill="#F45B88">novo app</tspan></text>'
    '<text x="470" y="1225">para descobrir</text><text x="470" y="1557">eventos ao redor.</text></g>')
import math
from outer import TIP, mperdeg
def bill(lon,lat,b=-40,sc=1.1,tip=(7300,2450)):
    kx,ky=mperdeg(); e=(lon-TIP[0])*kx; n=(lat-TIP[1])*ky; t=math.radians(b)
    dx=e*math.cos(t)-n*math.sin(t); dy=-e*math.sin(t)-n*math.cos(t)
    return tip[0]+dx/sc, tip[1]+dy/sc
labs='<g id="Bairros" font-family="Inter" font-weight="600" font-size="62" letter-spacing="6" fill="#1C3E52" fill-opacity="0.62" text-anchor="middle">'
for nm,ll in [('PONTA VERDE',(-35.7034,-9.6605)),('JATIÚCA',(-35.7061,-9.6503)),('MANGABEIRAS',(-35.7147,-9.647))]:
    x,y=bill(*ll); print(nm,round(x),round(y)); labs+=f'<text x="{x:.0f}" y="{y:.0f}">{nm}</text>'
labs+='</g>'
Image.open('mapa_app_full.png').convert('RGB').save('mapa_app_full.jpg',quality=84)
rev=('<radialGradient id="revG" cx="6050" cy="1550" r="2300" gradientUnits="userSpaceOnUse" gradientTransform="translate(6050 1550) scale(1 0.78) translate(-6050 -1550)">'
 '<stop offset="0" stop-color="#fff"/><stop offset="0.52" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
 '<mask id="revM" maskUnits="userSpaceOnUse" x="3600" y="0" width="5400" height="3000"><rect x="3600" width="5400" height="3000" fill="url(#revG)"/></mask>'
 '<g id="Revelacao-do-mapa" mask="url(#mask0_61_887)">'
 '<rect id="Veu-cidade-adormecida" x="3600" width="5400" height="3000" fill="#1C3E52" fill-opacity="0.5"/>'
 f'<image id="Mapa-ativo-revelado" x="3600" y="0" width="5400" height="3000" mask="url(#revM)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64("mapa_app_full.jpg")}"/>'
 '<g id="Ondas-de-revelacao" fill="none" stroke="#FFFFFF">'
 '<ellipse cx="6050" cy="1550" rx="1550" ry="1210" stroke-opacity="0.55" stroke-width="8"/>'
 '<ellipse cx="6050" cy="1550" rx="1950" ry="1520" stroke-opacity="0.32" stroke-width="6" stroke-dasharray="18 26"/>'
 '<ellipse cx="6050" cy="1550" rx="2350" ry="1830" stroke-opacity="0.18" stroke-width="4"/></g></g>'
 '<g id="Luz-dos-cards">'
 '<radialGradient id="gP"><stop offset="0" stop-color="#F45B88" stop-opacity="0.45"/><stop offset="1" stop-color="#F45B88" stop-opacity="0"/></radialGradient>'
 '<radialGradient id="gY"><stop offset="0" stop-color="#FFC857" stop-opacity="0.45"/><stop offset="1" stop-color="#FFC857" stop-opacity="0"/></radialGradient>'
 '<radialGradient id="gC"><stop offset="0" stop-color="#28BCD3" stop-opacity="0.45"/><stop offset="1" stop-color="#28BCD3" stop-opacity="0"/></radialGradient>'
 '<ellipse cx="4750" cy="1100" rx="900" ry="800" fill="url(#gP)"/><ellipse cx="4700" cy="2300" rx="750" ry="600" fill="url(#gY)"/>'
 '<ellipse cx="7700" cy="1360" rx="800" ry="700" fill="url(#gC)"/></g>')
glow=rev+glow+labs
def blk(a,b): return '\n'.join(L[a:b+1])
def mv(a,b,tx,ty,s=1.0,idn=''):
    return f'<g id="{idn}" transform="translate({tx} {ty}) scale({s})">'+blk(a,b)+'</g>'
out=[]
i=0
skip=set(range(44,96))|set(range(30,34))|set(range(36,40))|set(range(165,169))|set(range(204,209))|set(range(249,341))|set(range(96,137))|set(range(341,433))
for i,l in enumerate(L):
    if i==35: out.append(l); out.append(glow); continue
    if i==137:  # fim do grupo do mapa
        out.append(l); continue
    if i in skip:
        if i==165: out.append(hl)
        if i==204: out.append(screen); out.append(phone)
        continue
    if i==209: out.append(f'<g id="Icone-musica-3D" transform="translate({dmus[0]:.0f} {dmus[1]:.0f})">')
    if i==433: out.append(f'<g id="Icone-gastronomia-3D" transform="translate({dfood[0]:.0f} {dfood[1]:.0f})">')
    if i==474:
        out.append('</g>')  # fecha musica? (abaixo tratado)
    out.append(l)
s='\n'.join(out)
# corrige: fechar o grupo do ícone de música logo após a linha 248
s=s.replace(L[248]+'\n'+L[433] if False else L[248], L[248]+'</g>',1)

# cards: Eventos (protagonista, saindo da tela), Gastronomia e Lugares em profundidade
cards=(mv(341,389,-1260,180,1.0,'Card-Eventos')).replace('translate(-1260 180) scale(1.0)','translate(-4079 130) scale(1.38)')
cards+=mv(96,136,0,0,1,'Card-Gastronomia').replace('translate(0 0) scale(1)','translate(-285 937) scale(0.86)')
cards+=mv(390,432,0,0,1,'Card-Lugares').replace('translate(0 0) scale(1)','translate(453 345) scale(0.86)')
s=s.replace('<g id="Icone-gastronomia-3D"','<g id="Cards-3D">'+cards+'</g>\n<g id="Icone-gastronomia-3D"',1)
s=re.sub(r'(<image id="image0_61_887" width=")2700(" height=")1500(" preserveAspectRatio="none" xlink:href=")data:image/jpeg;base64,[^"]+',
         lambda mm: mm.group(1)+'5400'+mm.group(2)+'3000'+mm.group(3)+'data:image/jpeg;base64,'+b64('mapa_externo.jpg'),s)
s=s.replace('<use xlink:href="#image0_61_887" transform="scale(0.00037037 0.000666667)"/>','<use xlink:href="#image0_61_887" transform="scale(0.000185185 0.000333333)"/>')
open('TNEVE-Outdoor-Revela-Editavel.svg','w').write(s)
print('ok',len(s)//1024,'KB')
