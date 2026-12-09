import sys, math, json
sys.path.insert(0,'/tmp/claude-0/s/224507875595/scratchpad/cidade')
from scene import run_map
TIP=(-35.6952,-9.6644)
LAT0=-9.66
def mperdeg(): return 111320*math.cos(math.radians(LAT0)), 110540
def geo_from_bill(xy, b, s, tipxy):
    # billboard units -> lon/lat, given bearing b (deg), scale s m/unit, tip located at tipxy
    dx=(xy[0]-tipxy[0])*s; dy=(xy[1]-tipxy[1])*s   # screen right/down in meters
    t=math.radians(b)  # bearing: up = direction b; content rotated by -b
    # screen vector -> east/north: rotate by b
    e= dx*math.cos(t) - dy*math.sin(t)
    n= -dx*math.sin(t) - dy*math.cos(t)
    # check: b=0 -> e=dx, n=-dy
    kx,ky=mperdeg(); return [TIP[0]+e/kx, TIP[1]+n/ky]
def render(name,b,s,tipxy,style='app_style.json',x0=3600,w=5400,h=3000,pr=4,extra=None):
    cxy=(x0+w/2,h/2); c=geo_from_bill(cxy,b,s,tipxy)
    z=math.log2(77158/(pr*s))
    cfg=dict(w=int(w/pr),h=int(h/pr),pr=pr,styleFile=style,center=c,zoom=z,pitch=0,bearing=b)
    if extra: cfg.update(extra)
    return run_map(cfg,name), cfg
