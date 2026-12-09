#!/usr/bin/env python3
"""TNEVE — Outdoor 9x3 m — "O app para descobrir a cidade." (versão Cidade).
Conceito interno: a cidade ganha vida através do TNEVE. O celular está deitado sobre o mapa real de Maceió,
na mesma perspectiva; a tela funciona como janela para o mesmo trecho da cidade, e as experiências saem dela."""
import base64, json, math, os, re, sys
import xml.etree.ElementTree as ET
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'build'))
from build import smooth_shadow, text_w, POP
import build_v2 as V2
from build_v2 import calendar_icon, pin_icon
from scene import *
from cam import *
import prep
from build_phone import UI_USER, UI_PIN3D
import pins as PINS

W, H = 9000, 3000
OUT = os.path.join(HERE, 'out')
FIGMA = '/root/.claude/uploads/063e7248-fee8-5fea-aff6-3e3f3f7a4b34/f8055fdb-Frame_6.svg'
SVGNS = 'http://www.w3.org/2000/svg'; XL = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVGNS); ET.register_namespace('xlink', XL)
PETROL = '#1C3E52'; CYAN = '#4EB2C9'; CYAN_V = '#28BCD3'; PINK = '#F45B88'; YELLOW = '#FFC857'; GOLD = '#EAC168'; OFF = '#F9FAFD'
EMBED = True                                        # imagens embutidas (necessário para importar no Figma)

def href(path, mime):
    if not EMBED: return os.path.relpath(path, OUT)
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

# ───────────────────────── Figma: elementos preservados ─────────────────────────
FR = ET.parse(FIGMA).getroot()
FKIDS = list(FR.find(f'{{{SVGNS}}}g'))
FDEFS = {e.get('id'): e for e in FR.find(f'{{{SVGNS}}}defs')}
def ser(e):
    s = ET.tostring(e, encoding='unicode')
    return s.replace(f' xmlns="{SVGNS}"', '').replace(f' xmlns:xlink="{XL}"', '')
def fig(*ranges):
    out = []
    for r in ranges:
        idx = [r] if isinstance(r, int) else list(range(r[0], r[1] + 1))
        out += [ser(FKIDS[i]) for i in idx]
    return '<g fill="none">' + '\n'.join(out) + '</g>'
