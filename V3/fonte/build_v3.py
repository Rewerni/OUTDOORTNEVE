#!/usr/bin/env python3
"""TNEVE — Outdoor 9x3 m — Versão azul-petróleo (V3).
Reaproveita os componentes da V2 (mockup, cápsulas 3D, pin 3D, mapa real) com nova composição, paleta e tela."""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import text_w, POP, smooth_shadow, load_icon, UP, GASTRO_BODY, CYAN, PINK, YELLOW, WHITE, GOLD
import build_v2 as V2
from build_v2 import (img64, pin_d, pin3d, pin_ground, capsule3d, calendar_icon, pin_icon, phone_defs, phone_group,
                      UI, WM_D, GP_URI, screen_ui, map_to_local, PIN3D_A, GP_RATIO, PW, PH, SW_, SH_, VW, VH, K, PIN_PALETTES, CAP_PALETTES)

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
W, H = 9000, 3000
PETROL = '#123F52'; PETROL_D = '#0C3141'; PETROL_L = '#1A5068'

# sombras das cápsulas/pins no ambiente azul
CAP_PALETTES['pink']['shadow'] = '#061A24'
CAP_PALETTES['yellow']['shadow'] = '#061A24'
PIN_PALETTES['pink']['shadow'] = '#3A0A20'

# ════════════════════════════════════════════════════════════════════════
# Tela demonstrativa V3 (739 x 1600) — tema escuro petróleo, foco em descoberta local
# ════════════════════════════════════════════════════════════════════════
MAPC = (30, 520, 679, 548)        # cartão do mapa (x, y, w, h)
PINS = [(372, 120, GOLD), (150, 246, CYAN), (488, 222, PINK), (300, 312, '#1C3E52'), (142, 470, YELLOW), (254, 392, CYAN)]
PIN3D = (606, 386)                 # ponta de Ponta Verde (coords do mapa 679x600)

def tag_icon(x, y, s, c):
    return (f'<g fill="none" stroke="{c}" stroke-width="{s*0.1:.1f}" stroke-linejoin="round">'
            f'<path d="M {x+s*0.1:.1f},{y+s*0.48:.1f} L {x+s*0.5:.1f},{y+s*0.08:.1f} L {x+s*0.9:.1f},{y+s*0.08:.1f} L {x+s*0.9:.1f},{y+s*0.48:.1f} L {x+s*0.5:.1f},{y+s*0.9:.1f} Z"/></g>'
            f'<circle cx="{x+s*0.7:.1f}" cy="{y+s*0.28:.1f}" r="{s*0.07:.1f}" fill="{c}"/>')

