#!/usr/bin/env python3
"""TNEVE — Outdoor 9x3 m — "O mapa ganha vida" (versão Mapa).
Lado esquerdo: elementos do arquivo ajustado no Figma (Frame 6), preservados; textos reconstruídos como texto editável.
Centro/direita: mapa real de Maceió (OpenFreeMap) em perspectiva, celular do Figma, pins/cápsulas 3D em SVG."""
import base64, json, math, os, re, sys
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'build'))
from build import smooth_shadow, text_w, POP
import build_v2 as V2
from build_v2 import pin_d, pin3d, capsule3d, calendar_icon, pin_icon, PIN_PALETTES, CAP_PALETTES

W, H = 9000, 3000
FIGMA = '/root/.claude/uploads/063e7248-fee8-5fea-aff6-3e3f3f7a4b34/f8055fdb-Frame_6.svg'
SVGNS = 'http://www.w3.org/2000/svg'; XL = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVGNS); ET.register_namespace('xlink', XL)
PETROL = '#1C3E52'; CYAN = '#4EB2C9'; CYAN_V = '#28BCD3'; PINK = '#F45B88'; YELLOW = '#FFC857'; GOLD = '#EAC168'; OFF = '#F9FAFD'

def b64(path, mime):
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
    return '<g fill="none">' + '\n'.join(out) + '</g>'   # o SVG do Figma define fill="none" na raiz

def defs_closure(body):
    need, seen, out = set(re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', body)), set(), []
    need = {a or b for a, b in need}
    while need:
        i = need.pop()
        if i in seen or i not in FDEFS: continue
        seen.add(i); s = ser(FDEFS[i]); out.append(s)
        for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', s): need.add(a or b)
    return out

# ───────────────────────── Mapa (render MapLibre) ─────────────────────────
MAPD = json.load(open(os.path.join(HERE, 'm1.pts.json')))
MX, MS = 3600, 4.0                      # mapa 1350x750 css → x 3600..9000 no canvas, 4 un/px
def mp(p): return (MX + p[0] * MS, p[1] * MS)
PTS = {k: mp(v) for k, v in MAPD['pts'].items()}
POLY = {k: [mp(p) for p in v] for k, v in MAPD['polys'].items()}

# Celular do Figma (imagem 4000x3000, transformação exportada pelo Figma)
def img2canvas(px, py):
    u = 0.000343407 * px + 0.0801427; v = 0.00034965 * py - 0.152393
    dx, dy = u * 3887.15, v * 3817.74; t = math.radians(-13.0867)
    return (1390.76 + dx * math.cos(t) - dy * math.sin(t), 996.854 + dx * math.sin(t) + dy * math.cos(t))
PHONE_ROT = -13.0867

# Superfície cartográfica (face superior), coordenadas do canvas
SLAB = ('M 4300,520 C 4650,265 5300,175 6150,150 C 7150,124 8150,104 9120,92 L 9120,2600 '
        'C 8720,2705 8180,2775 7560,2790 C 6880,2806 6260,2830 5760,2985 L 5560,3120 L 4200,3120 Z')
RIM = 64

def ring_path(poly, cx, cy, k):
    pts = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in poly]
    return 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z'