def defs_closure(body):
    need, seen, out = set(re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', body)), set(), []
    need = {a or b for a, b in need}
    while need:
        i = need.pop()
        if i in seen or i not in FDEFS: continue
        seen.add(i); s = ser(FDEFS[i]); out.append(s)
        for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', s): need.add(a or b)
    return out

def pts_d(pts, close=True):
    d = 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return d + (' Z' if close else '')

# ───────────────────────── Cena: pins, halos, trajetos ─────────────────────────
def ll_enu(ll): return tuple(ll2enu(ll))
PV = ll_enu((-35.70344, -9.66050)); JAT = ll_enu((-35.70607, -9.65031)); CDA = ll_enu((-35.69962, -9.63353))
SCR = body2enu(*prep.ui2body(*UI_PIN3D)); USR = body2enu(*prep.ui2body(*UI_USER))
# (id, cor, altura px, ENU, altura do plano, raios dos halos em m)
SCENE_PINS = [
    ('Pin3D-Ponta-Verde', 'rosa', 600, PV, 0.0, (190, 330)),
    ('Pin3D-Jatiuca', 'amarelo', 440, JAT, 0.0, (140, 245)),
    ('Pin3D-Cruz-das-Almas', 'petroleo', 300, CDA, 0.0, (105, 180)),
    ('Pin3D-saindo-da-tela', 'ciano', 400, SCR, H_TOP, (95, 160)),
]
HALO_COL = {'rosa': PINK, 'amarelo': '#F2B33D', 'petroleo': '#2B5A72', 'ciano': CYAN_V}

def circle_poly(e, n, h, r, k=64):
    a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    return projv(e + r * np.cos(a), n + r * np.sin(a), np.full(k, h))

def halos(pid, col, e, n, h, radii):
    r1, r2 = radii; c = HALO_COL[col]
    o = [f'<g id="{pid}-halo">']
    o.append(f'<path d="{pts_d(circle_poly(e, n, h, r2))}" fill="none" stroke="{c}" stroke-width="7" stroke-opacity=".45"/>')
    o.append(f'<path d="{pts_d(circle_poly(e, n, h, r1))}" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="9" stroke-opacity=".9"/>')
    o.append('</g>')
    return ''.join(o)

def arc(a, b, ha, hb, bump):
    t = np.linspace(0, 1, 90)
    e = a[0] + (b[0] - a[0]) * t; n = a[1] + (b[1] - a[1]) * t
    h = ha * (1 - t) + hb * t + bump * np.sin(math.pi * t)
    return projv(e, n, h)

def ground_text(tid, txt, cx, cy, size, ls, fill, op, weight=600, h=0.0):
    """Texto deitado no plano do mapa (transformação afim local da perspectiva)."""
    e, n = unproj(cx, cy, h)
    br = math.radians(CAM['bearing'] + 90); bt = math.radians(CAM['bearing'] + 180)
    o = proj(e, n, h); r = proj(e + math.sin(br), n + math.cos(br), h) - o; t = proj(e + math.sin(bt), n + math.cos(bt), h) - o
    s = 1.0 / np.linalg.norm(r); a_, b_ = r * s; c_, d_ = t * s
    return (f'<text id="{tid}" transform="matrix({a_:.5f} {b_:.5f} {c_:.5f} {d_:.5f} {o[0]:.1f} {o[1]:.1f})" text-anchor="middle" '
            f'font-family="Poppins" font-weight="{weight}" font-size="{size}" letter-spacing="{ls}" fill="{fill}" fill-opacity="{op}">{txt}</text>')

# ───────────────────────── Cards 3D de experiências ─────────────────────────
CW_, CH_, CR_ = 660, 616, 72
def chip(kind):
    if kind == 'eventos':
        return PINK, '#D93E6E', V2.UI['note'](24, 22, 66, '#FFFFFF')
    if kind == 'gastronomia':
        ic = ('<g fill="none" stroke="#FFFFFF" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">'
              '<path d="M 38,24 V 52 C 38,60 44,64 50,64 C 56,64 62,60 62,52 V 24 M 50,24 V 92"/>'
              '<path d="M 82,92 V 24 C 72,30 68,44 68,56 C 68,62 72,66 82,66"/></g>')
        return YELLOW, '#E6A833', ic
    return CYAN_V, '#1597AD', pin_icon(24, 18, 68, '#FFFFFF', CYAN_V)

def card_w(label): return max(CW_, int(184 + text_w(label, POP(600), 90, -1.5) + 56))
def card3d(cid, img, label, kind, w=None, h=CH_, R=CR_):
    w = w or card_w(label)
    m = 20; ph = 398; pr = R - m
    c1, c2, ic = chip(kind)
    defs = (f'<clipPath id="{cid}-photo-clip"><rect x="{m}" y="{m}" width="{w-2*m}" height="{ph}" rx="{pr}"/></clipPath>'
            f'<linearGradient id="{cid}-face-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{h}">'
            '<stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#F1F5F8"/></linearGradient>'
            f'<linearGradient id="{cid}-side-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">'
            '<stop offset="0" stop-color="#AFC0CB"/><stop offset=".5" stop-color="#C6D3DB"/><stop offset="1" stop-color="#A7B8C4"/></linearGradient>'
            f'<linearGradient id="{cid}-photo-shade" gradientUnits="userSpaceOnUse" x1="0" y1="{m}" x2="0" y2="{m+ph}">'
            '<stop offset="0" stop-color="#FFFFFF" stop-opacity=".10"/><stop offset=".35" stop-color="#FFFFFF" stop-opacity="0"/>'
            '<stop offset=".7" stop-color="#0B3040" stop-opacity="0"/><stop offset="1" stop-color="#0B3040" stop-opacity=".20"/></linearGradient>'
            f'<linearGradient id="{cid}-chip-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="114">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    rect = f'<rect x="0" y="0" width="{w}" height="{h}" rx="{R}"/>'
    b = [f'<g id="{cid}-sombra">' + smooth_shadow(rect, '#06222E', 14, 150, 0, .46, (30, 92), (8, 26)) + '</g>']
    b.append(f'<g id="{cid}-espessura">')
    for k in range(12, 0, -1):
        b.append(f'<rect x="0" y="0" width="{w}" height="{h}" rx="{R}" fill="url(#{cid}-side-grad)" transform="translate({k*0.45:.2f} {k*1.7:.2f})"/>')
    b.append('</g>')
    b.append(f'<rect id="{cid}-face" x="0" y="0" width="{w}" height="{h}" rx="{R}" fill="url(#{cid}-face-grad)"/>')
    b.append(f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="{R-2}" fill="none" stroke="#FFFFFF" stroke-width="4"/>')
    b.append(f'<g id="{cid}-foto" clip-path="url(#{cid}-photo-clip)"><image x="{m}" y="{m}" width="{w-2*m}" height="{ph}" preserveAspectRatio="xMidYMid slice" '
             f'xlink:href="{href(os.path.join(OUT, img), "image/jpeg")}"/><rect x="{m}" y="{m}" width="{w-2*m}" height="{ph}" fill="url(#{cid}-photo-shade)"/></g>')
    b.append(f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{ph}" rx="{pr}" fill="none" stroke="#0B3040" stroke-opacity=".08" stroke-width="3"/>')
    cy = m + ph + (h - m - ph) / 2
    b.append(f'<g id="{cid}-icone" transform="translate(42 {cy-57:.0f})"><rect width="114" height="114" rx="34" fill="url(#{cid}-chip-grad)"/>'
             f'<rect x="6" y="5" width="102" height="44" rx="22" fill="#FFFFFF" fill-opacity=".2"/>{ic}</g>')
    b.append(f'<text id="{cid}-rotulo" x="184" y="{cy+31:.0f}" font-family="Poppins" font-weight="600" font-size="90" letter-spacing="-1.5" fill="{PETROL}">{label}</text>')
    return defs, '\n'.join(b)

# (id, foto, rótulo, tipo, x, y, rotação, pin ao qual se liga)
CARDS = [('Card3D-Lugares', 'card_lugares.jpg', 'Lugares', 'lugares', 4890, 400, -4, 'Pin3D-saindo-da-tela'),
         ('Card3D-Eventos', 'card_eventos.jpg', 'Eventos', 'eventos', 5300, 1840, 3, 'Pin3D-Ponta-Verde'),
         ('Card3D-Gastronomia', 'card_gastronomia.jpg', 'Gastronomia', 'gastronomia', 7330, 1420, 4, 'Pin3D-Jatiuca')]

def prep_photos():
    from PIL import Image
    src_c = os.path.join(os.path.dirname(HERE), 'mapa/figma/image1_47_3945.jpeg')   # show
    src_k = os.path.join(os.path.dirname(HERE), 'mapa/figma/image0_47_3945.jpeg')   # lifestyle (Krea)
    jobs = [(src_c, (1450, 1000, 3250, 2160), 'card_eventos.jpg'),
            (src_k, (690, 862, 1414, 1328), 'card_gastronomia.jpg'),
            (src_k, (1150, 120, 2000, 668), 'card_lugares.jpg')]
    for src, box, name in jobs:
        im = Image.open(src).convert('RGB').crop(box)
        im.thumbnail((1240, 1240), Image.LANCZOS); im.save(os.path.join(OUT, name), quality=90)

# ───────────────────────── Composição ─────────────────────────
MAP_EDGE = 'M 9000,0 L 3620,0 C 3420,420 3330,880 3360,1330 C 3390,1780 3420,2330 3560,3000 L 9000,3000 Z'

def build():
    from PIL import Image
    D = []; Pp = []; a = Pp.append
    D.append('''<radialGradient id="bg-grad" gradientUnits="userSpaceOnUse" cx="1300" cy="700" r="6200">
  <stop offset="0" stop-color="#174556"/><stop offset=".45" stop-color="#0D3344"/><stop offset="1" stop-color="#06202B"/></radialGradient>''')
    a('<g id="01-Fundo">')
    a(f'<rect id="Fundo-petroleo" width="{W}" height="{H}" fill="url(#bg-grad)"/>')
    a('</g>')
    a('<g id="02-Grafismos">' + fig(3, 4) + '</g>')

    # ── 03 Mapa ──
    D.append(f'''<clipPath id="map-clip"><path d="{MAP_EDGE}"/></clipPath>
<linearGradient id="rim-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="3000">
  <stop offset="0" stop-color="#2AB8CF"/><stop offset=".5" stop-color="#1E9DB5"/><stop offset="1" stop-color="#157F95"/></linearGradient>
<linearGradient id="map-haze" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="760">
  <stop offset="0" stop-color="#0B3040" stop-opacity=".42"/><stop offset=".55" stop-color="#0B3040" stop-opacity=".1"/><stop offset="1" stop-color="#0B3040" stop-opacity="0"/></linearGradient>
<linearGradient id="map-edge-shade" gradientUnits="userSpaceOnUse" x1="3300" y1="0" x2="3900" y2="0">
  <stop offset="0" stop-color="#0B3040" stop-opacity=".30"/><stop offset="1" stop-color="#0B3040" stop-opacity="0"/></linearGradient>
<radialGradient id="map-light" gradientUnits="userSpaceOnUse" cx="6300" cy="1500" r="2900">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".16"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>''')
    a('<g id="03-Mapa">')
    a(f'<g id="03a-Sombra-da-superficie" transform="translate(-40 40)">' + smooth_shadow(f'<path d="{MAP_EDGE}"/>', '#03141B', 14, 260, 0, .55, (0, 0), (0, 0)) + '</g>')
    a(f'<path id="03b-Borda-espessura" d="{MAP_EDGE}" transform="translate(-34 26)" fill="url(#rim-grad)"/>')
    a('<g id="03c-Mapa-Maceio-OpenFreeMap" clip-path="url(#map-clip)">')
    a(f'<image id="Mapa-base-raster" x="{MX0}" y="0" width="6000" height="3000" preserveAspectRatio="none" xlink:href="{href(os.path.join(OUT, "mapa_maceio_hq.jpg"), "image/jpeg")}"/>')
    a('<rect id="Luz-central" x="3000" y="0" width="6000" height="3000" fill="url(#map-light)"/>')
    a('<rect id="Atmosfera-distancia" x="3000" y="0" width="6000" height="760" fill="url(#map-haze)"/>')
    a('<rect id="Sombra-borda" x="3300" y="0" width="600" height="3000" fill="url(#map-edge-shade)"/>')
    a('</g>')
    a(f'<path id="03d-Fio-de-luz-da-borda" d="{MAP_EDGE}" fill="none" stroke="#BFF3FA" stroke-opacity=".55" stroke-width="6" clip-path="url(#map-clip)"/>')
    # rótulos dos bairros, deitados no mapa
    a('<g id="03e-Rotulos-bairros">')
    a(ground_text('Rotulo-Pajucara', 'PAJUÇARA', 5600, 1420, 74, 22, PETROL, .55))
    a(ground_text('Rotulo-Ponta-Verde', 'PONTA VERDE', 6470, 2300, 74, 22, PETROL, .55))
    a(ground_text('Rotulo-Jatiuca', 'JATIÚCA', 6960, 1460, 70, 21, PETROL, .55))
    a('</g>')
    a('<text id="03f-Atribuicao-mapa" x="8930" y="2915" text-anchor="end" font-family="Inter" font-weight="500" font-size="30" fill="#0B3040" fill-opacity=".7">© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors</text>')
    a('</g>')

    # ── 04 Sombras (raster suave) ──
    a(f'<image id="04-Sombras-de-contato" x="{MX0}" y="0" width="6000" height="3000" preserveAspectRatio="none" xlink:href="{href(os.path.join(OUT, "sombras.png"), "image/png")}"/>')

    # ── 05 Halos dos pins no mapa ──
    a('<g id="05-Halos-no-mapa">')
    for pid, col, ph, (e, n), hp, radii in SCENE_PINS:
        if hp == 0: a(halos(pid, col, e, n, hp, radii))
    a('</g>')

    # ── 06 Smartphone ──
    win = json.load(open(os.path.join(OUT, 'mapa_tela_app.json')))
    cp = prep.card_poly(2)
    D.append(f'<clipPath id="screen-window-clip"><path d="{pts_d(cp)}"/></clipPath>')
    ph_ = json.load(open(os.path.join(OUT, 'smartphone_perspectiva.json')))
    sp = prep.screen_poly()
    D.append(f'<clipPath id="screen-glass-clip"><path d="{pts_d(sp)}"/></clipPath>')
    # reflexo diagonal no vidro (faixa no plano do aparelho)
    gb = np.array([[-200, 300], [520, -200], [760, -200], [40, 300]], float)
    band = [prep.apply_h(prep.HT, gb * [1, 1] + [0, 0])]
    bx0 = [prep.ui2body(u, v) for u, v in [(-60, 980), (520, -60), (760, -60), (180, 980)]]
    band = apply_h(prep.HT, np.array(bx0))
    gx0, gy0 = band[0]; gx1, gy1 = band[2]
    D.append(f'''<linearGradient id="glass-sheen" gradientUnits="userSpaceOnUse" x1="{gx0:.0f}" y1="{gy0:.0f}" x2="{gx1:.0f}" y2="{gy1:.0f}">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity=".16"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".02"/></linearGradient>''')
    a('<g id="06-Smartphone">')
    a('<g id="06a-Interface-mapa-na-tela" clip-path="url(#screen-window-clip)">'
      f'<image id="Mapa-da-tela-estilo-app" x="{win["x"]}" y="{win["y"]}" width="{win["w"]}" height="{win["h"]}" preserveAspectRatio="none" '
      f'xlink:href="{href(os.path.join(OUT, "mapa_tela_app.jpg"), "image/jpeg")}"/></g>')
    a(f'<image id="06b-Aparelho-e-interface-em-perspectiva" x="{ph_["x"]}" y="{ph_["y"]}" width="{ph_["w"]}" height="{ph_["h"]}" preserveAspectRatio="none" '
      f'xlink:href="{href(os.path.join(OUT, "smartphone_perspectiva.png"), "image/png")}"/>')
    a(f'<path id="06c-Reflexo-do-vidro" d="{pts_d(band)}" fill="url(#glass-sheen)" clip-path="url(#screen-glass-clip)"/>')
    a('</g>')

    # ── 07 Halos na tela + trajetos ──
    a('<g id="07-Localizacao-e-halos-na-tela">')
    a(f'<path d="{pts_d(circle_poly(USR[0], USR[1], H_TOP, 120))}" fill="#2D8CFF" fill-opacity=".10" stroke="#2D8CFF" stroke-width="5" stroke-opacity=".55"/>')
    a(f'<path d="{pts_d(circle_poly(USR[0], USR[1], H_TOP, 210))}" fill="none" stroke="#2D8CFF" stroke-width="4" stroke-opacity=".28"/>')
    for pid, col, ph, (e, n), hp, radii in SCENE_PINS:
        if hp > 0: a(halos(pid, col, e, n, hp, radii))
    a('</g>')
    a('<g id="08-Trajetos" fill="none" stroke-linecap="round">')
    for pid, col, ph, (e, n), hp, radii in SCENE_PINS:
        if hp > 0 or 'Cruz' in pid: continue
        d = math.hypot(e - USR[0], n - USR[1])
        pts = arc(USR, (e, n), H_TOP, 0, 0.17 * d)
        a(f'<g id="Trajeto-{pid}"><path d="{pts_d(pts, False)}" stroke="#FFFFFF" stroke-opacity=".8" stroke-width="19" stroke-dasharray="0.1 32"/>'
          f'<path d="{pts_d(pts, False)}" stroke="{PETROL}" stroke-opacity=".8" stroke-width="10" stroke-dasharray="0.1 32"/></g>')
    a('</g>')

    # ── 09 Pins 3D (raster renderizado) ──
    heads = {}
    a('<g id="09-Pins-3D">')
    order = sorted(SCENE_PINS, key=lambda t: proj(t[3][0], t[3][1], t[4])[1])
    for pid, col, ph, (e, n), hp, radii in order:
        img, (tx, ty) = PINS.pin(col, ph)
        bx, by = proj(e, n, hp); x, y = bx - tx, by - ty
        heads[pid] = (x + img.width * 0.5, y + img.height * 0.34, img.width)
        a(f'<image id="{pid}" x="{x:.1f}" y="{y:.1f}" width="{img.width}" height="{img.height}" preserveAspectRatio="none" '
          f'xlink:href="{href(os.path.join(OUT, f"pins/Pin3D-{col}-{ph}.png"), "image/png")}"/>')
    a('</g>')

    # ── 10 Cards de experiências ──
    a('<g id="10-Cards-de-experiencias">')
    for cid, img, label, kind, x, y, rot, pin_id in CARDS:
        cw = card_w(label)
        cd, cb = card3d(cid, img, label, kind)
        D.append(cd); a(f'<g id="{cid}" transform="translate({x} {y}) rotate({rot} {cw/2:.0f} {CH_/2})">{cb}</g>')
    a('</g>')

    a('<g id="11-Nota-interface"><text x="5200" y="2915" font-family="Inter" font-weight="500" font-size="30" fill="#0B3040" fill-opacity=".7">Interface ilustrativa.</text></g>')

    # ── Lado esquerdo ──
    a('<g id="12-Logo-oficial">' + fig((51, 60), 61, 62, 63) +
      '<text id="Wordmark-tneve" x="752.3" y="418" font-family="Poppins" font-weight="700" font-size="215.3" fill="#FFFFFF">tneve</text></g>')
    pill = ser(FKIDS[180]).replace('width="1628"', 'width="1690"')
    a('<g id="13-Site-e-Instagram"><g fill="none">' + pill + '</g>' + fig((182, 184)) + '<g transform="translate(-36 0)">' + fig((186, 188)) + '</g>'
      '<text id="Site-tneve-app" x="1810" y="383" font-family="Poppins" font-weight="700" font-size="100" fill="#F6F7FB">tneve.app</text>'
      '<text id="Instagram-tneve-app" x="2553" y="383" font-family="Poppins" font-weight="700" font-size="100" fill="#F6F7FB">@tneve.app</text></g>')
    HS, HL, HX = 276, 296, 420
    b1 = 860
    a('<g id="14-Headline">'
      f'<text id="Headline-1" x="{HX}" y="{b1}" font-family="Poppins" font-weight="600" font-size="{HS}" letter-spacing="-6" fill="#FFFFFF">O app para</text>'
      f'<text id="Headline-2" x="{HX}" y="{b1+HL}" font-family="Poppins" font-weight="600" font-size="{HS}" letter-spacing="-6" fill="#FFFFFF">descobrir a cidade.</text>'
      f'<text id="Headline-3-Baixe-o-TNEVE" x="{HX}" y="{b1+2*HL}" font-family="Poppins" font-weight="600" font-size="{HS}" letter-spacing="-6" fill="{PINK}">Baixe o TNEVE</text></g>')
    # QR code: azulejo branco + imagem original do QR (sem distorção)
    QX, QY, QS = 420, 1830, 880
    qimg = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(os.path.dirname(HERE), 'mapa/figma/image3_47_3945.png'), 'rb').read()).decode()
    a('<g id="15-QR-code">')
    a(smooth_shadow(f'<rect x="{QX}" y="{QY}" width="{QS}" height="{QS}" rx="84"/>', '#020E14', 12, 120, 0, .5, (0, 40), (0, 12)))
    a(f'<rect id="QR-fundo" x="{QX}" y="{QY}" width="{QS}" height="{QS}" rx="84" fill="#FFFFFF"/>')
    D.append(f'<clipPath id="qr-tile-clip"><rect x="{QX}" y="{QY}" width="{QS}" height="{QS}" rx="84"/></clipPath>')
    a(f'<image id="QR-code-oficial" x="{QX+36}" y="{QY+36}" width="{QS-72}" height="{QS-72}" preserveAspectRatio="xMidYMid meet" clip-path="url(#qr-tile-clip)" xlink:href="{qimg}"/>')
    a('</g>')
    TX = QX + QS + 110
    a('<g id="16-Instrucao-QR">'
      f'<text id="Instrucao-linha-1" x="{TX}" y="{QY+150}" font-family="Poppins" font-weight="600" font-size="112" letter-spacing="-2" fill="#FFFFFF">Aponte a câmera</text>'
      f'<text id="Instrucao-linha-2" x="{TX}" y="{QY+290}" font-family="Poppins" font-weight="500" font-size="112" letter-spacing="-2" fill="#8ED8E8">para o QR code</text></g>')
    # badges oficiais (Figma), reposicionados
    s = 0.95; BY = QY + QS - 261.75 * s
    a('<g id="17-Badges-oficiais">'
      f'<g id="Badge-App-Store" transform="translate({TX} {BY:.1f}) scale({s}) translate(-1809 -2349)">' + fig((91, 97)) + '</g>'
      f'<g id="Badge-Google-Play" transform="translate({TX + 880*s + 46:.1f} {BY:.1f}) scale({s}) translate(-2788.84 -2343.89)">' + fig(90) + '</g></g>')
    a('<g id="18-Acento-amarelo">' + fig(8) + '</g>')

    body = '\n'.join(Pp)
    D += defs_closure(body)
    head = (f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            '<title>TNEVE — Outdoor 9x3 m — O app para descobrir a cidade</title>\n'
            '<desc>Prancheta 9000x3000 un. (1 un. = 1 mm). Mapa © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors.</desc>\n')
    return head + '<defs>\n' + '\n'.join(D) + '\n</defs>\n' + body + '\n</svg>'

if __name__ == '__main__':
    prep_photos()
    pins_sh = []
    for pid, col, ph, (e, n), hp, radii in SCENE_PINS:
        pins_sh.append((e, n, hp, radii[0] * 0.55, ph))
    if '--shadows' in sys.argv or not os.path.exists(os.path.join(OUT, 'sombras.png')): prep.prep_shadows(pins_sh)
    svg = build()
    out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(OUT, 'cidade.svg')
    open(out, 'w', encoding='utf-8').write(svg)
    print('ok', out, os.path.getsize(out))
