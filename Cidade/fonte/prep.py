"""Camadas raster da versão Cidade: mapa (mar em degradê), mapa da tela, celular em perspectiva, sombras."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from scene import *
from cam import *
OUT = os.path.join(HERE, 'out')
SH_SCALE = 0.5                                     # sombras em meia resolução (são difusas)

# ── geometria do celular ──
def rrect(x0, y0, x1, y1, r, n=28):
    pts = []
    for cx, cy, a0 in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts)
BODY_R = 172
HT, HG = body_h(H_TOP), body_h(0.0)
OUTLINE = rrect(0, 0, BODY_PX[0], BODY_PX[1], BODY_R, 40)
def ui2body(u, v): return (SCREEN_PX[0] + np.asarray(u) * (SCREEN_PX[2] / 739.0), SCREEN_PX[1] + np.asarray(v) * (SCREEN_PX[2] / 739.0))
def ui_canvas(u, v, h=H_TOP):
    bx, by = ui2body(u, v); return proj(*body2enu(bx, by), h)
def card_poly(grow=0.0):
    cx, cy, cw, ch = 30, 100, 679, 1006
    pts = rrect(cx - grow, cy - grow, cx + cw + grow, cy + ch + grow, 30 + grow, 10)
    bx, by = ui2body(pts[:, 0], pts[:, 1]); return apply_h(HT, np.c_[bx, by])
def screen_poly():
    sx, sy, sw, sh = SCREEN_PX; return apply_h(HT, rrect(sx, sy, sx + sw, sy + sh, 118, 16))

# ── mapa base com mar em degradê ──
def prep_map():
    mb = np.asarray(Image.open(os.path.join(HERE, 'map_brand.png')).convert('RGB')).astype(np.float32) / 255
    mk = np.asarray(Image.open(os.path.join(HERE, 'map_mask.png')).convert('L')).astype(np.float32) / 255
    water = mk > 0.5
    land = ~water
    land = ndimage.binary_opening(land, structure=np.ones((7, 7)))   # remove emendas finas entre blocos de água
    lab, nl = ndimage.label(land); sizes = ndimage.sum(land, lab, range(1, nl + 1))
    land = np.isin(lab, 1 + np.where(sizes > 4000)[0])
    dist = ndimage.distance_transform_edt(~land) * 2.0                # px do canvas até a costa
    dist = np.asarray(Image.fromarray(dist.astype(np.float32)).resize((6000, 3000), Image.BILINEAR))
    w = np.asarray(Image.fromarray((mk * 255).astype(np.uint8)).resize((6000, 3000), Image.BICUBIC)).astype(np.float32) / 255
    t = np.clip(dist / 1100, 0, 1); t = t * t * (3 - 2 * t)
    sh = np.array([0xC2, 0xEA, 0xF0]) / 255; dp = np.array([0x7F, 0xCB, 0xDB]) / 255
    sea = sh * (1 - t[..., None]) + dp * t[..., None]
    # faixa de arrebentação muito suave junto à areia
    foam = np.exp(-dist / 26.0)[..., None] * 0.35
    sea = sea * (1 - foam) + foam * np.array([0.93, 0.98, 0.99])
    out = mb * (1 - w[..., None]) + sea * w[..., None]
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'mapa_maceio_hq.jpg'), quality=92, subsampling=0)
    print('mapa ok')

# ── mapa visto pela tela (estilo do app) ──
def prep_window():
    poly = card_poly(3)
    x0, y0 = np.floor(poly.min(0)).astype(int) - 4; x1, y1 = np.ceil(poly.max(0)).astype(int) + 4
    ma = Image.open(os.path.join(HERE, 'map_app.png')).convert('RGB')
    crop = ma.crop((x0 - MX0, y0, x1 - MX0, y1)); crop.save(os.path.join(OUT, 'mapa_tela_app.jpg'), quality=92, subsampling=0)
    json.dump(dict(x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0)), open(os.path.join(OUT, 'mapa_tela_app.json'), 'w'))
    print('janela ok', x0, y0, x1, y1)

# ── celular em perspectiva: lateral metálica + face ──
def prep_phone():
    SS = 2
    T = apply_h(HT, OUTLINE); G = apply_h(HG, OUTLINE)
    allp = np.r_[T, G]; bx0, by0 = np.floor(allp.min(0)).astype(int) - 12; bx1, by1 = np.ceil(allp.max(0)).astype(int) + 12
    Wb, Hb = (bx1 - bx0) * SS, (by1 - by0) * SS
    def tc(p): return [((x - bx0) * SS, (y - by0) * SS) for x, y in p]
    side = Image.new('RGBA', (Wb, Hb), (0, 0, 0, 0)); d = ImageDraw.Draw(side)
    # normais externas (no plano do corpo) → mundo; luz vinda de cima/esquerda da cena
    cam_dir = np.array([math.sin(math.radians(CAM['bearing'] + 180)), math.cos(math.radians(CAM['bearing'] + 180))])
    light = np.array([math.sin(math.radians(CAM['bearing'] - 70)), math.cos(math.radians(CAM['bearing'] - 70))])
    n = len(OUTLINE); quads = []
    c = OUTLINE.mean(0)
    for i in range(n):
        a, b = OUTLINE[i], OUTLINE[(i + 1) % n]
        tx, ty = b - a; nb = np.array([ty, -tx]); nb /= (np.linalg.norm(nb) + 1e-9)
        if np.dot(nb, (a + b) / 2 - c) < 0: nb = -nb
        e0, n0 = body2enu(c[0], c[1]); e1, n1 = body2enu(c[0] + nb[0], c[1] + nb[1]); nw = np.array([e1 - e0, n1 - n0]); nw /= np.linalg.norm(nw)
        face = float(np.dot(nw, cam_dir)); lam = max(0.0, float(np.dot(nw, light)))
        q = [T[i], T[(i + 1) % n], G[(i + 1) % n], G[i]]
        quads.append((np.mean([p[1] for p in q]), q, face, lam))
    for _, q, face, lam in sorted(quads, key=lambda t: t[0]):
        v = 0.11 + 0.20 * lam + 0.06 * max(face, 0)
        col = tuple(int(255 * min(1, v * k)) for k in (1.0, 1.04, 1.10)) + (255,)
        d.polygon(tc(q), fill=col)
    # linhas de contato (base) e brilho do chanfro superior nas arestas voltadas à câmera
    for i in range(n):
        a, b = OUTLINE[i], OUTLINE[(i + 1) % n]
        tx, ty = b - a; nb = np.array([ty, -tx]); nb /= (np.linalg.norm(nb) + 1e-9)
        if np.dot(nb, (a + b) / 2 - c) < 0: nb = -nb
        e0, n0 = body2enu(c[0], c[1]); e1, n1 = body2enu(c[0] + nb[0], c[1] + nb[1]); nw = np.array([e1 - e0, n1 - n0]); nw /= np.linalg.norm(nw)
        if np.dot(nw, cam_dir) > 0.05:
            d.line(tc([G[i], G[(i + 1) % n]]), fill=(8, 10, 12, 255), width=3 * SS)
    # face (imagem plana do celular, 2x) deformada pela homografia
    face = Image.open(os.path.join(OUT, 'phone_front_full.png')).convert('RGBA')
    M = np.diag([2.0, 2.0, 1.0]) @ np.linalg.inv(HT) @ np.array([[1 / SS, 0, bx0], [0, 1 / SS, by0], [0, 0, 1]])
    M = M / M[2, 2]
    warped = face.transform((Wb, Hb), Image.PERSPECTIVE, tuple(M.flatten()[:8]), Image.BICUBIC)
    side.alpha_composite(warped)
    # chanfro: realce fino na borda superior voltada à câmera
    hl = Image.new('RGBA', (Wb, Hb), (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    for i in range(n):
        a, b = OUTLINE[i], OUTLINE[(i + 1) % n]
        tx, ty = b - a; nb = np.array([ty, -tx]); nb /= (np.linalg.norm(nb) + 1e-9)
        if np.dot(nb, (a + b) / 2 - c) < 0: nb = -nb
        e0, n0 = body2enu(c[0], c[1]); e1, n1 = body2enu(c[0] + nb[0], c[1] + nb[1]); nw = np.array([e1 - e0, n1 - n0]); nw /= np.linalg.norm(nw)
        f = float(np.dot(nw, cam_dir)); lam = max(0.0, float(np.dot(nw, light)))
        if f > -0.2:
            al = int(255 * min(1, 0.35 + 0.6 * lam))
            dh.line(tc([T[i], T[(i + 1) % n]]), fill=(214, 210, 204, al), width=int(2.2 * SS))
    side.alpha_composite(hl)
    img = side.resize((Wb // SS, Hb // SS), Image.LANCZOS)
    img.save(os.path.join(OUT, 'smartphone_perspectiva.png'))
    json.dump(dict(x=int(bx0), y=int(by0), w=int(bx1 - bx0), h=int(by1 - by0)), open(os.path.join(OUT, 'smartphone_perspectiva.json'), 'w'))
    print('celular ok', bx0, by0, bx1, by1)

# ── sombras (meia resolução) ──
def prep_shadows(pins):
    W2, H2 = int(6000 * SH_SCALE), int(3000 * SH_SCALE)
    acc = np.zeros((H2, W2), np.float32)
    def layer(poly, sigma, op, dx=0, dy=0):
        im = Image.new('L', (W2, H2), 0)
        ImageDraw.Draw(im).polygon([((x - MX0 + dx) * SH_SCALE, (y + dy) * SH_SCALE) for x, y in poly], fill=255)
        im = im.filter(ImageFilter.GaussianBlur(sigma * SH_SCALE)); return np.asarray(im).astype(np.float32) / 255 * op
    G = apply_h(HG, OUTLINE)
    acc = 1 - (1 - acc) * (1 - layer(G, 70, .42, 70, 55))
    acc = 1 - (1 - acc) * (1 - layer(G, 22, .45, 18, 14))
    acc = 1 - (1 - acc) * (1 - layer(G, 5, .55, 3, 3))
    for (e, n, h, r_m, ph) in pins:
        k = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        poly = projv(e + r_m * np.cos(k) + r_m * 0.35, n + r_m * np.sin(k) * 0.9, np.full(48, h))
        acc = 1 - (1 - acc) * (1 - layer(poly, ph * 0.07, .38))
        poly2 = projv(e + r_m * 0.4 * np.cos(k), n + r_m * 0.4 * np.sin(k), np.full(48, h))
        acc = 1 - (1 - acc) * (1 - layer(poly2, ph * 0.02, .45))
    rgba = np.zeros((H2, W2, 4), np.uint8); rgba[..., 0] = 0x06; rgba[..., 1] = 0x22; rgba[..., 2] = 0x2E
    rgba[..., 3] = (np.clip(acc, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'sombras.png'), optimize=True)
    print('sombras ok')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1:] or ['map', 'window', 'phone']
    if 'map' in what: prep_map()
    if 'window' in what: prep_window()
    if 'phone' in what: prep_phone()
