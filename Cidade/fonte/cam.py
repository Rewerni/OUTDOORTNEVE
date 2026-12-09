"""Calibração da câmera do mapa: matriz de projeção 3x4 (DLT) a partir de pontos projetados pelo MapLibre.
Mundo: metros ENU (leste, norte, altura) com origem no centro do celular. Imagem: unidades do canvas (9000x3000)."""
import json, math, os
import numpy as np
from scene import *
LON0, LAT0 = PHONE['lon'], PHONE['lat']
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def ll2enu(ll): return np.array([(ll[0] - LON0) * KX, (ll[1] - LAT0) * KY])
def enu2ll(e, n): return [LON0 + e / KX, LAT0 + n / KY]

def calibrate():
    pts = {}
    i = 0
    for e in np.linspace(-6000, 9000, 6):
        for n in np.linspace(-5000, 9000, 6):
            for h in (0, H_TOP, 900):
                pts[f'p{i}'] = [enu2ll(e, n), h]; i += 1
    cfg = base_cfg(pr=1, noimg=True); cfg['epoints'] = pts
    d = run_map(cfg, 'calib')
    A = []; X = []; Y = []
    for k, (ll, h) in pts.items():
        e, n = ll2enu(ll); x, y = to_canvas(d['epts'][k]); X.append((e, n, h)); Y.append((x, y))
    for (e, n, h), (x, y) in zip(X, Y):
        w = [e, n, h, 1]
        A.append(w + [0, 0, 0, 0] + [-x * v for v in w]); A.append([0, 0, 0, 0] + w + [-y * v for v in w])
    A = np.array(A); _, _, vt = np.linalg.svd(A); Pm = vt[-1].reshape(3, 4)
    err = []
    for (e, n, h), (x, y) in zip(X, Y):
        p = Pm @ [e, n, h, 1]; err.append(math.hypot(p[0] / p[2] - x, p[1] / p[2] - y))
    json.dump(dict(P=Pm.tolist(), err=max(err)), open(os.path.join(HERE, 'cam.json'), 'w'))
    print('calib max err (canvas px):', round(max(err), 3), 'mean', round(float(np.mean(err)), 3))

_C = None
def P3():
    global _C
    if _C is None: _C = np.array(json.load(open(os.path.join(HERE, 'cam.json')))['P'])
    return _C
def proj(e, n, h=0.0):
    p = P3() @ np.array([e, n, h, 1.0]); return np.array([p[0] / p[2], p[1] / p[2]])
def projv(E, N, Hh):
    E, N, Hh = np.broadcast_arrays(np.asarray(E, float), np.asarray(N, float), np.asarray(Hh, float))
    p = np.tensordot(P3(), np.stack([E, N, Hh, np.ones_like(E)]), 1); return np.stack([p[0] / p[2], p[1] / p[2]], -1)
def unproj(x, y, h=0.0):
    """canvas → ENU no plano de altura h"""
    Pm = P3(); G = np.stack([Pm[:, 0], Pm[:, 1], Pm[:, 2] * h + Pm[:, 3]], 1)
    v = np.linalg.solve(G, [x, y, 1.0]); return v[0] / v[2], v[1] / v[2]
def ppm(e, n, h=0.0):
    """px do canvas por metro na vertical, no ponto"""
    return float(np.linalg.norm(proj(e, n, h + 50) - proj(e, n, h)) / 50)

# celular: px do corpo (mockup nativo 1056x2189) → ENU
def body2enu(px, py):
    beta = math.radians(CAM['bearing'] + PHONE['delta']); k = PHONE['width_m'] / BODY_PX[0]
    ux, uy = math.sin(beta), math.cos(beta); rx, ry = math.cos(beta), -math.sin(beta)
    x = (np.asarray(px, float) - BODY_PX[0] / 2) * k; y = (BODY_PX[1] / 2 - np.asarray(py, float)) * k
    return x * rx + y * ux, x * ry + y * uy
def body_h(h):
    """homografia px do corpo → canvas no plano de altura h"""
    src = np.array([[0, 0], [BODY_PX[0], 0], [BODY_PX[0], BODY_PX[1]], [0, BODY_PX[1]]], float)
    dst = np.array([proj(*body2enu(x, y), h) for x, y in src])
    return homography(src, dst)
def homography(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, vt = np.linalg.svd(np.array(A)); Hm = vt[-1].reshape(3, 3); return Hm / Hm[2, 2]
def apply_h(Hm, pts):
    pts = np.asarray(pts, float); q = np.c_[pts, np.ones(len(pts))] @ Hm.T; return q[:, :2] / q[:, 2:3]

if __name__ == '__main__':
    calibrate()
    print(proj(0, 0, H_TOP), 'esperado ~', PHONE_ANCHOR)