def screen_v3(p='ui3'):
    mx, my, mw, mh = MAPC
    defs = f'''<linearGradient id="{p}-bg-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{VH}">
  <stop offset="0" stop-color="#0F3545"/><stop offset="1" stop-color="#0B2A38"/></linearGradient>
<clipPath id="{p}-map-clip"><rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="30"/></clipPath>
<clipPath id="{p}-event-clip"><rect x="30" y="1092" width="679" height="300" rx="30"/></clipPath>
<linearGradient id="{p}-event-shade" gradientUnits="userSpaceOnUse" x1="0" y1="1150" x2="0" y2="1392">
  <stop offset="0" stop-color="#071C26" stop-opacity="0"/><stop offset="1" stop-color="#071C26" stop-opacity=".9"/></linearGradient>
<linearGradient id="{p}-tile-pink" gradientUnits="userSpaceOnUse" x1="0" y1="282" x2="0" y2="398"><stop offset="0" stop-color="#FF86AB"/><stop offset="1" stop-color="#F0517F"/></linearGradient>
<linearGradient id="{p}-tile-yellow" gradientUnits="userSpaceOnUse" x1="0" y1="282" x2="0" y2="398"><stop offset="0" stop-color="#FFDB7E"/><stop offset="1" stop-color="#F7BB3E"/></linearGradient>
<linearGradient id="{p}-tile-cyan" gradientUnits="userSpaceOnUse" x1="0" y1="282" x2="0" y2="398"><stop offset="0" stop-color="#62D6E8"/><stop offset="1" stop-color="#22AFC6"/></linearGradient>'''
    o = []; a = o.append
    a(f'<rect id="{p}-background" width="{VW}" height="{VH}" fill="url(#{p}-bg-grad)"/>')
    # status bar
    a(f'<g id="{p}-status-bar" fill="#FFFFFF"><text x="68" y="62" font-family="Inter" font-weight="600" font-size="29">9:41</text>'
      f'<rect x="583" y="50" width="6" height="10" rx="1.5"/><rect x="592" y="46" width="6" height="14" rx="1.5"/><rect x="601" y="42" width="6" height="18" rx="1.5"/><rect x="610" y="38" width="6" height="22" rx="1.5"/>'
      f'<path d="M 625,46 C 636,35 652,35 663,46 M 631,52 C 638,45 650,45 657,52" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/><circle cx="644" cy="58" r="3.5"/>'
      f'<rect x="672" y="39" width="38" height="21" rx="6" fill="none" stroke="#FFFFFF" stroke-opacity=".5" stroke-width="2.5"/><rect x="675.5" y="42.5" width="27" height="14" rx="3.5"/></g>')
    # topo: marca + busca
    a(f'<path id="{p}-logo-tneve" d="{WM_D}" fill="#FFFFFF" fill-rule="evenodd" transform="translate(40 112) scale(0.19)"/>')
    a(f'<g id="{p}-search-button"><circle cx="666" cy="140" r="34" fill="#FFFFFF" fill-opacity=".1"/>{UI["search"](650, 124, 32, "#FFFFFF")}</g>')
    # localização
    a(f'<g id="{p}-location-chip"><rect x="36" y="194" width="246" height="56" rx="28" fill="#FFFFFF" fill-opacity=".1" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="2"/>'
      f'<path d="{pin_d(11, 66, 236)}" fill="{PINK}"/><circle cx="66" cy="218.4" r="4.6" fill="#FFFFFF"/>'
      f'<text x="88" y="230" font-family="Inter" font-weight="600" font-size="23" fill="#FFFFFF">Maceió, AL</text>'
      f'<polyline points="242,216 251,225 260,216" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    # categorias
    cats = [('Eventos', 'pink', lambda x, y, s: calendar_icon(x, y, s, '#FFFFFF')),
            ('Lugares', 'yellow', lambda x, y, s: pin_icon(x, y, s, '#123F52', '#FFD574')),
            ('Ofertas', 'cyan', lambda x, y, s: tag_icon(x, y, s, '#123F52'))]
    a(f'<g id="{p}-categories">')
    for i, (lb, col, ic) in enumerate(cats):
        x = 40 + i * 227
        dark = {'pink': '#C2365F', 'yellow': '#D0961E', 'cyan': '#178EA2'}[col]
        a(f'<rect x="{x}" y="288" width="205" height="116" rx="30" fill="{dark}"/>')
        a(f'<rect x="{x}" y="282" width="205" height="116" rx="30" fill="url(#{p}-tile-{col})"/>')
        a(f'<rect x="{x+12}" y="288" width="181" height="40" rx="20" fill="#FFFFFF" fill-opacity=".22"/>')
        a(ic(x + 74, 309, 58))
        a(f'<text x="{x+102.5}" y="444" text-anchor="middle" font-family="Inter" font-weight="600" font-size="23" fill="#FFFFFF">{lb}</text>')
    a('</g>')
    # seção mapa
    a(f'<text x="36" y="500" font-family="Poppins" font-weight="700" font-size="30" fill="#FFFFFF">Explore por perto</text>')
    a(f'<text x="703" y="498" text-anchor="end" font-family="Inter" font-weight="600" font-size="21" fill="#62D6E8">Ver mapa ›</text>')
    a(f'<g id="{p}-map-card" clip-path="url(#{p}-map-clip)">')
    a(f'<image id="{p}-map-Maceio-OpenFreeMap" x="{mx}" y="{my}" width="679" height="600" preserveAspectRatio="none" xlink:href="{img64(os.path.join(HERE,"map_v3.jpg"))}"/>')
    a(f'<g id="{p}-map-pins">')
    for (x, y, c) in PINS:
        a(V2.flat_pin(x + mx, y + my, c, r=20))
    a('</g>')
    a(f'<g id="{p}-user-location"><circle cx="{mx+214}" cy="{my+168}" r="30" fill="#2D8CFF" fill-opacity=".18"/><circle cx="{mx+214}" cy="{my+168}" r="13" fill="#2D8CFF" stroke="#FFFFFF" stroke-width="5"/></g>')
    a(f'<g id="{p}-map-attribution"><rect x="{mx}" y="{my+mh-34}" width="{mw}" height="34" fill="#FFFFFF" fill-opacity=".86"/>'
      f'<text x="{mx+16}" y="{my+mh-11}" font-family="Inter" font-weight="600" font-size="15" fill="#2C6E8E">© OpenFreeMap  © OpenMapTiles  © OpenStreetMap contributors</text></g>')
    a('</g>')
    # card de evento (fictício)
    a(f'<g id="{p}-event-card"><g clip-path="url(#{p}-event-clip)">'
      f'<image x="30" y="1060" width="679" height="396" preserveAspectRatio="xMidYMid slice" xlink:href="{img64(os.path.join(HERE,"v3_event_crop.jpg"))}"/>'
      f'<rect x="30" y="1092" width="679" height="300" fill="url(#{p}-event-shade)"/></g>'
      f'<rect x="54" y="1114" width="196" height="44" rx="22" fill="{PINK}"/><text x="152" y="1144" text-anchor="middle" font-family="Inter" font-weight="700" font-size="20" fill="#FFFFFF">Música ao vivo</text>'
      f'<circle cx="660" cy="1138" r="30" fill="#FFFFFF" fill-opacity=".9"/>'
      f'<g transform="translate(646 1126)" fill="{PINK}"><path d="M 14,26 C 3,17 0,11 0,7 C 0,2.5 3.5,-0.5 7.5,-0.5 C 10.5,-0.5 13,1.5 14,4.5 C 15,1.5 17.5,-0.5 20.5,-0.5 C 24.5,-0.5 28,2.5 28,7 C 28,11 25,17 14,26 Z"/></g>'
      f'<text x="56" y="1316" font-family="Poppins" font-weight="700" font-size="40" letter-spacing="-0.5" fill="#FFFFFF">Festival na Orla</text>'
      f'{UI["cal"](56, 1340, 28, "#FFFFFF")}<text x="94" y="1363" font-family="Inter" font-weight="600" font-size="22" fill="#FFFFFF">Hoje à noite</text>'
      f'{UI["loc"](262, 1338, 30, "#FFFFFF")}<text x="298" y="1363" font-family="Inter" font-weight="600" font-size="22" fill="#FFFFFF">Orla de Ponta Verde</text></g>')
    # navegação
    a(f'<g id="{p}-tab-bar"><rect x="22" y="1414" width="695" height="122" rx="61" fill="#1D4C62" stroke="#FFFFFF" stroke-opacity=".1" stroke-width="2"/>')
    tabs = [('search', 'Buscar'), ('people', 'Postagens'), ('home', 'Home'), ('bag', 'Compras'), ('person', 'Perfil')]
    for i, (ic, lb) in enumerate(tabs):
        x = 92 + i * 139
        if ic == 'home':
            a(f'<circle cx="{x}" cy="1463" r="40" fill="#FFFFFF" fill-opacity=".14"/>')
        a(UI[ic](x - 21, 1436, 42, '#FFFFFF'))
        a(f'<text x="{x}" y="1510" text-anchor="middle" font-family="Inter" font-weight="700" font-size="19" fill="#FFFFFF">{lb}</text>')
    a('</g>')
    a(f'<rect id="{p}-home-indicator" x="282" y="1568" width="175" height="9" rx="4.5" fill="#FFFFFF" fill-opacity=".85"/>')
    return defs, '\n'.join(o)

def map3_to_local(mx_, my_):
    vx, vy = mx_ + MAPC[0], my_ + MAPC[1]
    return (-SW_ / 2 + vx * K, -SH_ / 2 + vy * K)

# ════════════════════════════════════════════════════════════════════════
# Composição V3
# ════════════════════════════════════════════════════════════════════════
ML = 430
PX, PY, PROT = 4700, 1510, -9
th = math.radians(PROT)
def l2c(lx, ly):
    return (PX + lx * math.cos(th) - ly * math.sin(th), PY + lx * math.sin(th) + ly * math.cos(th))

PH_S, PH_X, PH_Y = 2.45, 4100, -120
PHOTO_CLIP = 'M 5650,0 L 9000,0 L 9000,3000 L 4900,3000 C 4790,2520 4760,1760 4880,1200 C 5010,610 5280,190 5650,0 Z'
RIBBON = 'M 5555,0 C 5175,195 4900,605 4775,1190 C 4650,1760 4680,2520 4795,3000 L 4900,3000 C 4790,2520 4760,1760 4880,1200 C 5010,610 5280,190 5650,0 Z'

HL_SIZE, HL_LS, HL_W = 405, -12, 700
HL = [('Descubra o que', WHITE, 885), ('acontece', WHITE, 1275), ('perto de você.', '#FF6B9B', 1665)]

def build():
    hl_w = [text_w(t, POP(HL_W), HL_SIZE, HL_LS) for t, _, _ in HL]
    D = []; P = []; a = P.append
    D.append(f'''<radialGradient id="bg-petrol-grad" gradientUnits="userSpaceOnUse" cx="1300" cy="700" r="6200">
  <stop offset="0" stop-color="#1A4C62"/><stop offset=".45" stop-color="{PETROL}"/><stop offset="1" stop-color="{PETROL_D}"/></radialGradient>
<radialGradient id="phone-halo-grad" gradientUnits="userSpaceOnUse" cx="{PX}" cy="{PY}" r="1700">
  <stop offset="0" stop-color="#2E7790" stop-opacity=".55"/><stop offset=".6" stop-color="#2E7790" stop-opacity=".15"/><stop offset="1" stop-color="#2E7790" stop-opacity="0"/></radialGradient>
<linearGradient id="pink-wave-grad" gradientUnits="userSpaceOnUse" x1="0" y1="2500" x2="1200" y2="3000">
  <stop offset="0" stop-color="#FF7CA5"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
<linearGradient id="pink-mid-grad" gradientUnits="userSpaceOnUse" x1="2600" y1="2700" x2="4900" y2="3000">
  <stop offset="0" stop-color="#F7689A"/><stop offset="1" stop-color="#EE4F80"/></linearGradient>
<linearGradient id="cyan-grad" gradientUnits="userSpaceOnUse" x1="4700" y1="0" x2="9000" y2="3000">
  <stop offset="0" stop-color="#4FD2E6"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<clipPath id="photo-mask"><path d="{PHOTO_CLIP}"/></clipPath>
<linearGradient id="photo-grade-left" gradientUnits="userSpaceOnUse" x1="4760" y1="0" x2="6000" y2="0">
  <stop offset="0" stop-color="{PETROL}" stop-opacity=".38"/><stop offset="1" stop-color="{PETROL}" stop-opacity="0"/></linearGradient>
<linearGradient id="photo-grade-bottom" gradientUnits="userSpaceOnUse" x1="0" y1="2300" x2="0" y2="3000">
  <stop offset="0" stop-color="{PETROL_D}" stop-opacity="0"/><stop offset="1" stop-color="{PETROL_D}" stop-opacity=".35"/></linearGradient>
<clipPath id="appicon-mask"><rect x="0" y="0" width="260" height="260" rx="61"/></clipPath>
<clipPath id="qr-mask"><rect x="0" y="0" width="600" height="600" rx="40"/></clipPath>
<linearGradient id="cta-pill-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="124">
  <stop offset="0" stop-color="#FFD978"/><stop offset="1" stop-color="#F8BE45"/></linearGradient>''')
    D.append(phone_defs())
    sd, sb = screen_ui('ui3'); D.append(sd)

    # 01 fundo
    a('<g id="01-Background">')
    a(f'<rect id="Background-petrol" width="{W}" height="{H}" fill="url(#bg-petrol-grad)"/>')
    a(f'<circle id="Phone-halo" cx="{PX}" cy="{PY}" r="1700" fill="url(#phone-halo-grad)"/>')
    a('</g>')
    # 02 formas
    a('<g id="02-Organic-shapes">')
    a('<path id="Pink-wave-left" fill="url(#pink-wave-grad)" d="M 0,2470 C 420,2470 830,2660 1130,3000 L 0,3000 Z"/>')
    a('<path id="Pink-wave-middle" fill="url(#pink-mid-grad)" d="M 2350,3000 C 2900,2760 3640,2640 4380,2700 C 4600,2720 4760,2780 4860,2850 L 4900,3000 Z"/>')
    a(f'<path id="Cyan-ribbon-photo-edge" fill="url(#cyan-grad)" d="{RIBBON}"/>')
    a('</g>')
    # 03 foto
    a('<g id="03-Lifestyle-photography" clip-path="url(#photo-mask)">')
    a(f'<image id="Photo-Krea-2000x1328" x="{PH_X}" y="{PH_Y}" width="{2000*PH_S:.1f}" height="{1328*PH_S:.1f}" preserveAspectRatio="xMidYMid slice" xlink:href="{img64(os.path.join(HERE,"photo.jpg"))}"/>')
    a('<g id="Photo-color-harmony"><rect x="4700" y="0" width="1600" height="3000" fill="url(#photo-grade-left)"/><rect x="4700" y="2300" width="4300" height="700" fill="url(#photo-grade-bottom)"/></g>')
    a('</g>')
    a(f'<g id="04-Photography-mask" opacity="0"><path d="{PHOTO_CLIP}" fill="none" stroke="#000"/></g>')
    a(f'<path id="Cyan-corner-accent" fill="url(#cyan-grad)" d="M 8330,0 L 9000,0 L 9000,500 C 8830,300 8600,110 8330,0 Z"/>')

    # pin 3D: efeitos de chão dentro da tela
    pr = 168
    lx, ly = map_to_local(*PIN3D_A)
    ground = f'<g id="Pin3D-ground" transform="translate({lx:.1f} {ly:.1f})">{pin_ground("Pin3D-pink", pr, "pink")}</g>'
    # 05–08 celular
    ph = phone_group(f'translate({PX} {PY}) rotate({PROT})', sb, ground)
    ph = ph.replace("'#5B1131'", '').replace('#5B1131', '#04141C').replace('#2E0818', '#020A0E')
    a(ph)
    # 20 pin 3D
    cx, cy = l2c(lx, ly)
    dd, body = pin3d('Pin3D-pink', pr, 'pink'); D.append(dd)
    a(f'<g id="20-3D-pin"><g id="Pin3D-pink" transform="translate({cx:.1f} {cy:.1f}) rotate(9) scale(.96 1)">{body}</g></g>')

    # 10 ícone gastronomia (SVG original)
    gastro_inner = load_icon(UP + '95de5139-icone-gastronomia.svg', 'gas-')
    a(f'<g id="10-Gastronomy-3D-icon" transform="translate(5640 2330) rotate(6) scale(0.7) translate(-512 -512)">')
    a('<g id="10-Gastronomy-cast-shadow" transform="translate(512 512) scale(1.36) translate(-349 -368)">'
      + smooth_shadow(f'<path d="{GASTRO_BODY}"/>', '#061A24', 14, 130, 0, .45, (52, 84), (20, 30)) + '</g>')
    a(f'<g id="10-Gastronomy-original-svg">{gastro_inner}</g></g>')

    # 21 cápsulas
    a('<g id="21-3D-capsules">')
    cd, cb, cw1, ch1 = capsule3d('Capsule-Hoje', 'Hoje à noite', 'yellow', lambda x, y, s: calendar_icon(x, y, s, '#123F52'))
    D.append(cd)
    a(f'<g id="Capsule-Hoje-a-noite-yellow" transform="translate(5230 760) rotate(-9) skewX(-10)">{cb}</g>')
    cd, cb, cw2, ch2 = capsule3d('Capsule-Perto', 'Perto de você', 'pink', lambda x, y, s: pin_icon(x, y, s, '#FFFFFF', '#F2527F'))
    D.append(cd)
    a(f'<g id="Capsule-Perto-de-voce-pink" transform="translate(5560 420) rotate(-9) skewX(-10)">{cb}</g>')
    a('</g>')

    # 12 logo
    a(f'<g id="12-Official-logo" transform="translate({ML} 196)">')
    a(smooth_shadow('<rect x="8" y="8" width="244" height="244" rx="56"/>', '#030F15', 10, 60, 0, .4, (10, 28), (4, 10)))
    a(f'<g id="App-icon-official" clip-path="url(#appicon-mask)"><image width="260" height="260" xlink:href="{img64(os.path.join(HERE,"appicon.jpg"))}"/></g>')
    a('<rect width="260" height="260" rx="61" fill="none" stroke="#FFFFFF" stroke-opacity=".45" stroke-width="4"/>')
    a(f'<text id="Wordmark-tneve" x="318" y="192" font-family="Poppins" font-weight="600" font-size="206" letter-spacing="-6" fill="{WHITE}">tneve</text>')
    a('</g>')

    # 13 headline
    a('<g id="13-Headline">')
    for i, (t, c, y) in enumerate(HL):
        a(f'<text id="Headline-line-{i+1}" x="{ML-18}" y="{y}" font-family="Poppins" font-weight="{HL_W}" font-size="{HL_SIZE}" letter-spacing="{HL_LS}" fill="{c}">{t}</text>')
    a('</g>')
    # 14 subtítulo
    a(f'<g id="14-Subtitle"><text id="Subtitle" x="{ML}" y="1893" font-family="Inter" font-weight="500" font-size="122" letter-spacing="-2" fill="#FFFFFF" fill-opacity=".92">Eventos, lugares e experiências em um só app.</text></g>')

    # 15 bloco de download
    BX, BY, QS = ML, 2010, 580
    CW, CH = QS + 80, 40 + QS + 24 + 124 + 36
    a('<g id="15-Download-block">')
    a(smooth_shadow(f'<rect x="{BX+20}" y="{BY+20}" width="{CW-40}" height="{CH-40}" rx="70"/>', '#020C11', 14, 150, 8, .45, (0, 70), (0, 24)))
    a(f'<rect id="QR-card" x="{BX}" y="{BY}" width="{CW}" height="{CH}" rx="80" fill="#FFFFFF"/>')
    a('</g>')
    a(f'<g id="16-QR-code" transform="translate({BX+40} {BY+40})"><g clip-path="url(#qr-mask)"><image id="QR-original-destino-tneve-com-br" width="{QS}" height="{QS}" xlink:href="{img64(os.path.join(HERE,"qr.png"))}"/></g></g>')
    py = BY + 40 + QS + 24
    a(f'<g id="CTA-Baixe-o-app" transform="translate({BX+40} {py})">'
      f'<rect x="0" y="9" width="{QS}" height="124" rx="62" fill="#D99A1E"/>'
      f'<rect x="0" y="0" width="{QS}" height="124" rx="62" fill="url(#cta-pill-grad)"/>'
      f'<rect x="24" y="9" width="{QS-48}" height="46" rx="23" fill="#FFFFFF" fill-opacity=".3"/>'
      f'<text id="CTA-label" x="{QS/2}" y="87" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="74" letter-spacing="-1" fill="{PETROL}">Baixe o app</text></g>')
    # divisória + badges empilhados
    DX = BX + CW + 120
    a(f'<line id="Divider" x1="{DX}" y1="{BY+120}" x2="{DX}" y2="{BY+CH-120}" stroke="#FFFFFF" stroke-opacity=".28" stroke-width="5" stroke-linecap="round"/>')
    BAD_H = 215; AS_W = 645; GP_W = BAD_H * GP_RATIO
    bx = DX + 120
    by1 = BY + CH / 2 - BAD_H - 40; by2 = BY + CH / 2 + 40
    a(f'''<g id="17-App-Store-badge-PLACEHOLDER" data-placeholder="true">
<desc>PENDENTE — inserir badge oficial Apple "Baixar na App Store" (pt-BR, preto). Altura 200 un.</desc>
<rect x="{bx}" y="{by1:.0f}" width="{AS_W}" height="{BAD_H}" rx="36" fill="#FFFFFF" fill-opacity=".06" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="5" stroke-dasharray="22 14"/>
<text x="{bx+AS_W/2}" y="{by1+100:.0f}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="56" fill="#FFFFFF" fill-opacity=".9">App Store</text>
<text x="{bx+AS_W/2}" y="{by1+158:.0f}" text-anchor="middle" font-family="Inter" font-weight="500" font-size="34" fill="#FFFFFF" fill-opacity=".6">badge oficial pendente</text></g>''')
    a(f'<g id="18-Google-Play-badge-official"><image id="Google-Play-badge-pt-BR-official" x="{bx}" y="{by2:.0f}" width="{GP_W:.1f}" height="{BAD_H}" xlink:href="{GP_URI}"/></g>')
    a(f'<g id="23-Legal-note"><text x="{bx}" y="{by2+BAD_H+95:.0f}" font-family="Inter" font-weight="500" font-size="44" fill="#FFFFFF" fill-opacity=".6">Interface ilustrativa.</text></g>')

    head = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            '<title>TNEVE — Outdoor 9x3 m — Versão azul-petróleo (V3)</title>\n'
            '<desc>Prancheta 9000x3000 un. (1 un. = 1 mm). Vetores e textos editáveis (Poppins, Inter); fotografia, mapa, ícone do app, QR code e badge Google Play incorporados.</desc>\n')
    return head + '<defs>\n' + '\n'.join(D) + '\n</defs>\n' + '\n'.join(P) + '\n</svg>', hl_w

