"""Cena da versão Cidade: câmera do mapa, celular deitado sobre o mapa (georreferenciado), pins, cards e trajetos."""
import json, math, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
MX0, MSC = 3000, 4.0            # viewport do mapa: css 1500x750 → canvas x 3000..9000
CAM = dict(w=1500, h=750, zoom=14.1, pitch=40, bearing=-52, fov=20)
PHONE = dict(lon=-35.715127662987484, lat=-9.673427832369553, width_m=1260.0, delta=-8.0)  # delta: rotação no plano relativa à câmera
PHONE_ANCHOR = (4450, 1760)
H_TOP = 0.105 * 1260.0      # espessura do aparelho (m, escala do mapa)     # canvas onde fica o centro do celular
BODY_PX = (1056, 2189)          # corpo do mockup (px)
SCREEN_PX = (41, 33, 975, 2124) # tela dentro do corpo (x, y, w, h)
CARD_V = (30, 100, 679, 1006)   # cartão do mapa na tela virtual 739x1600

def off(lon, lat, e, n):
    return [lon + e / (111320 * math.cos(math.radians(lat))), lat + n / 110540]

def phone_frame():
    beta = math.radians(CAM['bearing'] + PHONE['delta'])
    k = PHONE['width_m'] / BODY_PX[0]           # metros por px do mockup
    ux, uy = math.sin(beta), math.cos(beta)     # "cima" do celular (leste, norte)
    rx, ry = math.cos(beta), -math.sin(beta)    # "direita"
    def P(px, py):  # px,py no corpo (origem canto sup. esq.)
        x = (px - BODY_PX[0] / 2) * k; y = (BODY_PX[1] / 2 - py) * k
        return off(PHONE['lon'], PHONE['lat'], x * rx + y * ux, x * ry + y * uy)
    return P, k

def card_geo():
    P, k = phone_frame()
    sx, sy, sw, sh = SCREEN_PX; f = sw / 739.0
    cx, cy, cw, ch = CARD_V
    x0, y0 = sx + cx * f, sy + cy * f; x1, y1 = x0 + cw * f, y0 + ch * f
    return P, k, (x0, y0, x1, y1), f

def circle(lon, lat, R, n=48):
    return [off(lon, lat, R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)) for i in range(n)]

def base_cfg(pr=1, style='cidade_style.json', noimg=False):
    return dict(w=CAM['w'], h=CAM['h'], pr=pr, styleFile=style, noimg=noimg, center=[PHONE['lon'], PHONE['lat']], zoom=CAM['zoom'],
                pitch=CAM['pitch'], bearing=CAM['bearing'], fov=CAM['fov'],
                anchor=dict(ll=[PHONE['lon'], PHONE['lat']], at=[(PHONE_ANCHOR[0]-MX0)/MSC, PHONE_ANCHOR[1]/MSC]))
def run_map(cfg, name):
    json.dump(cfg, open(os.path.join(HERE, name + '.json'), 'w'))
    r = subprocess.run(['node', os.path.join(HERE, 'map.js'), os.path.join(HERE, name + '.json'), os.path.join(HERE, name + '.png')], capture_output=True, text=True, timeout=900)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
    return json.load(open(os.path.join(HERE, name + '.pts.json')))
def to_canvas(p):
    return (MX0 + p[0] * MSC, p[1] * MSC)
