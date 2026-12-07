#!/usr/bin/env python3
"""TNEVE — Outdoor 9x3 m (versão rosa). Gera o SVG híbrido editável."""
import base64, math, re, os, sys
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
UP = '/root/.claude/uploads/063e7248-fee8-5fea-aff6-3e3f3f7a4b34/'
FONTS = os.path.expanduser('~/.fonts/')

# ── Paleta ────────────────────────────────────────────────────────────────
PETROL = '#1C3E52'; CYAN = '#28BCD3'; CYAN_I = '#4EB2C9'; OFF = '#F9FAFD'
GOLD = '#EAC168'; PINK = '#F45B88'; PINK2 = '#E88AA6'; YELLOW = '#FFC857'; WHITE = '#FFFFFF'

W, H = 9000, 3000

def b64(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

# ── Métrica tipográfica (Poppins/Inter, sem kerning) ──────────────────────
_fc = {}
def text_w(s, font, size, ls=0):
    if font not in _fc:
        t = TTFont(font); _fc[font] = (t['hmtx'].metrics, t.getBestCmap(), t['head'].unitsPerEm)
    m, cmap, upm = _fc[font]
    return sum(m[cmap[ord(c)]][0] for c in s) * size / upm + ls * (len(s) - 1)

POP = lambda w: FONTS + f'Poppins-latin-{w}.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'

# ── SVGs 3D originais: incorporados sem alteração, apenas com IDs prefixados ─
def load_icon(path, prefix):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<\?xml[^>]*\?>', '', s)
    s = re.sub(r'<title>.*?</title>|<desc>.*?</desc>', '', s, flags=re.S)
    inner = re.search(r'<svg[^>]*>(.*)</svg>', s, re.S).group(1)
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', inner)
    return inner.strip()

music_inner = load_icon(UP + 'aa57b769-icone-musical-rosa.svg', 'mus-')
gastro_inner = load_icon(UP + '95de5139-icone-gastronomia.svg', 'gas-')
MUSIC_BODY = 'M 264,96 C 296,96 336,105 370,109 L 491,127 C 544,134 575,154 589,195 C 601,230 606,259 596,291 L 533,492 C 521,531 503,567 475,590 C 451,610 422,620 386,615 L 155,574 C 112,567 86,553 73,529 C 65,515 56,493 49,472 L 44,445 C 38,424 45,400 57,371 L 124,203 C 148,140 195,96 264,96 Z'
GASTRO_BODY = 'M 49,480 C 62,422 99,299 130,211 C 155,145 200,109 261,98 C 323,87 409,78 487,75 C 540,72 572,84 595,112 C 620,138 647,179 653,209 C 660,240 651,266 640,301 L 564,557 C 549,610 516,642 466,654 C 448,659 430,661 403,660 L 164,648 C 112,646 75,629 55,594 C 39,568 33,529 49,480 Z'

def smooth_shadow(shape, color, n, w_max, w_min, op_total, d0, d1):
    """Sombra difusa sem filtros: n camadas de traço decrescente, opacidade distribuída."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        sw = w_max + (w_min - w_max) * t
        dx = d0[0] + (d1[0] - d0[0]) * t; dy = d0[1] + (d1[1] - d0[1]) * t
        out.append(shape.replace('/>', f' fill="{color}" stroke="{color}" stroke-width="{sw:.0f}" stroke-linejoin="round" opacity="{op_total/n:.4f}" transform="translate({dx:.1f} {dy:.1f})"/>'))
    return '\n'.join(out)

def soft_shadow(shape, color, layers, extra=''):
    """Sombra suave sem filtros: cópias empilhadas com traço largo e baixa opacidade."""
    out = []
    for sw, op, dx, dy in layers:
        out.append(shape.replace('/>', f' fill="{color}" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" opacity="{op}" transform="translate({dx} {dy})"{extra}/>'))
    return '\n'.join(out)

# ── Layout ───────────────────────────────────────────────────────────────
ML = 430                     # margem esquerda
HL_SIZE = 350; HL_LS = -7
HL = [('Descubra o que', PETROL, 950), ('acontece', PETROL, 1315), ('perto de você.', WHITE, 1680)]
hl_w = [text_w(t, POP(600), HL_SIZE, HL_LS) for t, _, _ in HL]

# Celular (coordenadas locais centradas)
PW, PH, PR = 1180, 2450, 186
PX, PY, PROT = 4660, 1530, -9
SCR_IN = 46
SW_, SH_ = PW - 2 * SCR_IN, PH - 2 * SCR_IN
th = math.radians(PROT)
def to_canvas(x, y):
    return (PX + x * math.cos(th) - y * math.sin(th), PY + x * math.sin(th) + y * math.cos(th))

# Fotografia: 2000x1328 → recorte orgânico à direita
PH_S = 2.30; PH_X = 4400; PH_Y = -27
PHOTO_CLIP = 'M 5600,0 L 9000,0 L 9000,3000 L 4750,3000 C 4720,2400 4700,1500 4850,950 C 4990,430 5250,110 5600,0 Z'
RIBBON = 'M 5405,0 C 5060,115 4800,440 4660,955 C 4505,1510 4530,2400 4555,3000 L 4750,3000 C 4720,2400 4700,1500 4850,950 C 4990,430 5250,110 5600,0 Z'

# ── Montagem ─────────────────────────────────────────────────────────────
def build(fonts_css=''):
    P = []; a = P.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    a('<title>TNEVE — Outdoor 9x3 m — Versão rosa</title>')
    a('<desc>Campanha OOH TNEVE. Prancheta 9000x3000 unidades (1 unidade = 1 mm no outdoor de 9 x 3 m). SVG híbrido: vetores e textos editáveis; fotografia, captura do app, ícone do app e QR code como imagens incorporadas.</desc>')
    if fonts_css: a(f'<style>{fonts_css}</style>')

    # ---------- defs ----------
    a('<defs>')
    a(f'''<radialGradient id="bg-pink-light" gradientUnits="userSpaceOnUse" cx="1500" cy="900" r="4300">
  <stop offset="0" stop-color="#F86C97"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="#EC4C7F"/></radialGradient>
<linearGradient id="rose-wave" gradientUnits="userSpaceOnUse" x1="0" y1="2100" x2="4300" y2="3000">
  <stop offset="0" stop-color="#F98AAB"/><stop offset="1" stop-color="#F7759C"/></linearGradient>
<linearGradient id="cyan-ribbon" gradientUnits="userSpaceOnUse" x1="5400" y1="0" x2="4600" y2="3000">
  <stop offset="0" stop-color="#3CCBE0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="#1FA9C0"/></linearGradient>
<linearGradient id="cyan-corner" gradientUnits="userSpaceOnUse" x1="0" y1="2450" x2="900" y2="3000">
  <stop offset="0" stop-color="#36C7DC"/><stop offset="1" stop-color="#22B0C7"/></linearGradient>
<clipPath id="photo-mask"><path d="{PHOTO_CLIP}"/></clipPath>
<linearGradient id="photo-edge-blend" gradientUnits="userSpaceOnUse" x1="4700" y1="0" x2="5500" y2="0">
  <stop offset="0" stop-color="#C2456F" stop-opacity=".22"/><stop offset="1" stop-color="#C2456F" stop-opacity="0"/></linearGradient>
<linearGradient id="phone-side" gradientUnits="userSpaceOnUse" x1="-590" y1="-1225" x2="620" y2="1255">
  <stop offset="0" stop-color="#6F7880"/><stop offset=".35" stop-color="#3B4249"/><stop offset=".62" stop-color="#5A636B"/><stop offset=".8" stop-color="#2A3036"/><stop offset="1" stop-color="#4C555D"/></linearGradient>
<linearGradient id="phone-frame" gradientUnits="userSpaceOnUse" x1="-590" y1="-1225" x2="590" y2="1225">
  <stop offset="0" stop-color="#F4F6F8"/><stop offset=".14" stop-color="#AEB5BC"/><stop offset=".32" stop-color="#E7EAED"/><stop offset=".55" stop-color="#858D95"/><stop offset=".78" stop-color="#CDD2D7"/><stop offset="1" stop-color="#5D656D"/></linearGradient>
<linearGradient id="frame-spec" gradientUnits="userSpaceOnUse" x1="-590" y1="-1225" x2="300" y2="200">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".95"/><stop offset=".45" stop-color="#FFFFFF" stop-opacity=".25"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<clipPath id="screen-mask"><rect x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" rx="146"/></clipPath>
<linearGradient id="glass-sheen" gradientUnits="userSpaceOnUse" x1="-544" y1="-1179" x2="544" y2="1179">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".16"/><stop offset=".3" stop-color="#FFFFFF" stop-opacity=".05"/><stop offset=".31" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<linearGradient id="glass-edge" gradientUnits="userSpaceOnUse" x1="-544" y1="-1179" x2="544" y2="1179">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".08"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".22"/></linearGradient>
<clipPath id="appicon-mask"><rect x="0" y="0" width="300" height="300" rx="70"/></clipPath>
<linearGradient id="underline-grad" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{YELLOW}"/><stop offset="1" stop-color="#FFD27A"/></linearGradient>''')
    a('</defs>')

    # ---------- 01 Background ----------
    a('<g id="01-Background">')
    a(f'<rect id="Background-pink" width="{W}" height="{H}" fill="url(#bg-pink-light)"/>')
    a('</g>')

    # ---------- 02 Organic shapes ----------
    a('<g id="02-Organic-shapes">')
    a('<path id="Rose-wave" fill="url(#rose-wave)" d="M 0,2060 C 760,1930 1500,2280 2380,2210 C 3260,2140 3820,2380 4340,3000 L 0,3000 Z"/>')
    a('<path id="Rose-wave-inner" fill="#FB9BB8" opacity=".55" d="M 0,2440 C 620,2360 1240,2620 2000,2590 C 2760,2560 3300,2720 3700,3000 L 0,3000 Z"/>')
    a('<path id="Cyan-corner" fill="url(#cyan-corner)" d="M 0,2470 C 330,2490 650,2640 860,3000 L 0,3000 Z"/>')
    a(f'<path id="Cyan-ribbon-photo-edge" fill="url(#cyan-ribbon)" d="{RIBBON}"/>')
    a('</g>')

    # ---------- 03/04 Photography ----------
    a('<g id="03-Lifestyle-photography" clip-path="url(#photo-mask)">')
    a(f'<image id="Photo-Krea-2000x1328" x="{PH_X}" y="{PH_Y}" width="{2000*PH_S:.1f}" height="{1328*PH_S:.1f}" preserveAspectRatio="xMidYMid slice" xlink:href="{b64(os.path.join(HERE,"photo.jpg"),"image/jpeg")}"/>')
    a('</g>')
    a(f'<g id="04-Photography-mask" opacity="0"><path id="Photo-mask-shape" d="{PHOTO_CLIP}" fill="none" stroke="#000"/></g>')

    # ---------- Phone ----------
    body = f'<rect x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}"/>'
    a(f'<g id="Smartphone" transform="translate({PX} {PY}) rotate({PROT})">')
    # 08 shadows
    a('<g id="08-Smartphone-shadows">')
    a(smooth_shadow(body, '#5B1131', 16, 300, 0, .34, (130, 165), (60, 72)))
    a(smooth_shadow(body, '#2E0818', 8, 40, 0, .22, (48, 58), (36, 42)))
    a('</g>')
    # 05 structure
    a('<g id="05-Smartphone-structure">')
    a('<g id="Phone-thickness">')
    for k in range(24, 0, -1):
        a(f'<rect x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}" fill="url(#phone-side)" transform="translate({1.5*k:.1f} {1.2*k:.1f})"/>')
    a(f'<rect x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}" fill="none" stroke="#FFFFFF" stroke-opacity=".28" stroke-width="3" transform="translate(36 29)"/>')
    a('</g>')
    a('<g id="Side-buttons" fill="url(#phone-side)">')
    a(f'<rect x="{PW/2-6}" y="-640" width="34" height="250" rx="12" transform="translate(30 24)"/>')
    a(f'<rect x="{-PW/2-12}" y="-820" width="24" height="120" rx="10"/><rect x="{-PW/2-12}" y="-640" width="24" height="210" rx="10"/><rect x="{-PW/2-12}" y="-390" width="24" height="210" rx="10"/>')
    a('</g>')
    a(f'<rect id="Metal-frame" x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}" fill="url(#phone-frame)"/>')
    a(f'<rect id="Frame-specular" x="{-PW/2+2}" y="{-PH/2+2}" width="{PW-4}" height="{PH-4}" rx="{PR-2}" fill="none" stroke="url(#frame-spec)" stroke-width="4"/>')
    a(f'<rect id="Black-bezel" x="{-PW/2+15}" y="{-PH/2+15}" width="{PW-30}" height="{PH-30}" rx="{PR-15}" fill="#07090C"/>')
    a(f'<rect id="Bezel-inner-line" x="{-PW/2+16}" y="{-PH/2+16}" width="{PW-32}" height="{PH-32}" rx="{PR-16}" fill="none" stroke="#2A3036" stroke-width="3"/>')
    a('</g>')
    # 06 screenshot
    a('<g id="06-App-screenshot" clip-path="url(#screen-mask)">')
    a(f'<rect id="Screen-base" x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" fill="{OFF}"/>')
    a(f'<image id="App-screenshot-TNEVE-739x1600" x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" preserveAspectRatio="xMidYMid slice" xlink:href="{b64(os.path.join(HERE,"screen.jpg"),"image/jpeg")}"/>')
    a('</g>')
    # Dynamic Island + 07 reflections
    a(f'<rect id="Dynamic-island" x="-170" y="{-SH_/2+30}" width="340" height="98" rx="49" fill="#050607"/>')
    a(f'<circle id="Camera-lens" cx="118" cy="{-SH_/2+79}" r="20" fill="#11171F"/><circle cx="112" cy="{-SH_/2+73}" r="6" fill="#3C4E66" opacity=".8"/>')
    a('<g id="07-Smartphone-reflections" clip-path="url(#screen-mask)">')
    a(f'<rect id="Glass-sheen" x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" fill="url(#glass-sheen)"/>')
    a(f'<rect id="Glass-edge" x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" rx="146" fill="none" stroke="url(#glass-edge)" stroke-width="5"/>')
    a('</g>')
    a('</g>')  # Smartphone

    # ---------- 09/10 3D icons ----------
    def icon(gid, inner, bodypath, cx, cy, scale, rot, shade):
        g = [f'<g id="{gid}" transform="translate({cx} {cy}) rotate({rot}) scale({scale}) translate(-512 -512)">']
        tr = 'translate(36 -13) scale(1.48)' if 'Music' in gid else 'translate(512 512) scale(1.36) translate(-349 -368)'
        g.append(f'<g id="{gid}-cast-shadow" transform="{tr}">')
        sh = f'<path d="{bodypath}"/>'
        g.append(smooth_shadow(sh, shade, 14, 130, 0, .40, (52, 84), (20, 30)))
        g.append('</g>')
        g.append(f'<g id="{gid}-original-svg">{inner}</g>')
        g.append('</g>')
        return '\n'.join(g)
    mx, my = to_canvas(-650, -520)
    gx, gy = to_canvas(690, 700)
    a(icon('09-Music-3D-icon', music_inner, MUSIC_BODY, round(mx), round(my), 0.86, -7, '#5B0F2E'))
    a(icon('10-Gastronomy-3D-icon', gastro_inner, GASTRO_BODY, round(gx), round(gy), 0.86, 5, '#3B1E0A'))

    # ---------- 12 Logo ----------
    LY = 245
    a(f'<g id="12-Official-logo" transform="translate({ML} {LY})">')
    a(smooth_shadow('<rect x="8" y="8" width="284" height="284" rx="64"/>', '#8E1D45', 10, 60, 0, .30, (10, 30), (4, 10)))
    a(f'<g id="App-icon-official" clip-path="url(#appicon-mask)"><image width="300" height="300" xlink:href="{b64(os.path.join(HERE,"appicon.jpg"),"image/jpeg")}"/></g>')
    a('<rect width="300" height="300" rx="70" fill="none" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="3"/>')
    a(f'<text id="Wordmark-tneve" x="372" y="222" font-family="Poppins" font-weight="600" font-size="230" letter-spacing="-6" fill="{WHITE}">tneve</text>')
    a('</g>')

    # ---------- 13 Headline ----------
    a('<g id="13-Headline">')
    for i, (t, c, y) in enumerate(HL):
        a(f'<text id="Headline-line-{i+1}" x="{ML-14}" y="{y}" font-family="Poppins" font-weight="600" font-size="{HL_SIZE}" letter-spacing="{HL_LS}" fill="{c}">{t}</text>')
    a('</g>')

    # ---------- 11 Graphic accents ----------
    l3w = hl_w[2]
    u0, u1, uy = ML + 30, ML - 14 + l3w - 20, 1830
    a('<g id="11-Graphic-accents">')
    def brush(x0, y0, x1, y1, wmid, wend, bow):
        n = 24; top = []; bot = []
        for i in range(n + 1):
            t = i / n
            x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t - bow * 4 * t * (1 - t)
            w = wend + (wmid - wend) * math.sin(math.pi * t) ** 0.6
            top.append((x, y - w / 2)); bot.append((x, y + w / 2))
        pts = top + bot[::-1]
        return 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z'
    a(f'<path id="Underline-brush" fill="url(#underline-grad)" d="{brush(u0, uy+22, u1, uy-22, 66, 18, 18)}"/>')
    sx, sy = ML - 14 + hl_w[0] + 20, 720
    a(f'<g id="Sparkle" stroke="{YELLOW}" stroke-width="36" stroke-linecap="round" fill="none">')
    for ang, r0, r1 in [(-78, 95, 245), (-42, 105, 285), (-6, 95, 230)]:
        ra = math.radians(ang)
        a(f'<line x1="{sx + r0*math.cos(ra):.0f}" y1="{sy + r0*math.sin(ra):.0f}" x2="{sx + r1*math.cos(ra):.0f}" y2="{sy + r1*math.sin(ra):.0f}"/>')
    a('</g>')
    a('</g>')

    # ---------- 14 Supporting text ----------
    a('<g id="14-Supporting-text">')
    a(f'<text id="Supporting-copy" x="{ML}" y="1985" font-family="Inter" font-weight="500" font-size="112" letter-spacing="-1" fill="{WHITE}">Encontre seu próximo rolê, lugar ou experiência.</text>')
    a('</g>')

    # ---------- 15–18 Download block ----------
    BX, BY, BH = ML, 2130, 600
    QS = 528
    COLX = BX + 36 + QS + 96
    AS_W, GP_W, BAD_H = 450, 507, 150
    BW = (COLX + AS_W + 36 + GP_W + 76) - BX
    a(f'<g id="15-Download-block">')
    a(smooth_shadow(f'<rect x="{BX+20}" y="{BY+20}" width="{BW-40}" height="{BH-40}" rx="70"/>', '#7E1239', 16, 170, 10, .30, (0, 80), (0, 26)))
    a(f'<rect id="Download-card" x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="84" fill="{WHITE}"/>')
    a(f'<line id="Divider" x1="{COLX-50}" y1="{BY+120}" x2="{COLX-50}" y2="{BY+BH-120}" stroke="{PETROL}" stroke-opacity=".16" stroke-width="5" stroke-linecap="round"/>')
    a(f'<text id="CTA-line-1" x="{COLX}" y="{BY+170}" font-family="Poppins" font-weight="600" font-size="112" letter-spacing="-2" fill="{PETROL}">Aponte a câmera</text>')
    a(f'<text id="CTA-line-2" x="{COLX}" y="{BY+300}" font-family="Poppins" font-weight="600" font-size="112" letter-spacing="-2" fill="{PETROL}">e baixe o app</text>')
    a('</g>')
    a(f'<g id="16-QR-code"><image id="QR-tneve-original" x="{BX+36}" y="{BY+36}" width="{QS}" height="{QS}" xlink:href="{b64(os.path.join(HERE,"qr.png"),"image/png")}"/></g>')
    by = BY + BH - 80 - BAD_H

    def badge(gid, x, w, small, big, note):
        r = BAD_H * 0.2
        return f'''<g id="{gid}" data-placeholder="true">
<desc>PLACEHOLDER — substituir pelo badge oficial pt-BR ({note}). Proporção e posição reservadas.</desc>
<rect x="{x}" y="{by}" width="{w}" height="{BAD_H}" rx="{r}" fill="#000000" stroke="#A6A6A6" stroke-width="3"/>
<rect x="{x+32}" y="{by+33}" width="84" height="84" rx="14" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="3" stroke-dasharray="10 8"/>
<text x="{x+140}" y="{by+62}" font-family="Inter" font-weight="500" font-size="32" fill="#FFFFFF">{small}</text>
<text x="{x+138}" y="{by+118}" font-family="Inter" font-weight="600" font-size="58" letter-spacing="-1" fill="#FFFFFF">{big}</text>
</g>'''
    a(badge('17-App-Store-badge-PLACEHOLDER', COLX, AS_W, 'Baixar na', 'App Store', 'Apple Marketing Tools — Download on the App Store, pt-BR'))
    a(badge('18-Google-Play-badge-PLACEHOLDER', COLX + AS_W + 36, GP_W, 'Disponível no', 'Google Play', 'Google Play Badges — pt-BR'))

    # ---------- 19 Website ----------
    a(f'<g id="19-Website"><text id="Website-url" x="{BX+BW+120}" y="{by+BAD_H-28}" font-family="Inter" font-weight="600" font-size="96" letter-spacing="0" fill="{WHITE}" fill-opacity=".92">tneve.app</text></g>')

    a('</svg>')
    return '\n'.join(x for x in P if x)

if __name__ == '__main__':
    out = sys.argv[1]
    open(out, 'w', encoding='utf-8').write(build())
    print('ok', out, os.path.getsize(out), 'hl widths', [round(w) for w in hl_w])