def ellipse_fit(poly):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    return (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2

# paletas extras (pins/cápsulas)
PIN_PALETTES['yellow'] = dict(face=['#FFE7A6', '#FFD36E', '#FFC857', '#E9A92F'], side=['#8A5A08', '#B9821A', '#DDA43A'],
                              rim='#FFF6D8', glow=YELLOW, shadow='#3A2A06')
PIN_PALETTES['cyan'] = dict(face=['#A6EEF8', '#55D0E3', '#28BCD3', '#1A93A8'], side=['#0B4E5C', '#137487', '#1E9AAE'],
                            rim='#E2FAFF', glow=CYAN_V, shadow='#062A33')
PIN_PALETTES['pink']['shadow'] = '#3A0A20'
PIN_PALETTES['petrol']['glow'] = CYAN_V
CAP_PALETTES['pink']['shadow'] = '#061A24'; CAP_PALETTES['yellow']['shadow'] = '#061A24'
CAP_PALETTES['cyan'] = dict(face=['#9CEAF5', '#4FD2E6', '#28BCD3'], side=['#178CA0', '#0F6F80', '#1590A5'], gloss=.55,
                            rim='#E6FBFF', text=PETROL, shadow='#061A24')

def map_ground(pid, key, r, pal):
    """Sombra de contato e anéis no plano do mapa (elipses projetadas a partir de círculos reais)."""
    poly = POLY['circ_' + key]; cx, cy = PTS['pin_' + key]
    rx, ry = ellipse_fit(poly); k = 1.0 / rx
    c = PIN_PALETTES[pal]; o = [f'<g id="{pid}-ground">']
    o.append(f'<path d="{ring_path(poly, cx, cy, k*1.95*r)}" fill="none" stroke="{c["glow"]}" stroke-width="{0.03*r:.1f}" stroke-opacity=".4"/>')
    o.append(f'<path d="{ring_path(poly, cx, cy, k*1.2*r)}" fill="{c["glow"]}" fill-opacity=".10" stroke="{c["glow"]}" stroke-width="{0.05*r:.1f}" stroke-opacity=".85"/>')
    # sombra projetada suave (luz alta à esquerda → sombra para a direita/baixo no plano)
    sh = f'<path d="{ring_path(poly, cx + 0.32*r, cy + 0.05*r, k*0.62*r)}"/>'
    o.append(smooth_shadow(sh, c['shadow'], 10, 0.55 * r, 0, .34, (0, 0), (0, 0)))
    o.append(f'<path d="{ring_path(poly, cx + 0.04*r, cy, k*0.3*r)}" fill="{c["shadow"]}" opacity=".45"/>')
    o.append('</g>')
    return '\n'.join(o)

# ───────────────────────── Card 3D de experiência (foto + ícone + rótulo) ─────────────────────────
CW_, CH_, CR_ = 740, 700, 78
def chip_icon(kind):
    if kind == 'eventos':
        return '#F45B88', '#D93E6E', calendar_icon(28, 26, 68, '#FFFFFF')
    return '#FFC857', '#E6A833', pin_icon(26, 22, 72, PETROL, '#FFC857')
def card3d(cid, img, label, chip, w=CW_, h=CH_, R=CR_):
    m = 24; ph = 446; pr = R - m
    c1, c2, ic = chip_icon(chip)
    defs = (f'<clipPath id="{cid}-photo-clip"><rect x="{m}" y="{m}" width="{w-2*m}" height="{ph}" rx="{pr}"/></clipPath>'
            f'<linearGradient id="{cid}-face-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{h}">'
            '<stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#F2F6F8"/></linearGradient>'
            f'<linearGradient id="{cid}-side-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">'
            '<stop offset="0" stop-color="#B7C5CF"/><stop offset=".5" stop-color="#C9D5DD"/><stop offset="1" stop-color="#AFBEC9"/></linearGradient>'
            f'<linearGradient id="{cid}-photo-shade" gradientUnits="userSpaceOnUse" x1="0" y1="{m+ph*0.55:.0f}" x2="0" y2="{m+ph}">'
            '<stop offset="0" stop-color="#0B3040" stop-opacity="0"/><stop offset="1" stop-color="#0B3040" stop-opacity=".22"/></linearGradient>'
            f'<linearGradient id="{cid}-chip-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="124">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    rect = f'<rect x="0" y="0" width="{w}" height="{h}" rx="{R}"/>'
    b = [f'<g id="{cid}-shadow">' + smooth_shadow(rect, '#03141B', 14, 170, 0, .5, (26, 96), (8, 30)) + '</g>']
    b.append(f'<g id="{cid}-thickness">')
    for k in range(14, 0, -1):
        b.append(f'<rect x="0" y="0" width="{w}" height="{h}" rx="{R}" fill="url(#{cid}-side-grad)" transform="translate({k*0.4:.1f} {k*1.8:.1f})"/>')
    b.append('</g>')
    b.append(f'<rect id="{cid}-face" x="0" y="0" width="{w}" height="{h}" rx="{R}" fill="url(#{cid}-face-grad)"/>')
    b.append(f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="{R-2}" fill="none" stroke="#FFFFFF" stroke-width="4"/>')
    b.append(f'<g id="{cid}-photo" clip-path="url(#{cid}-photo-clip)"><image x="{m}" y="{m}" width="{w-2*m}" height="{ph}" preserveAspectRatio="xMidYMid slice" '
             f'xlink:href="{b64(os.path.join(HERE, img), "image/jpeg")}"/><rect x="{m}" y="{m}" width="{w-2*m}" height="{ph}" fill="url(#{cid}-photo-shade)"/></g>')
    b.append(f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{ph}" rx="{pr}" fill="none" stroke="#0B3040" stroke-opacity=".08" stroke-width="3"/>')
    cy = m + ph + (h - m - ph) / 2
    b.append(f'<g id="{cid}-icon" transform="translate(46 {cy-62:.0f})"><rect width="124" height="124" rx="38" fill="url(#{cid}-chip-grad)"/>'
             f'<rect x="6" y="5" width="112" height="50" rx="25" fill="#FFFFFF" fill-opacity=".22"/>{ic}</g>')
    b.append(f'<text id="{cid}-label" x="204" y="{cy+36:.0f}" font-family="Poppins" font-weight="600" font-size="104" letter-spacing="-2" fill="{PETROL}">{label}</text>')
    return defs, '\n'.join(b)
CARDS = [('Card3D-Eventos', 'card_musica.jpg', 'Eventos', 'eventos', 5960, 330, -5),
         ('Card3D-Lugares', 'card_gastro.jpg', 'Lugares', 'lugares', 7860, 760, 4)]
def standalone_card(cid, img, label, chip):
    d, b = card3d(cid, img, label, chip)
    return (f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" width="1100" height="1100" viewBox="0 0 1100 1100"><title>TNEVE — Card 3D "{label}"</title>'
            f'<defs>{d}</defs><g transform="translate(170 150) rotate(-4)">{b}</g></svg>')

def build():
    D = []; P = []; a = P.append
    # Fundo (cores do Figma)
    D.append('''<radialGradient id="bg-grad" gradientUnits="userSpaceOnUse" cx="1300" cy="700" r="6200">
  <stop offset="0" stop-color="#164253"/><stop offset=".45" stop-color="#0B3040"/><stop offset="1" stop-color="#06202B"/></radialGradient>
<radialGradient id="phone-halo-grad" gradientUnits="userSpaceOnUse" cx="4700" cy="1500" r="1700">
  <stop offset="0" stop-color="#2E7790" stop-opacity=".55"/><stop offset=".6" stop-color="#2E7790" stop-opacity=".15"/><stop offset="1" stop-color="#2E7790" stop-opacity="0"/></radialGradient>''')
    a('<g id="01-Fundo">')
    a(f'<rect id="Fundo-petroleo" width="{W}" height="{H}" fill="url(#bg-grad)"/>')
    a('<circle id="Halo-celular" cx="4700" cy="1500" r="1700" fill="url(#phone-halo-grad)" opacity=".62"/>')
    a('</g>')
    a('<g id="02-Grafismos-organicos">' + fig(3, 4) + '</g>')

    # ── 03 Mapa expandido ──
    D.append(f'''<clipPath id="slab-clip"><path d="{SLAB}"/></clipPath>
<linearGradient id="rim-grad" gradientUnits="userSpaceOnUse" x1="5600" y1="0" x2="9000" y2="0">
  <stop offset="0" stop-color="#1A8FA6"/><stop offset=".5" stop-color="#23A9C0"/><stop offset="1" stop-color="#1B8EA4"/></linearGradient>
<linearGradient id="rim-shade-grad" gradientUnits="userSpaceOnUse" x1="0" y1="2600" x2="0" y2="3060">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".0"/><stop offset="1" stop-color="#06202B" stop-opacity=".35"/></linearGradient>
<linearGradient id="map-far-grad" gradientUnits="userSpaceOnUse" x1="0" y1="90" x2="0" y2="1150">
  <stop offset="0" stop-color="#0E3A4C" stop-opacity=".5"/><stop offset=".45" stop-color="#2A6F86" stop-opacity=".16"/><stop offset="1" stop-color="#2A6F86" stop-opacity="0"/></linearGradient>
<radialGradient id="map-light-grad" gradientUnits="userSpaceOnUse" cx="7300" cy="1900" r="2600">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".22"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<linearGradient id="map-sea-grad" gradientUnits="userSpaceOnUse" x1="7000" y1="1200" x2="9000" y2="2700">
  <stop offset="0" stop-color="{CYAN_V}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN_V}" stop-opacity=".22"/></linearGradient>
<linearGradient id="map-left-grad" gradientUnits="userSpaceOnUse" x1="4300" y1="0" x2="5900" y2="0">
  <stop offset="0" stop-color="#0B3040" stop-opacity=".5"/><stop offset="1" stop-color="#0B3040" stop-opacity="0"/></linearGradient>''')
    a('<g id="03-Mapa-expandido">')
    a(f'<g id="03a-Sombra-da-superficie" transform="translate(-40 {RIM+40})">' + smooth_shadow(f'<path d="{SLAB}"/>', '#020C11', 16, 260, 0, .55, (0, 40), (0, 10)) + '</g>')
    a(f'<g id="03b-Espessura-da-superficie"><path d="{SLAB}" transform="translate(0 {RIM})" fill="url(#rim-grad)"/>'
      f'<path d="{SLAB}" transform="translate(0 {RIM})" fill="url(#rim-shade-grad)"/>'
      f'<path d="{SLAB}" transform="translate(0 {RIM*0.5:.0f})" fill="none" stroke="#7FE3F2" stroke-opacity=".35" stroke-width="4"/></g>')
    a('<g id="03c-Mapa-Maceio-OpenFreeMap" clip-path="url(#slab-clip)">')
    a(f'<image id="Mapa-real-Maceio-Ponta-Verde-Pajucara-Jatiuca" x="{MX}" y="0" width="5400" height="3000" preserveAspectRatio="none" xlink:href="{b64(os.path.join(HERE, "map_hq.jpg"), "image/jpeg")}"/>')
    a('<g id="Tratamento-de-cor-do-mapa">'
      '<rect x="3600" y="0" width="5600" height="3100" fill="url(#map-sea-grad)"/>'
      '<rect x="3600" y="0" width="5600" height="3100" fill="url(#map-light-grad)"/>'
      '<rect x="3600" y="0" width="5600" height="3100" fill="url(#map-far-grad)"/>'
      '<rect x="3600" y="0" width="5600" height="3100" fill="url(#map-left-grad)"/></g>')
    a('</g>')
    a(f'<path id="03d-Borda-luz" d="{SLAB}" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="5"/>')
    # rótulos (poucos, editáveis)
    a('<g id="03e-Rotulos-bairros" font-family="Inter" font-weight="700" fill="#1C3E52" fill-opacity=".7">')
    for key, txt, fs, dx, dy in [('lab_paj', 'PAJUÇARA', 64, 470, 420), ('lab_pv', 'PONTA VERDE', 68, -420, 210), ('lab_jat', 'JATIÚCA', 54, -620, 150)]:
        x, y = PTS[key]
        a(f'<text x="{x+dx:.0f}" y="{y+dy:.0f}" font-size="{fs}" letter-spacing="{fs*0.22:.1f}">{txt}</text>')
    a('</g>')
    a('<text id="03f-Atribuicao-mapa" x="8930" y="2560" text-anchor="end" font-family="Inter" font-weight="500" font-size="30" fill="#1C3E52" fill-opacity=".7">© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors</text>')
    a('</g>')

    # pins no mapa: sombras/anéis primeiro
    MAP_PINS = [('Pin3D-Pajucara', 'paj', 150, 'petrol'), ('Pin3D-Ponta-Verde', 'pv', 215, 'pink'),
                ('Pin3D-Jatiuca', 'jat', 128, 'yellow'), ('Pin3D-Cruz-das-Almas', 'cruz', 86, 'cyan')]
    a('<g id="04-Sombras-de-contato-dos-pins" clip-path="url(#slab-clip)">')
    for pid, key, r, pal in MAP_PINS:
        a(map_ground(pid, key, r, pal))
    a('</g>')

    # ── Lado esquerdo do Figma (preservado) ──
    a('<g id="05-Logo-oficial">' + fig((51, 60), 61, 62, 63) +
      '<text id="Wordmark-tneve" x="752.3" y="418" font-family="Poppins" font-weight="700" font-size="215.3" fill="#FFFFFF">tneve</text></g>')
    a('<g id="06-Site-e-Instagram">' + fig(180, (182, 184), (186, 188)) +
      '<text id="Site-tneve-app" x="1810" y="384.9" font-family="Poppins" font-weight="700" font-size="104.6" fill="#F6F7FB">tneve.app</text>'
      '<text id="Instagram-tneve-app" x="2589.4" y="384.9" font-family="Poppins" font-weight="700" font-size="104.6" fill="#F6F7FB">tneve.app</text></g>')
    a('<g id="07-Headline">'
      '<text id="Headline-1" x="420" y="947" font-family="Poppins" font-weight="700" font-size="405" letter-spacing="-8.1" fill="#FFFFFF">Descubra o que</text>'
      '<text id="Headline-2" x="420" y="1297" font-family="Poppins" font-weight="700" font-size="405" letter-spacing="-8.1" fill="#FFFFFF">acontece</text>'
      '<text id="Headline-3-rosa" x="420" y="1647" font-family="Poppins" font-weight="700" font-size="405" letter-spacing="-8.1" fill="#FF6B9B">perto de você.</text></g>')
    a('<g id="08-QR-code">' + fig((68, 81), 82, 83, 84) + '</g>')
    a('<g id="09-CTA-Baixe-o-app">' + fig(85) +
      '<text id="CTA-BAIXE-O-APP" x="633.2" y="1964.2" font-family="Poppins" font-weight="700" font-size="96.6" fill="#0A3A50">BAIXE O APP</text></g>')
    a('<g id="10-Card-download">' + fig(87) +
      '<text id="Card-linha-1" x="1808.8" y="2049.3" font-family="Poppins" font-weight="700" font-size="148.5" letter-spacing="-6" fill="#1C3F53">Aponte a câmera para o QR</text>'
      '<text id="Card-linha-2" x="1808.8" y="2225.3" font-family="Poppins" font-weight="700" font-size="148.5" letter-spacing="-6" fill="#1C3F53">Code e</text>'
      '<text id="Card-linha-2-rosa" x="2321.7" y="2225.3" font-family="Poppins" font-weight="700" font-size="148.5" letter-spacing="-6" fill="#F65B88">baixe o app.</text></g>')
    a('<g id="11-Badges-oficiais"><g id="Badge-App-Store">' + fig((91, 97)) + '</g><g id="Badge-Google-Play">' + fig(90) + '</g></g>')

    # ── Celular (mockup do Figma) ──
    a('<g id="12-Smartphone-mockup">' + fig(98) + '</g>')

    # pin 3D saindo da tela (sobre o pin ciano da interface)
    sx, sy = img2canvas(1988, 1212)
    pr_ = 118
    dd, body = pin3d('Pin3D-tela', pr_, 'cyan'); D.append(dd)
    ground = V2.pin_ground('Pin3D-tela', pr_, 'cyan')
    a(f'<g id="13-Pin3D-saindo-da-tela"><g transform="translate({sx:.1f} {sy:.1f}) rotate({PHONE_ROT})">{ground}</g>'
      f'<g transform="translate({sx:.1f} {sy:.1f}) rotate(4) scale(.96 1)">{body}</g></g>')

    # trajetos (linhas de conexão discretas)
    lx, ly = img2canvas(2240, 1000)
    tgt = []
    for key, r in [('pv', 215), ('jat', 128)]:
        px, py = PTS['pin_' + key]; tgt.append((px, py - 1.6 * r))
    a('<g id="14-Trajetos" fill="none" stroke="#FFFFFF" stroke-linecap="round" stroke-width="11" stroke-dasharray="0.1 34" stroke-opacity=".8">')
    (x1, y1), (x2, y2) = tgt
    a(f'<path d="M {lx:.0f},{ly:.0f} C {lx+900:.0f},{ly-520:.0f} {x2-700:.0f},{y2-650:.0f} {x2:.0f},{y2-30:.0f}"/>')
    a(f'<path d="M {lx:.0f},{ly:.0f} C {lx+1300:.0f},{ly+80:.0f} {x1-500:.0f},{y1-900:.0f} {x1:.0f},{y1-40:.0f}"/>')
    a('</g>')

    # ícone musical (Figma)
    a('<g id="15-Icone-musical-3D">' + fig((99, 138)) + '</g>')

    # pins 3D do mapa (corpo)
    a('<g id="16-Pins-3D-no-mapa">')
    for pid, key, r, pal in sorted(MAP_PINS, key=lambda t: PTS['pin_' + t[1]][1]):
        x, y = PTS['pin_' + key]
        dd, body = pin3d(pid, r, pal); D.append(dd)
        a(f'<g id="{pid}" transform="translate({x:.1f} {y:.1f}) scale(.96 1)">{body}</g>')
    a('</g>')

    # cartões fotográficos (secundários, sem texto)
    a('<g id="17-Cards-de-experiencias">')
    for cid, img, label, chip, x, y, rot in CARDS:
        cd, cb = card3d(cid, img, label, chip)
        D.append(cd); a(f'<g id="{cid}" transform="translate({x} {y}) rotate({rot})">{cb}</g>')
    a('</g>')

    # gastronomia (Figma), site/IG, pin rosa (Figma), canto amarelo
    a('<g id="19-Icone-gastronomia-3D">' + fig((139, 179)) + '</g>')
    a('<g id="20-Pin-rosa-3D-card">' + fig((189, 211)) + '</g>')
    a('<g id="21-Acento-amarelo">' + fig(8) + '</g>')

    body = '\n'.join(P)
    D += defs_closure(body)
    head = (f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            '<title>TNEVE — Outdoor 9x3 m — O mapa ganha vida</title>\n'
            '<desc>Prancheta 9000x3000 un. (1 un. = 1 mm). Mapa © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors.</desc>\n')
    return head + '<defs>\n' + '\n'.join(D) + '\n</defs>\n' + body + '\n</svg>'

if __name__ == '__main__':
    svg = build()
    open(sys.argv[1], 'w', encoding='utf-8').write(svg)
    print('ok', os.path.getsize(sys.argv[1]))