def standalone_screen():
    d, b = screen_ui('ui3')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{VW}" height="{VH}" viewBox="0 0 {VW} {VH}">'
            '<title>TNEVE — Interface demonstrativa (layout real do app, conteúdo ilustrativo)</title>'
            '<desc>Conteúdo fictício. Mapa real de Maceió © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors. Pins coloridos: recurso gráfico demonstrativo.</desc>'
            f'<defs>{d}</defs>{b}</svg>')

def standalone_mockup():
    d, b = screen_ui('ui3')
    pr = 168; lx, ly = map_to_local(*PIN3D_A)
    ground = f'<g transform="translate({lx:.1f} {ly:.1f})">{pin_ground("Pin3D-pink", pr, "pink")}</g>'
    dd, body = pin3d('Pin3D-pink', pr, 'pink')
    ph = phone_group('translate(950 1550)', b, ground).replace('#5B1131', '#04141C').replace('#2E0818', '#020A0E')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1900" height="3100" viewBox="0 0 1900 3100">'
            '<title>TNEVE — Mockup smartphone V3</title>'
            f'<defs>{phone_defs()}{d}{dd}</defs>{ph}<g id="Pin3D-pink" transform="translate({lx+950:.1f} {ly+1550:.1f}) rotate(9) scale(.96 1)">{body}</g></svg>')

if __name__ == '__main__':
    svg, hl_w = build()
    open(sys.argv[1], 'w', encoding='utf-8').write(svg)
    print('ok', os.path.getsize(sys.argv[1]), 'headline widths', [round(w) for w in hl_w])
