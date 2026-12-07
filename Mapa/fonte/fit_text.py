import re, json, sys
from svgelements import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
import os
s=open('../work/frame6_stripped.svg').read()
body=s[s.index('<g clip-path'):s.index('<defs>')]
# top-level children list in order (same as bbox.js): parse lines at depth 1
import xml.etree.ElementTree as ET
root=ET.fromstring(s)
ns='{http://www.w3.org/2000/svg}'
g=root.find(ns+'g'); kids=list(g)
def subpaths(d):
    parts=re.split(r'(?=M)',d.strip()); return [p for p in parts if p.strip()]
def bb(d):
    x0,y0,x1,y1=Path(d).bbox(); return x0,y0,x1,y1
FONTS={w:TTFont(os.path.expanduser(f'~/.fonts/Poppins-latin-{w}.ttf')) for w in (500,600,700)}
def ink(text,w):
    f=FONTS[w]; gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm
    x=0; xmin=None; xmax=None; ymin=1e9; ymax=-1e9; advs=[]
    for i,ch in enumerate(text):
        gn=cmap[ord(ch)]; bp=BoundsPen(gs); gs[gn].draw(bp); adv=f['hmtx'][gn][0]
        if bp.bounds:
            a,b,c,d=bp.bounds
            if xmin is None: xmin=x+a; first_i=i
            xmax=x+c; last_i=i; ymin=min(ymin,b); ymax=max(ymax,d)
        advs.append(adv); x+=adv
    return dict(xmin=xmin/upm,xmax=xmax/upm,ymin=ymin/upm,ymax=ymax/upm,n=len(text),last=last_i)
def fit(text,w,box):
    m=ink(text,w); X0,Y0,X1,Y1=box
    s=(Y1-Y0)/(m['ymax']-m['ymin'])
    # width = (xmax-xmin)*s + ls*last
    ls=((X1-X0)-(m['xmax']-m['xmin'])*s)/max(m['last'],1)
    x=X0-m['xmin']*s; base=Y0+m['ymax']*s
    return dict(text=text,w=w,size=round(s,2),ls=round(ls,2),x=round(x,1),y=round(base,1))
items={64:('tneve',600),65:('Descubra o que',700),66:('acontece',700),67:('perto de você.',700),86:('BAIXE O APP',700),89:('baixe o app.',600)}
out=[]
for idx,(t,w) in items.items():
    d=kids[idx].get('d'); out.append(fit(t,w,bb(d))|{'idx':idx,'fill':kids[idx].get('fill')})
# element 88: split lines
sp=[bb(p) for p in subpaths(kids[88].get('d'))]
ys=sorted(set(round((b[1]+b[3])/2/50) for b in sp))
l1=[b for b in sp if (b[1]+b[3])/2<2080]; l2=[b for b in sp if (b[1]+b[3])/2>=2080]
for t,bs in [('Aponte a câmera para o QR',l1),('Code e',l2)]:
    box=(min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs))
    out.append(fit(t,600,box)|{'idx':88,'fill':kids[88].get('fill'),'box':[round(v) for v in box]})
for idx,t in [(181,'tneve.app'),(185,'tneve.app')]:
    out.append(fit(t,600,bb(kids[idx].get('d')))|{'idx':idx,'fill':kids[idx].get('fill')})
for o in out: print(o)
json.dump(out,open('text_fit.json','w'),ensure_ascii=False,indent=1)
