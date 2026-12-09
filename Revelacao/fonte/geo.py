import math, numpy as np
P0=np.array([5176.96,116.707]); P1=np.array([1390.76,996.855]); P2=np.array([2255.19,4715.44])
W=np.linalg.norm(P0-P1); H=np.linalg.norm(P2-P1)
ex=(P0-P1)/W; ey=(P2-P1)/H
A,BX,D,BY=0.000343407,0.0801427,0.00034965,-0.152393
ANG=math.degrees(math.atan2(ex[1],ex[0]))
def T(u,v):
    lx=W*(A*u+BX); ly=H*(D*v+BY)
    return P1+lx*ex+ly*ey
# svg matrix mapping image px -> billboard
sx=W*A; sy=H*D
M=(ex[0]*sx, ex[1]*sx, ey[0]*sy, ey[1]*sy, *(P1+W*BX*ex+H*BY*ey))
