import re, sys
s=open(sys.argv[1]).read(); i=s.index('<defs>'); body,defs=s[:i],s[i:]
info={}
for m in re.finditer(r'<pattern id="pattern(\d+)_33_5399"[^>]*>\s*<use xlink:href="#(image\d+_33_5399)" transform="([^"]+)"',defs):
    n=m.group(1); img=m.group(2); tr=m.group(3)
    im=re.search(r'<image id="%s" width="([\d.]+)" height="([\d.]+)"'%img,defs)
    a=d=1; e=f=0
    for t in re.finditer(r'(\w+)\(([^)]+)\)',tr):
        v=[float(x) for x in t.group(2).replace(',',' ').split()]
        if t.group(1)=='scale': sx=v[0]; sy=v[1] if len(v)>1 else v[0]; a*=sx; d*=sy
        elif t.group(1)=='translate': e+=v[0]*a if False else v[0]; f+=(v[1] if len(v)>1 else 0)
        elif t.group(1)=='matrix': a,_,_,d,e,f=v
    # translate applied before scale in "translate(t) scale(s)": point -> t + s*p
    info[n]=(img,float(im.group(1)),float(im.group(2)),a,d,e,f)
clips=[]; cnt=0
def rep(m):
    global cnt
    dpath,n=m.group(1),m.group(2)
    if n not in info: return m.group(0)
    img,iw,ih,a,d,e,f=info[n]
    nums=list(map(float,re.findall(r'-?[\d.]+',dpath))); xs,ys=nums[0::2],nums[1::2]
    x0,y0=min(xs),min(ys); w,h=max(xs)-x0,max(ys)-y0
    X=x0+w*e; Y=y0+h*f; sx=w*a; sy=h*d
    cnt+=1; cid=f'pdfclip{cnt}'
    clips.append(f'<clipPath id="{cid}"><path d="{dpath}"/></clipPath>')
    return f'<g clip-path="url(#{cid})"><use xlink:href="#{img}" transform="matrix({sx:.10g} 0 0 {sy:.10g} {X:.6g} {Y:.6g})"/></g>'
body=re.sub(r'<path d="([^"]+)" fill="url\(#pattern(\d+)_33_5399\)"/>',rep,body)
defs=defs.replace('<defs>','<defs>'+''.join(clips),1)
open(sys.argv[2],'w').write(body+defs); print('replaced',cnt)
