#!/usr/bin/env python3
"""TNEVE — Outdoor 9x3 m — Versão rosa V2.
Gera: outdoor editável, interface demonstrativa, mockup, pins 3D e cápsulas 3D (SVGs independentes)."""
import base64, math, os, re, sys
from PIL import Image
import io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import (text_w, POP, b64, smooth_shadow, load_icon, UP, GASTRO_BODY,
                   PETROL, CYAN, CYAN_I, OFF, GOLD, PINK, PINK2, YELLOW, WHITE)

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
INTER_M = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
W, H = 9000, 3000
F = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')

def img64(path, mime=None):
    mime = mime or ('image/png' if path.endswith('.png') else 'image/jpeg')
    return b64(path, mime)

# wordmark oficial do app (serifada, como aparece no cabeçalho do aplicativo) — vetorizada do logo oficial
WM = open(os.path.join(SCR, 'work/wordmark.svg')).read()
WM_D = re.search(r'<path fill="#fff" fill-rule="evenodd" d="([^"]+)"', WM).group(1)
WM_W, WM_H = 860, 273

# Badge oficial Google Play pt-BR (recortado na área útil, sem alteração da arte)
GP = Image.open(os.path.join(SCR, 'dl/gp_ptbr.png')).crop((0, 29, 646, 221))
_buf = io.BytesIO(); GP.save(_buf, 'PNG', optimize=True)
GP_URI = 'data:image/png;base64,' + base64.b64encode(_buf.getvalue()).decode()
GP_RATIO = 646 / 192

# ════════════════════════════════════════════════════════════════════════
# Geometria de pin (forma dos pins oficiais: gota com furo circular)
# ════════════════════════════════════════════════════════════════════════
def pin_d(r, tx=0, ty=0):
    """Silhueta com a ponta em (tx,ty); cabeça de raio r centrada em (tx, ty-1.6r)."""
    L = 1.6 * r
    p = lambda x, y: f'{tx + x:.2f},{ty + y:.2f}'
    return (f'M {p(0,0)} C {p(-0.2*r,-0.28*r)} {p(-r,-L+0.78*r)} {p(-r,-L)} '
            f'A {r:.2f} {r:.2f} 0 1 1 {p(r,-L)} C {p(r,-L+0.78*r)} {p(0.2*r,-0.28*r)} {p(0,0)} Z')

def flat_pin(x, y, color, r=18, ring=True):
    """Pin 2D no formato oficial (ponta em x,y), em coordenadas da tela virtual 739x1600."""
    L = 1.6 * r
    s = f'<path d="{pin_d(r, x, y)}" fill="{color}"' + (f' stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round"' if ring else '') + '/>'
    s += f'<circle cx="{x:.1f}" cy="{y - L:.1f}" r="{0.42*r:.1f}" fill="#FFFFFF"/>'
    return s

# ════════════════════════════════════════════════════════════════════════
# Componente: pin 3D acetinado
# ════════════════════════════════════════════════════════════════════════
PIN_PALETTES = {
    'petrol': dict(face=['#5A8AA3', '#2F5A70', '#1C3E52', '#132C3A'], side=['#0C1F2A', '#1C3E52', '#2A5D74'],
                   rim='#9BE4F0', glow=CYAN, shadow='#0B1A24'),
    'pink':   dict(face=['#FFA3C0', '#FA6E98', '#F45B88', '#D63F6E'], side=['#8E1A40', '#B8325A', '#D94F78'],
                   rim='#FFE1EA', glow=PINK, shadow='#5B1131'),
}
def pin3d(pid, r, pal_name):
    """Pin 3D com ponta em (0,0). Retorna (defs, corpo)."""
    pal = PIN_PALETTES[pal_name]; L = 1.6 * r
    f = pal['face']; sd = pal['side']
    defs = f'''<linearGradient id="{pid}-face-grad" gradientUnits="userSpaceOnUse" x1="{-r:.0f}" y1="{-L-r:.0f}" x2="{r:.0f}" y2="0">
  <stop offset="0" stop-color="{f[0]}"/><stop offset=".33" stop-color="{f[1]}"/><stop offset=".7" stop-color="{f[2]}"/><stop offset="1" stop-color="{f[3]}"/></linearGradient>
<linearGradient id="{pid}-side-grad" gradientUnits="userSpaceOnUse" x1="{-r:.0f}" y1="{-L:.0f}" x2="{r:.0f}" y2="0">
  <stop offset="0" stop-color="{sd[0]}"/><stop offset=".6" stop-color="{sd[1]}"/><stop offset="1" stop-color="{sd[2]}"/></linearGradient>
<radialGradient id="{pid}-spec-grad" gradientUnits="userSpaceOnUse" cx="{-0.42*r:.0f}" cy="{-L-0.5*r:.0f}" r="{0.75*r:.0f}">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".12"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<linearGradient id="{pid}-rim-grad" gradientUnits="userSpaceOnUse" x1="{-r:.0f}" y1="{-L-r:.0f}" x2="{0.4*r:.0f}" y2="{-0.4*L:.0f}">
  <stop offset="0" stop-color="{pal['rim']}" stop-opacity=".95"/><stop offset=".55" stop-color="{pal['rim']}" stop-opacity=".25"/><stop offset="1" stop-color="{pal['rim']}" stop-opacity="0"/></linearGradient>
<linearGradient id="{pid}-hole-wall-grad" gradientUnits="userSpaceOnUse" x1="{-0.4*r:.0f}" y1="{-L-0.4*r:.0f}" x2="{0.4*r:.0f}" y2="{-L+0.4*r:.0f}">
  <stop offset="0" stop-color="{sd[0]}"/><stop offset="1" stop-color="{f[1]}"/></linearGradient>
<radialGradient id="{pid}-hole-grad" gradientUnits="userSpaceOnUse" cx="{-0.08*r:.0f}" cy="{-L-0.1*r:.0f}" r="{0.5*r:.0f}">
  <stop offset="0" stop-color="#FFFFFF"/><stop offset=".75" stop-color="#F7FAFC"/><stop offset="1" stop-color="#DCE6EC"/></radialGradient>'''
    sil = pin_d(r)
    b = []
    b.append(f'<g id="{pid}-extrusion">')
    n = 16
    for k in range(n, 0, -1):
        b.append(f'<path d="{sil}" fill="url(#{pid}-side-grad)" transform="translate({k*1.9:.1f} {k*1.15:.1f})"/>')
    b.append(f'<path d="{sil}" fill="none" stroke="{pal["rim"]}" stroke-opacity=".35" stroke-width="2.5" transform="translate({n*1.9:.1f} {n*1.15:.1f})"/>')
    b.append('</g>')
    b.append(f'<path id="{pid}-face" d="{sil}" fill="url(#{pid}-face-grad)"/>')
    b.append(f'<path id="{pid}-specular" d="{sil}" fill="url(#{pid}-spec-grad)"/>')
    b.append(f'<path id="{pid}-rim-light" d="{sil}" fill="none" stroke="url(#{pid}-rim-grad)" stroke-width="{max(2.5, r*0.03):.1f}"/>')
    hr = 0.42 * r
    b.append(f'<g id="{pid}-hole"><circle cx="0" cy="{-L:.1f}" r="{hr:.1f}" fill="url(#{pid}-hole-wall-grad)"/>'
             f'<circle cx="{0.05*r:.1f}" cy="{-L+0.06*r:.1f}" r="{hr*0.9:.1f}" fill="url(#{pid}-hole-grad)"/>'
             f'<circle cx="{0.05*r:.1f}" cy="{-L+0.06*r:.1f}" r="{hr*0.9:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-opacity=".9"/></g>')
    return defs, '\n'.join(b)

def pin_ground(pid, r, pal_name, rings=True):
    """Sombra de contato + anéis de localização no plano da tela (ponta em 0,0)."""
    pal = PIN_PALETTES[pal_name]; out = []
    if rings:
        out.append(f'<g id="{pid}-pulse-rings" fill="none">'
                   f'<ellipse cx="0" cy="0" rx="{2.3*r:.0f}" ry="{0.62*r:.0f}" stroke="{pal["glow"]}" stroke-width="{0.035*r:.1f}" stroke-opacity=".35"/>'
                   f'<ellipse cx="0" cy="0" rx="{1.45*r:.0f}" ry="{0.39*r:.0f}" stroke="{pal["glow"]}" stroke-width="{0.045*r:.1f}" stroke-opacity=".7"/>'
                   f'<ellipse cx="0" cy="0" rx="{0.8*r:.0f}" ry="{0.22*r:.0f}" fill="{pal["glow"]}" fill-opacity=".22"/></g>')
    # sombra projetada (silhueta rebatida no plano, luz vinda do alto à esquerda)
    sh = f'<path d="{pin_d(r)}"/>'
    out.append(f'<g id="{pid}-cast-shadow" transform="matrix(1 0 -0.85 0.32 0 0)">'
               + smooth_shadow(sh, pal['shadow'], 10, 0.5*r, 0, .30, (0.12*r, 0.1*r), (0.02*r, 0)) + '</g>')
    out.append(f'<ellipse id="{pid}-contact" cx="{0.08*r:.0f}" cy="2" rx="{0.34*r:.0f}" ry="{0.1*r:.0f}" fill="{pal["shadow"]}" opacity=".35"/>')
    return '\n'.join(out)

# ════════════════════════════════════════════════════════════════════════
# Componente: cápsula 3D
# ════════════════════════════════════════════════════════════════════════
CAP_PALETTES = {
    'pink':   dict(face=['#FF98B8', '#F86F9A', '#F2527F'], side=['#C2365F', '#A42650', '#C93B66'], gloss=.5,
                   rim='#FFE3EC', text=WHITE, shadow='#3D0C22'),
    'yellow': dict(face=['#FFE39A', '#FFCC55', '#F5B53A'], side=['#D9981E', '#BF7F12', '#D69A26'], gloss=.55,
                   rim='#FFF6D8', text=PETROL, shadow='#4A2E05'),
}
def calendar_icon(x, y, s, color):
    """Ícone de calendário (traço), caixa s x s com canto superior esquerdo em x,y."""
    sw = s * 0.1
    return (f'<g fill="none" stroke="{color}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect x="{x+sw/2:.1f}" y="{y+s*0.14:.1f}" width="{s-sw:.1f}" height="{s*0.82:.1f}" rx="{s*0.2:.1f}"/>'
            f'<line x1="{x+sw/2:.1f}" y1="{y+s*0.4:.1f}" x2="{x+s-sw/2:.1f}" y2="{y+s*0.4:.1f}"/>'
            f'<line x1="{x+s*0.3:.1f}" y1="{y+sw/2:.1f}" x2="{x+s*0.3:.1f}" y2="{y+s*0.24:.1f}"/>'
            f'<line x1="{x+s*0.7:.1f}" y1="{y+sw/2:.1f}" x2="{x+s*0.7:.1f}" y2="{y+s*0.24:.1f}"/></g>'
            f'<g fill="{color}"><circle cx="{x+s*0.32:.1f}" cy="{y+s*0.62:.1f}" r="{s*0.065:.1f}"/><circle cx="{x+s*0.5:.1f}" cy="{y+s*0.62:.1f}" r="{s*0.065:.1f}"/>'
            f'<circle cx="{x+s*0.68:.1f}" cy="{y+s*0.62:.1f}" r="{s*0.065:.1f}"/><circle cx="{x+s*0.32:.1f}" cy="{y+s*0.8:.1f}" r="{s*0.065:.1f}"/></g>')

def pin_icon(x, y, s, color, hole):
    r = s * 0.36
    return (f'<g><path d="{pin_d(r, x + s/2, y + s)}" fill="{color}"/>'
            f'<circle cx="{x+s/2:.1f}" cy="{y + s - 1.6*r:.1f}" r="{0.42*r:.1f}" fill="{hole}"/></g>')

def capsule3d(cid, text, pal_name, icon, Hc=280):
    pal = CAP_PALETTES[pal_name]
    fs = Hc * 0.44
    tw = text_w(text, POP(600), fs, -2)
    pad_l, ico, gap, pad_r = Hc * 0.34, Hc * 0.46, Hc * 0.17, Hc * 0.4
    Wc = pad_l + ico + gap + tw + pad_r
    R = Hc / 2
    fa, sd = pal['face'], pal['side']
    defs = f'''<linearGradient id="{cid}-face-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{Hc}">
  <stop offset="0" stop-color="{fa[0]}"/><stop offset=".5" stop-color="{fa[1]}"/><stop offset="1" stop-color="{fa[2]}"/></linearGradient>
<linearGradient id="{cid}-side-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{Wc:.0f}" y2="0">
  <stop offset="0" stop-color="{sd[0]}"/><stop offset=".55" stop-color="{sd[1]}"/><stop offset="1" stop-color="{sd[2]}"/></linearGradient>
<linearGradient id="{cid}-gloss-grad" gradientUnits="userSpaceOnUse" x1="0" y1="{Hc*0.05:.0f}" x2="0" y2="{Hc*0.5:.0f}">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity="{pal['gloss']}"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<linearGradient id="{cid}-rim-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{Wc*0.6:.0f}" y2="{Hc:.0f}">
  <stop offset="0" stop-color="{pal['rim']}" stop-opacity=".95"/><stop offset=".5" stop-color="{pal['rim']}" stop-opacity=".2"/><stop offset="1" stop-color="{pal['rim']}" stop-opacity="0"/></linearGradient>
<linearGradient id="{cid}-lowshade-grad" gradientUnits="userSpaceOnUse" x1="0" y1="{Hc*0.55:.0f}" x2="0" y2="{Hc:.0f}">
  <stop offset="0" stop-color="{sd[1]}" stop-opacity="0"/><stop offset="1" stop-color="{sd[1]}" stop-opacity=".35"/></linearGradient>'''
    pill = f'<rect x="0" y="0" width="{Wc:.1f}" height="{Hc}" rx="{R}"/>'
    b = [f'<g id="{cid}-shadow">' + smooth_shadow(pill, pal['shadow'], 14, Hc * 0.5, 0, .32, (Hc*0.16, Hc*0.42), (Hc*0.05, Hc*0.16)) + '</g>']
    b.append(f'<g id="{cid}-thickness">')
    n = 18
    for k in range(n, 0, -1):
        b.append(f'<rect x="0" y="0" width="{Wc:.1f}" height="{Hc}" rx="{R}" fill="url(#{cid}-side-grad)" transform="translate({k*0.55:.1f} {k*2.1:.1f})"/>')
    b.append(f'<rect x="0" y="0" width="{Wc:.1f}" height="{Hc}" rx="{R}" fill="none" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="3" transform="translate({n*0.55:.1f} {n*2.1:.1f})"/>')
    b.append('</g>')
    b.append(f'<rect id="{cid}-face" x="0" y="0" width="{Wc:.1f}" height="{Hc}" rx="{R}" fill="url(#{cid}-face-grad)"/>')
    b.append(f'<rect id="{cid}-lower-shade" x="0" y="0" width="{Wc:.1f}" height="{Hc}" rx="{R}" fill="url(#{cid}-lowshade-grad)"/>')
    b.append(f'<rect id="{cid}-gloss" x="{Hc*0.16:.1f}" y="{Hc*0.07:.1f}" width="{Wc-Hc*0.32:.1f}" height="{Hc*0.42:.1f}" rx="{Hc*0.21:.1f}" fill="url(#{cid}-gloss-grad)"/>')
    b.append(f'<rect id="{cid}-rim-light" x="1.5" y="1.5" width="{Wc-3:.1f}" height="{Hc-3}" rx="{R-1.5}" fill="none" stroke="url(#{cid}-rim-grad)" stroke-width="3.5"/>')
    ix, iy = pad_l, (Hc - ico) / 2 - Hc * 0.01
    ic = icon(ix, iy, ico)
    tx = pad_l + ico + gap
    ty = Hc / 2 + fs * 0.35
    relief = '#000000' if pal_name == 'pink' else '#FFFFFF'
    b.append(f'<g id="{cid}-content-relief" opacity=".14" transform="translate(0 {Hc*0.018:.1f})">{ic.replace(pal["text"], relief)}'
             f'<text x="{tx:.1f}" y="{ty:.1f}" font-family="Poppins" font-weight="600" font-size="{fs:.1f}" letter-spacing="-2" fill="{relief}">{text}</text></g>')
    b.append(f'<g id="{cid}-icon">{ic}</g>')
    b.append(f'<text id="{cid}-label" x="{tx:.1f}" y="{ty:.1f}" font-family="Poppins" font-weight="600" font-size="{fs:.1f}" letter-spacing="-2" fill="{pal["text"]}">{text}</text>')
    return defs, '\n'.join(b), Wc, Hc

# ════════════════════════════════════════════════════════════════════════
# Interface demonstrativa (coordenadas da tela virtual 739 x 1600)
# ════════════════════════════════════════════════════════════════════════
VW, VH = 739, 1600
CARD = (30, 100, 679, 1006)          # cartão do mapa
MAP_OFF = (30, 100)                   # mapa 679x1006 renderizado (OpenFreeMap, estilo positron)
PINS_OFFICIAL = [(430, 360), (95, 482), (128, 706)]                 # coordenadas no mapa (ponta)
PINS_DEMO = [(262, 336, PINK), (352, 470, CYAN), (512, 452, GOLD)]
PIN3D_A = (618, 612)   # ponta de Ponta Verde (pin 3D principal)
PIN3D_B = (300, 690)   # orla da Pajuçara (pin 3D secundário)

def ui_icons():
    """Ícones de interface em traço simples."""
    I = {}
    I['search'] = lambda x, y, s, c: f'<g fill="none" stroke="{c}" stroke-width="{s*0.12:.1f}" stroke-linecap="round"><circle cx="{x+s*0.42:.1f}" cy="{y+s*0.42:.1f}" r="{s*0.3:.1f}"/><line x1="{x+s*0.64:.1f}" y1="{y+s*0.64:.1f}" x2="{x+s*0.9:.1f}" y2="{y+s*0.9:.1f}"/></g>'
    I['filter'] = lambda x, y, s, c: f'<path d="M {x+s*0.1:.1f},{y+s*0.15:.1f} L {x+s*0.9:.1f},{y+s*0.15:.1f} L {x+s*0.58:.1f},{y+s*0.52:.1f} L {x+s*0.58:.1f},{y+s*0.85:.1f} L {x+s*0.42:.1f},{y+s*0.75:.1f} L {x+s*0.42:.1f},{y+s*0.52:.1f} Z" fill="none" stroke="{c}" stroke-width="{s*0.08:.1f}" stroke-linejoin="round"/>'
    I['cal'] = lambda x, y, s, c: f'<g fill="none" stroke="{c}" stroke-width="{s*0.08:.1f}" stroke-linecap="round"><rect x="{x+s*0.1:.1f}" y="{y+s*0.18:.1f}" width="{s*0.8:.1f}" height="{s*0.72:.1f}" rx="{s*0.12:.1f}"/><line x1="{x+s*0.1:.1f}" y1="{y+s*0.42:.1f}" x2="{x+s*0.9:.1f}" y2="{y+s*0.42:.1f}"/><line x1="{x+s*0.32:.1f}" y1="{y+s*0.08:.1f}" x2="{x+s*0.32:.1f}" y2="{y+s*0.26:.1f}"/><line x1="{x+s*0.68:.1f}" y1="{y+s*0.08:.1f}" x2="{x+s*0.68:.1f}" y2="{y+s*0.26:.1f}"/></g>'
    I['loc'] = lambda x, y, s, c: f'<g fill="none" stroke="{c}" stroke-width="{s*0.09:.1f}"><path d="{pin_d(s*0.3, x+s/2, y+s*0.92)}"/><circle cx="{x+s/2:.1f}" cy="{y+s*0.92-0.48*s:.1f}" r="{s*0.1:.1f}"/></g>'
    I['crosshair'] = lambda x, y, s, c: f'<g fill="none" stroke="{c}" stroke-width="{s*0.08:.1f}" stroke-linecap="round"><circle cx="{x+s/2:.1f}" cy="{y+s/2:.1f}" r="{s*0.3:.1f}"/><line x1="{x+s/2:.1f}" y1="{y+s*0.06:.1f}" x2="{x+s/2:.1f}" y2="{y+s*0.24:.1f}"/><line x1="{x+s/2:.1f}" y1="{y+s*0.76:.1f}" x2="{x+s/2:.1f}" y2="{y+s*0.94:.1f}"/><line x1="{x+s*0.06:.1f}" y1="{y+s/2:.1f}" x2="{x+s*0.24:.1f}" y2="{y+s/2:.1f}"/><line x1="{x+s*0.76:.1f}" y1="{y+s/2:.1f}" x2="{x+s*0.94:.1f}" y2="{y+s/2:.1f}"/></g>'
    I['plus'] = lambda x, y, s, c: f'<g stroke="{c}" stroke-width="{s*0.09:.1f}" stroke-linecap="round"><line x1="{x+s/2:.1f}" y1="{y+s*0.2:.1f}" x2="{x+s/2:.1f}" y2="{y+s*0.8:.1f}"/><line x1="{x+s*0.2:.1f}" y1="{y+s/2:.1f}" x2="{x+s*0.8:.1f}" y2="{y+s/2:.1f}"/></g>'
    I['down'] = lambda x, y, s, c: f'<g fill="none" stroke="{c}" stroke-width="{s*0.09:.1f}" stroke-linecap="round" stroke-linejoin="round"><line x1="{x+s/2:.1f}" y1="{y+s*0.2:.1f}" x2="{x+s/2:.1f}" y2="{y+s*0.8:.1f}"/><polyline points="{x+s*0.25:.1f},{y+s*0.55:.1f} {x+s/2:.1f},{y+s*0.8:.1f} {x+s*0.75:.1f},{y+s*0.55:.1f}"/></g>'
    I['home'] = lambda x, y, s, c: f'<path d="M {x+s*0.12:.1f},{y+s*0.48:.1f} L {x+s/2:.1f},{y+s*0.12:.1f} L {x+s*0.88:.1f},{y+s*0.48:.1f} L {x+s*0.78:.1f},{y+s*0.48:.1f} L {x+s*0.78:.1f},{y+s*0.88:.1f} L {x+s*0.6:.1f},{y+s*0.88:.1f} L {x+s*0.6:.1f},{y+s*0.64:.1f} L {x+s*0.4:.1f},{y+s*0.64:.1f} L {x+s*0.4:.1f},{y+s*0.88:.1f} L {x+s*0.22:.1f},{y+s*0.88:.1f} L {x+s*0.22:.1f},{y+s*0.48:.1f} Z" fill="{c}" stroke="{c}" stroke-width="{s*0.04:.1f}" stroke-linejoin="round"/>'
    I['people'] = lambda x, y, s, c: f'<g fill="{c}"><circle cx="{x+s*0.36:.1f}" cy="{y+s*0.32:.1f}" r="{s*0.15:.1f}"/><circle cx="{x+s*0.68:.1f}" cy="{y+s*0.36:.1f}" r="{s*0.12:.1f}"/><path d="M {x+s*0.08:.1f},{y+s*0.84:.1f} C {x+s*0.1:.1f},{y+s*0.56:.1f} {x+s*0.62:.1f},{y+s*0.56:.1f} {x+s*0.64:.1f},{y+s*0.84:.1f} Z"/><path d="M {x+s*0.6:.1f},{y+s*0.58:.1f} C {x+s*0.78:.1f},{y+s*0.52:.1f} {x+s*0.94:.1f},{y+s*0.62:.1f} {x+s*0.94:.1f},{y+s*0.8:.1f} L {x+s*0.7:.1f},{y+s*0.8:.1f} Z"/></g>'
    I['bag'] = lambda x, y, s, c: f'<g><path d="M {x+s*0.16:.1f},{y+s*0.34:.1f} L {x+s*0.84:.1f},{y+s*0.34:.1f} L {x+s*0.8:.1f},{y+s*0.9:.1f} L {x+s*0.2:.1f},{y+s*0.9:.1f} Z" fill="{c}" stroke="{c}" stroke-width="{s*0.06:.1f}" stroke-linejoin="round"/><path d="M {x+s*0.34:.1f},{y+s*0.36:.1f} C {x+s*0.34:.1f},{y+s*0.08:.1f} {x+s*0.66:.1f},{y+s*0.08:.1f} {x+s*0.66:.1f},{y+s*0.36:.1f}" fill="none" stroke="{c}" stroke-width="{s*0.08:.1f}"/></g>'
    I['person'] = lambda x, y, s, c: f'<g fill="{c}"><circle cx="{x+s/2:.1f}" cy="{y+s*0.3:.1f}" r="{s*0.18:.1f}"/><path d="M {x+s*0.16:.1f},{y+s*0.9:.1f} C {x+s*0.18:.1f},{y+s*0.54:.1f} {x+s*0.82:.1f},{y+s*0.54:.1f} {x+s*0.84:.1f},{y+s*0.9:.1f} Z"/></g>'
    I['note'] = lambda x, y, s, c: f'<g fill="{c}"><path d="M {x+s*0.38:.1f},{y+s*0.2:.1f} L {x+s*0.82:.1f},{y+s*0.1:.1f} L {x+s*0.82:.1f},{y+s*0.68:.1f} L {x+s*0.74:.1f},{y+s*0.68:.1f} L {x+s*0.74:.1f},{y+s*0.28:.1f} L {x+s*0.46:.1f},{y+s*0.34:.1f} L {x+s*0.46:.1f},{y+s*0.76:.1f} L {x+s*0.38:.1f},{y+s*0.76:.1f} Z"/><ellipse cx="{x+s*0.3:.1f}" cy="{y+s*0.78:.1f}" rx="{s*0.13:.1f}" ry="{s*0.1:.1f}"/><ellipse cx="{x+s*0.66:.1f}" cy="{y+s*0.7:.1f}" rx="{s*0.13:.1f}" ry="{s*0.1:.1f}"/></g>'
    return I
UI = ui_icons()

def screen_ui(p='ui'):
    """Retorna (defs, conteúdo) da interface demonstrativa em 739x1600."""
    cx, cy, cw, ch = CARD
    defs = f'''<clipPath id="{p}-card-clip"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="30"/></clipPath>
<linearGradient id="{p}-header-grad" gradientUnits="userSpaceOnUse" x1="0" y1="{cy}" x2="0" y2="{cy+255}">
  <stop offset="0" stop-color="#1C3E52" stop-opacity=".78"/><stop offset="1" stop-color="#1C3E52" stop-opacity=".66"/></linearGradient>
<linearGradient id="{p}-header-fade" gradientUnits="userSpaceOnUse" x1="0" y1="{cy+255}" x2="0" y2="{cy+285}">
  <stop offset="0" stop-color="#1C3E52" stop-opacity=".18"/><stop offset="1" stop-color="#1C3E52" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}-thumb-music" gradientUnits="userSpaceOnUse" x1="0" y1="1230" x2="150" y2="1380">
  <stop offset="0" stop-color="#FF8DB0"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="#C93D6B"/></linearGradient>
<clipPath id="{p}-thumb1"><rect x="52" y="1232" width="146" height="146" rx="18"/></clipPath>
<clipPath id="{p}-thumb2"><rect x="52" y="1452" width="146" height="146" rx="18"/></clipPath>'''
    o = []; a = o.append
    a(f'<rect id="{p}-background" width="{VW}" height="{VH}" fill="#F4F6FA"/>')
    # status bar
    a(f'<g id="{p}-status-bar"><text x="68" y="62" font-family="Inter" font-weight="600" font-size="29" fill="#0F1A22">9:41</text>'
      f'<g fill="#0F1A22"><rect x="583" y="50" width="6" height="10" rx="1.5"/><rect x="592" y="46" width="6" height="14" rx="1.5"/><rect x="601" y="42" width="6" height="18" rx="1.5"/><rect x="610" y="38" width="6" height="22" rx="1.5"/></g>'
      f'<path d="M 625,46 C 636,35 652,35 663,46 M 631,52 C 638,45 650,45 657,52" fill="none" stroke="#0F1A22" stroke-width="4" stroke-linecap="round"/><circle cx="644" cy="58" r="3.5" fill="#0F1A22"/>'
      f'<rect x="672" y="39" width="38" height="21" rx="6" fill="none" stroke="#0F1A22" stroke-opacity=".45" stroke-width="2.5"/><rect x="675.5" y="42.5" width="27" height="14" rx="3.5" fill="#0F1A22"/><rect x="712" y="46" width="3" height="7" rx="1.5" fill="#0F1A22" fill-opacity=".45"/></g>')
    # cartão do mapa
    a(f'<g id="{p}-map-card" clip-path="url(#{p}-card-clip)">')
    a(f'<image id="{p}-map-Maceio-OpenFreeMap" x="{MAP_OFF[0]}" y="{MAP_OFF[1]}" width="679" height="1006" preserveAspectRatio="none" xlink:href="{img64(os.path.join(HERE,"map.jpg"))}"/>')
    # pins 2D
    a(f'<g id="{p}-map-pins-official">')
    for (x, y) in PINS_OFFICIAL:
        a(flat_pin(x + MAP_OFF[0], y + MAP_OFF[1], PETROL, r=18, ring=False))
    a('</g>')
    a(f'<g id="{p}-map-pins-demonstrative-colors">')
    for (x, y, c) in PINS_DEMO:
        a(flat_pin(x + MAP_OFF[0], y + MAP_OFF[1], c, r=19))
    a('</g>')
    # localização do usuário
    a(f'<g id="{p}-user-location"><circle cx="{MAP_OFF[0]+540}" cy="{MAP_OFF[1]+300}" r="30" fill="#2D8CFF" fill-opacity=".16"/><circle cx="{MAP_OFF[0]+540}" cy="{MAP_OFF[1]+300}" r="14" fill="#2D8CFF" stroke="#FFFFFF" stroke-width="5"/></g>')
    # cabeçalho translúcido
    a(f'<g id="{p}-header">')
    a(f'<rect x="{cx}" y="{cy}" width="{cw}" height="255" fill="url(#{p}-header-grad)"/>')
    a(f'<rect x="{cx}" y="{cy+255}" width="{cw}" height="30" fill="url(#{p}-header-fade)"/>')
    s = 0.172
    a(f'<path id="{p}-logo-tneve" d="{WM_D}" fill="#FFFFFF" fill-rule="evenodd" transform="translate(62 116) scale({s})"/>')
    a(f'<rect x="58" y="176" width="623" height="56" rx="28" fill="#FFFFFF" fill-opacity=".2" stroke="#FFFFFF" stroke-opacity=".5" stroke-width="2"/>')
    a(UI['search'](76, 189, 30, '#FFFFFF'))
    a(f'<text x="118" y="213" font-family="Inter" font-weight="500" font-size="21" fill="#FFFFFF" fill-opacity=".85">Busque eventos, tags ou negócios</text>')
    a(UI['filter'](586, 188, 32, '#FFFFFF')); a(UI['cal'](628, 188, 32, '#FFFFFF'))
    seg = [('Antes', False), ('Agora', False), ('Depois', True)]
    sx = 369 - (3 * 112 + 2 * 12) / 2
    for i, (t, on) in enumerate(seg):
        x = sx + i * 124
        if on:
            a(f'<rect x="{x:.0f}" y="246" width="112" height="44" rx="14" fill="{GOLD}"/>')
            a(f'<text x="{x+56:.0f}" y="275" text-anchor="middle" font-family="Inter" font-weight="700" font-size="21" fill="{PETROL}">{t}</text>')
        else:
            a(f'<rect x="{x:.0f}" y="246" width="112" height="44" rx="14" fill="#FFFFFF" fill-opacity=".1" stroke="#FFFFFF" stroke-opacity=".65" stroke-width="2"/>')
            a(f'<text x="{x+56:.0f}" y="275" text-anchor="middle" font-family="Inter" font-weight="700" font-size="21" fill="#FFFFFF">{t}</text>')
    for t, x in [('Hoje', 236), ('Amanhã', 330), ('Final de semana', 486)]:
        a(f'<text x="{x}" y="331" text-anchor="middle" font-family="Inter" font-weight="600" font-size="21" fill="#FFFFFF">{t}</text>')
    a('</g>')
    # controles do mapa
    a(f'<g id="{p}-map-controls">')
    for i, ic in enumerate(['crosshair', 'plus']):
        y = 830 + i * 98
        a(f'<rect x="618" y="{y}" width="78" height="78" rx="16" fill="{PETROL}" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="2"/>')
        a(UI[ic](632, y + 14, 50, '#FFFFFF'))
    a('</g>')
    # atribuição do fornecedor do mapa
    a(f'<g id="{p}-map-attribution"><rect x="{cx}" y="{cy+ch-38}" width="{cw}" height="38" fill="#FFFFFF" fill-opacity=".86"/>'
      f'<text x="{cx+16}" y="{cy+ch-13}" font-family="Inter" font-weight="600" font-size="15.5" fill="#2C6E8E">© OpenFreeMap  © OpenMapTiles  © OpenStreetMap contributors</text></g>')
    a('</g>')
    a(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="30" fill="none" stroke="#DCE3EA" stroke-width="2"/>')
    # lista
    a(f'<g id="{p}-list">')
    a(f'<text x="36" y="1168" font-family="Poppins" font-weight="700" font-size="35" letter-spacing="-0.5" fill="{PETROL}">Eventos visíveis no mapa</text>')
    a(f'<text x="36" y="1200" font-family="Inter" font-weight="700" font-size="21" fill="#5C8EAD">6 encontrados</text>')
    a(f'<rect x="632" y="1130" width="72" height="64" rx="14" fill="{PETROL}"/>'); a(UI['down'](646, 1140, 44, '#FFFFFF'))
    def card(y, thumb, title, place, when, tclip):
        c = [f'<rect x="34" y="{y}" width="671" height="182" rx="22" fill="#FFFFFF" stroke="#E2E8EF" stroke-width="2"/>']
        c.append(f'<g clip-path="url(#{tclip})">{thumb}</g>')
        c.append(f'<text x="222" y="{y+50}" font-family="Poppins" font-weight="700" font-size="28" letter-spacing="-0.3" fill="{PETROL}">{title}</text>')
        c.append(f'<text x="222" y="{y+88}" font-family="Inter" font-weight="700" font-size="21" fill="{PETROL}">Ver evento  ›</text>')
        c.append(UI['loc'](219, y + 104, 26, '#6E8FA8'))
        c.append(f'<text x="254" y="{y+125}" font-family="Inter" font-weight="600" font-size="21" fill="#6E8FA8">{place}</text>')
        c.append(UI['cal'](220, y + 140, 24, PETROL))
        c.append(f'<text x="254" y="{y+160}" font-family="Inter" font-weight="700" font-size="21" fill="{PETROL}">{when}</text>')
        c.append(f'<g transform="translate(632 {y+30})" fill="none" stroke="{PINK}" stroke-width="3.2" stroke-linejoin="round"><path d="M 20,34 C 4,22 0,14 0,9 C 0,3 5,-1 10,-1 C 14,-1 18,2 20,6 C 22,2 26,-1 30,-1 C 35,-1 40,3 40,9 C 40,14 36,22 20,34 Z"/></g>')
        return '\n'.join(c)
    t1 = f'<rect x="52" y="1232" width="146" height="146" fill="url(#{p}-thumb-music)"/>' + UI['note'](80, 1258, 92, '#FFFFFF')
    a(card(1214, t1, 'Música ao vivo na orla', 'Ponta Verde', 'Hoje à noite', f'{p}-thumb1'))
    t2 = f'<image x="40" y="1446" width="180" height="152" preserveAspectRatio="xMidYMid slice" xlink:href="{img64(os.path.join(HERE,"thumb_food.jpg"))}"/>'
    a(card(1434, t2, 'Feira gastronômica', 'Pajuçara', 'Fim de semana', f'{p}-thumb2'))
    a('</g>')
    # barra de navegação
    a(f'<g id="{p}-tab-bar"><rect x="22" y="1404" width="695" height="122" rx="61" fill="{PETROL}"/>')
    tabs = [('search', 'Buscar'), ('people', 'Postagens'), ('home', 'Home'), ('bag', 'Compras'), ('person', 'Perfil')]
    for i, (ic, lb) in enumerate(tabs):
        x = 92 + i * 139
        if ic == 'home':
            a(f'<circle cx="{x}" cy="1453" r="40" fill="#FFFFFF" fill-opacity=".14"/>')
        a(UI[ic](x - 21, 1426, 42, '#FFFFFF'))
        a(f'<text x="{x}" y="1500" text-anchor="middle" font-family="Inter" font-weight="700" font-size="19" fill="#FFFFFF">{lb}</text>')
    a('</g>')
    a(f'<rect id="{p}-home-indicator" x="282" y="1568" width="175" height="9" rx="4.5" fill="#0F1A22"/>')
    return defs, '\n'.join(o)

# ════════════════════════════════════════════════════════════════════════
# Celular (mesma construção da V1, com a nova tela)
# ════════════════════════════════════════════════════════════════════════
PW, PH, PR = 1180, 2450, 186
SCR_IN = 46
SW_, SH_ = PW - 2 * SCR_IN, PH - 2 * SCR_IN
K = SW_ / VW

def phone_defs():
    return f'''<linearGradient id="phone-side" gradientUnits="userSpaceOnUse" x1="-590" y1="-1225" x2="620" y2="1255">
  <stop offset="0" stop-color="#6F7880"/><stop offset=".35" stop-color="#3B4249"/><stop offset=".62" stop-color="#5A636B"/><stop offset=".8" stop-color="#2A3036"/><stop offset="1" stop-color="#4C555D"/></linearGradient>
<linearGradient id="phone-frame" gradientUnits="userSpaceOnUse" x1="-590" y1="-1225" x2="590" y2="1225">
  <stop offset="0" stop-color="#F4F6F8"/><stop offset=".14" stop-color="#AEB5BC"/><stop offset=".32" stop-color="#E7EAED"/><stop offset=".55" stop-color="#858D95"/><stop offset=".78" stop-color="#CDD2D7"/><stop offset="1" stop-color="#5D656D"/></linearGradient>
<linearGradient id="frame-spec" gradientUnits="userSpaceOnUse" x1="-590" y1="-1225" x2="300" y2="200">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".95"/><stop offset=".45" stop-color="#FFFFFF" stop-opacity=".25"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<clipPath id="screen-mask"><rect x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" rx="146"/></clipPath>
<linearGradient id="glass-sheen" gradientUnits="userSpaceOnUse" x1="-544" y1="-1179" x2="544" y2="1179">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".16"/><stop offset=".3" stop-color="#FFFFFF" stop-opacity=".05"/><stop offset=".31" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<linearGradient id="glass-edge" gradientUnits="userSpaceOnUse" x1="-544" y1="-1179" x2="544" y2="1179">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".08"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".22"/></linearGradient>'''

def phone_group(transform, screen_content, ground_fx=''):
    body = f'<rect x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}"/>'
    o = [f'<g id="Smartphone" transform="{transform}">']
    o.append('<g id="08-Smartphone-shadows">')
    o.append(smooth_shadow(body, '#5B1131', 16, 300, 0, .34, (130, 165), (60, 72)))
    o.append(smooth_shadow(body, '#2E0818', 8, 40, 0, .22, (48, 58), (36, 42)))
    o.append('</g>')
    o.append('<g id="05-Smartphone-structure"><g id="Phone-thickness">')
    for k in range(24, 0, -1):
        o.append(f'<rect x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}" fill="url(#phone-side)" transform="translate({1.5*k:.1f} {1.2*k:.1f})"/>')
    o.append(f'<rect x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}" fill="none" stroke="#FFFFFF" stroke-opacity=".28" stroke-width="3" transform="translate(36 29)"/></g>')
    o.append(f'<g id="Side-buttons" fill="url(#phone-side)"><rect x="{PW/2-6}" y="-640" width="34" height="250" rx="12" transform="translate(30 24)"/>'
             f'<rect x="{-PW/2-12}" y="-820" width="24" height="120" rx="10"/><rect x="{-PW/2-12}" y="-640" width="24" height="210" rx="10"/><rect x="{-PW/2-12}" y="-390" width="24" height="210" rx="10"/></g>')
    o.append(f'<rect id="Metal-frame" x="{-PW/2}" y="{-PH/2}" width="{PW}" height="{PH}" rx="{PR}" fill="url(#phone-frame)"/>')
    o.append(f'<rect id="Frame-specular" x="{-PW/2+2}" y="{-PH/2+2}" width="{PW-4}" height="{PH-4}" rx="{PR-2}" fill="none" stroke="url(#frame-spec)" stroke-width="4"/>')
    o.append(f'<rect id="Black-bezel" x="{-PW/2+15}" y="{-PH/2+15}" width="{PW-30}" height="{PH-30}" rx="{PR-15}" fill="#07090C"/>')
    o.append(f'<rect id="Bezel-inner-line" x="{-PW/2+16}" y="{-PH/2+16}" width="{PW-32}" height="{PH-32}" rx="{PR-16}" fill="none" stroke="#2A3036" stroke-width="3"/></g>')
    o.append('<g id="06-Demo-interface" clip-path="url(#screen-mask)">')
    o.append(f'<g id="Demo-interface-739x1600" transform="translate({-SW_/2} {-SH_/2}) scale({K:.5f})">{screen_content}</g>')
    if ground_fx:
        o.append(f'<g id="3D-pins-ground-effects">{ground_fx}</g>')
    o.append('</g>')
    o.append(f'<rect id="Dynamic-island" x="-170" y="{-SH_/2+30}" width="340" height="98" rx="49" fill="#050607"/>')
    o.append(f'<circle id="Camera-lens" cx="118" cy="{-SH_/2+79}" r="20" fill="#11171F"/><circle cx="112" cy="{-SH_/2+73}" r="6" fill="#3C4E66" opacity=".8"/>')
    o.append('<g id="07-Smartphone-reflections" clip-path="url(#screen-mask)">')
    o.append(f'<rect id="Glass-sheen" x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" fill="url(#glass-sheen)"/>')
    o.append(f'<rect id="Glass-edge" x="{-SW_/2}" y="{-SH_/2}" width="{SW_}" height="{SH_}" rx="146" fill="none" stroke="url(#glass-edge)" stroke-width="5"/>')
    o.append('</g></g>')
    return '\n'.join(o)

# ════════════════════════════════════════════════════════════════════════
# Composição V2
# ════════════════════════════════════════════════════════════════════════
ML = 430
PX, PY, PROT = 4720, 1500, -9
th = math.radians(PROT)
def local_to_canvas(lx, ly):
    return (PX + lx * math.cos(th) - ly * math.sin(th), PY + lx * math.sin(th) + ly * math.cos(th))
def map_to_local(mx, my):
    vx, vy = mx + MAP_OFF[0], my + MAP_OFF[1]
    return (-SW_ / 2 + vx * K, -SH_ / 2 + vy * K)

PH_S, PH_X, PH_Y = 2.45, 4100, -120
PHOTO_CLIP = 'M 5500,0 L 9000,0 L 9000,3000 L 4850,3000 C 4760,2500 4740,1750 4860,1180 C 4980,620 5200,210 5500,0 Z'
RIBBON = 'M 5290,0 C 5000,205 4785,610 4675,1165 C 4555,1745 4575,2500 4665,3000 L 4850,3000 C 4760,2500 4740,1750 4860,1180 C 4980,620 5200,210 5500,0 Z'

HL_SIZE, HL_LS = 390, -8
HL = [('Descubra o que', PETROL, 960), ('acontece', PETROL, 1342), ('perto de você.', WHITE, 1724)]

def build():
    hl_w = [text_w(t, POP(600), HL_SIZE, HL_LS) for t, _, _ in HL]
    D = []; P = []; a = P.append
    # ---------- defs globais ----------
    D.append(f'''<radialGradient id="bg-pink-light" gradientUnits="userSpaceOnUse" cx="1500" cy="800" r="4600">
  <stop offset="0" stop-color="#F86C97"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="#EA4A7D"/></radialGradient>
<radialGradient id="phone-halo" gradientUnits="userSpaceOnUse" cx="{PX}" cy="{PY}" r="1650">
  <stop offset="0" stop-color="#FFB3CA" stop-opacity=".55"/><stop offset=".55" stop-color="#FF9DBC" stop-opacity=".18"/><stop offset="1" stop-color="#FF9DBC" stop-opacity="0"/></radialGradient>
<linearGradient id="rose-band" gradientUnits="userSpaceOnUse" x1="0" y1="2300" x2="4600" y2="2800">
  <stop offset="0" stop-color="#FA8FB0"/><stop offset="1" stop-color="#F77BA0"/></linearGradient>
<linearGradient id="cyan-flow" gradientUnits="userSpaceOnUse" x1="0" y1="2500" x2="5400" y2="200">
  <stop offset="0" stop-color="#2CC3D9"/><stop offset=".6" stop-color="{CYAN}"/><stop offset="1" stop-color="#3ACBE0"/></linearGradient>
<clipPath id="photo-mask"><path d="{PHOTO_CLIP}"/></clipPath>
<clipPath id="appicon-mask"><rect x="0" y="0" width="270" height="270" rx="63"/></clipPath>
<clipPath id="qr-mask"><rect x="0" y="0" width="630" height="630" rx="52"/></clipPath>
<linearGradient id="underline-grad" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{YELLOW}"/><stop offset="1" stop-color="#FFD27A"/></linearGradient>''')
    D.append(phone_defs())
    ui_defs, ui_body = screen_ui('ui')
    D.append(ui_defs)

    # ---------- 01 Background ----------
    a('<g id="01-Background">')
    a(f'<rect id="Background-pink" width="{W}" height="{H}" fill="url(#bg-pink-light)"/>')
    a(f'<circle id="Phone-halo" cx="{PX}" cy="{PY}" r="1650" fill="url(#phone-halo)"/>')
    a('</g>')

    # ---------- 02 Organic shapes ----------
    a('<g id="02-Organic-shapes">')
    a('<path id="Rose-band" fill="url(#rose-band)" d="M 0,2330 C 820,2250 1640,2560 2480,2650 C 3330,2740 4020,2610 4640,2240 L 4700,3000 L 0,3000 Z"/>')
    a('<path id="Rose-band-highlight" fill="#FFFFFF" fill-opacity=".10" d="M 0,2330 C 820,2250 1640,2560 2480,2650 C 3330,2740 4020,2610 4640,2240 L 4648,2290 C 4030,2660 3330,2790 2470,2700 C 1640,2610 820,2300 0,2380 Z"/>')
    a(f'<path id="Cyan-flow-bottom" fill="url(#cyan-flow)" d="M 0,2560 C 760,2500 1500,2770 2380,2840 C 3220,2905 3960,2840 4600,2520 C 4630,2690 4650,2850 4665,3000 L 0,3000 Z"/>')
    a(f'<path id="Cyan-ribbon-photo-edge" fill="url(#cyan-flow)" d="{RIBBON}"/>')
    a(f'<path id="Yellow-corner-accent" fill="{YELLOW}" d="M 8280,0 L 9000,0 L 9000,560 C 8840,330 8590,120 8280,0 Z"/>')
    a('</g>')

    # ---------- 03/04 Photography ----------
    a('<g id="03-Lifestyle-photography" clip-path="url(#photo-mask)">')
    a(f'<image id="Photo-Krea-2000x1328" x="{PH_X}" y="{PH_Y}" width="{2000*PH_S:.1f}" height="{1328*PH_S:.1f}" preserveAspectRatio="xMidYMid slice" xlink:href="{img64(os.path.join(HERE,"photo.jpg"))}"/>')
    a('</g>')
    a(f'<g id="04-Photography-mask" opacity="0"><path id="Photo-mask-shape" d="{PHOTO_CLIP}" fill="none" stroke="#000"/></g>')
    # canto amarelo por cima da foto
    a(f'<path id="Yellow-corner-accent-front" fill="{YELLOW}" d="M 8280,0 L 9000,0 L 9000,560 C 8840,330 8590,120 8280,0 Z"/>')

    # ---------- 3D pins: elementos de chão (no plano da tela, dentro do celular) ----------
    pinA_r, pinB_r = 175, 112
    ground = []
    for pid, (mx, my), r, pal in [('Pin3D-A', PIN3D_A, pinA_r, 'petrol'), ('Pin3D-B', PIN3D_B, pinB_r, 'pink')]:
        lx, ly = map_to_local(mx, my)
        ground.append(f'<g id="{pid}-ground" transform="translate({lx:.1f} {ly:.1f})">{pin_ground(pid, r, pal)}</g>')

    # ---------- 05–08 Smartphone ----------
    a(phone_group(f'translate({PX} {PY}) rotate({PROT})', ui_body, '\n'.join(ground)))

    # ---------- 3D pins (corpo, fora do clip da tela) ----------
    a('<g id="20-3D-pins">')
    for pid, (mx, my), r, pal, tilt in [('Pin3D-B', PIN3D_B, pinB_r, 'pink', 6), ('Pin3D-A', PIN3D_A, pinA_r, 'petrol', 9)]:
        lx, ly = map_to_local(mx, my)
        cx, cy = local_to_canvas(lx, ly)
        dd, body = pin3d(pid, r, pal); D.append(dd)
        a(f'<g id="{pid}-{pal}" transform="translate({cx:.1f} {cy:.1f}) rotate({tilt}) scale(.96 1)">{body}</g>')
    a('</g>')

    # ---------- 10 Gastronomy icon (SVG original) ----------
    gastro_inner = load_icon(UP + '95de5139-icone-gastronomia.svg', 'gas-')
    gx, gy, gs = 5600, 2250, 0.76
    a(f'<g id="10-Gastronomy-3D-icon" transform="translate({gx} {gy}) rotate(6) scale({gs}) translate(-512 -512)">')
    a('<g id="10-Gastronomy-cast-shadow" transform="translate(512 512) scale(1.36) translate(-349 -368)">'
      + smooth_shadow(f'<path d="{GASTRO_BODY}"/>', '#2A1405', 14, 130, 0, .40, (52, 84), (20, 30)) + '</g>')
    a(f'<g id="10-Gastronomy-original-svg">{gastro_inner}</g></g>')

    # ---------- 21 Capsules ----------
    a('<g id="21-3D-capsules">')
    cd, cb, cw, ch = capsule3d('Capsule-Eventos', 'Eventos', 'pink', lambda x, y, s: calendar_icon(x, y, s, WHITE))
    D.append(cd)
    a(f'<g id="Capsule-Eventos-pink" transform="translate(5300 500) rotate(-9) skewX(-10)">{cb}</g>')
    cd, cb, cw2, ch2 = capsule3d('Capsule-Lugares', 'Lugares', 'yellow', lambda x, y, s: pin_icon(x, y, s, PETROL, YELLOW))
    D.append(cd)
    a(f'<g id="Capsule-Lugares-yellow" transform="translate(3440 2070) rotate(-9) skewX(-10)">{cb}</g>')
    a('</g>')

    # ---------- 12 Logo ----------
    a(f'<g id="12-Official-logo" transform="translate({ML} 232)">')
    a(smooth_shadow('<rect x="8" y="8" width="254" height="254" rx="58"/>', '#8E1D45', 10, 56, 0, .28, (10, 28), (4, 10)))
    a(f'<g id="App-icon-official" clip-path="url(#appicon-mask)"><image width="270" height="270" xlink:href="{img64(os.path.join(HERE,"appicon.jpg"))}"/></g>')
    a('<rect width="270" height="270" rx="63" fill="none" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="3"/>')
    a(f'<text id="Wordmark-tneve" x="330" y="200" font-family="Poppins" font-weight="600" font-size="212" letter-spacing="-6" fill="{WHITE}">tneve</text>')
    a('</g>')

    # ---------- 11 Graphic accents (sublinhado por trás da headline) ----------
    l3w = hl_w[2]
    u0, u1, uy = ML + 20, ML - 16 + l3w - 10, 1800
    def brush(x0, y0, x1, y1, wmid, wend, bow):
        n = 28; top = []; bot = []
        for i in range(n + 1):
            t = i / n
            x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t - bow * 4 * t * (1 - t)
            w = wend + (wmid - wend) * math.sin(math.pi * t) ** 0.55
            top.append((x, y - w / 2)); bot.append((x, y + w / 2))
        return 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in top + bot[::-1]) + ' Z'
    a('<g id="11-Graphic-accents">')
    a(f'<path id="Underline-brush" fill="url(#underline-grad)" d="{brush(u0, uy+26, u1, uy-20, 74, 20, 22)}"/>')
    sx, sy = ML - 16 + hl_w[0] + 30, 712
    a(f'<g id="Sparkle" stroke="{YELLOW}" stroke-width="38" stroke-linecap="round" fill="none">')
    for ang, r0, r1 in [(-80, 100, 255), (-43, 110, 300), (-7, 100, 240)]:
        ra = math.radians(ang)
        a(f'<line x1="{sx + r0*math.cos(ra):.0f}" y1="{sy + r0*math.sin(ra):.0f}" x2="{sx + r1*math.cos(ra):.0f}" y2="{sy + r1*math.sin(ra):.0f}"/>')
    a('</g></g>')

    # ---------- 13 Headline ----------
    a('<g id="13-Headline">')
    for i, (t, c, y) in enumerate(HL):
        a(f'<text id="Headline-line-{i+1}" x="{ML-16}" y="{y}" font-family="Poppins" font-weight="600" font-size="{HL_SIZE}" letter-spacing="{HL_LS}" fill="{c}">{t}</text>')
    a('</g>')

    # ---------- 14 Supporting text ----------
    a(f'<g id="14-Supporting-text"><text id="Supporting-copy" x="{ML}" y="1972" font-family="Inter" font-weight="500" font-size="124" letter-spacing="-2" fill="{WHITE}">Encontre seu próximo rolê, lugar ou experiência.</text></g>')

    # ---------- 15–19 Download block ----------
    BX, BY, BH, QS = ML, 2090, 690, 630
    COLX = BX + 30 + QS + 92
    BAD_H = 160; AS_W = 480; GP_W = BAD_H * GP_RATIO
    BW = (COLX + AS_W + 36 + GP_W + 78) - BX
    a('<g id="15-Download-block">')
    a(smooth_shadow(f'<rect x="{BX+24}" y="{BY+24}" width="{BW-48:.0f}" height="{BH-48}" rx="70"/>', '#7E1239', 14, 150, 8, .20, (0, 64), (0, 22)))
    a(f'<rect id="Download-card" x="{BX}" y="{BY}" width="{BW:.0f}" height="{BH}" rx="80" fill="{WHITE}"/>')
    a(f'<line id="Divider" x1="{COLX-46}" y1="{BY+90}" x2="{COLX-46}" y2="{BY+BH-90}" stroke="{PETROL}" stroke-opacity=".14" stroke-width="5" stroke-linecap="round"/>')
    a(f'<text id="CTA-line-1" x="{COLX}" y="{BY+168}" font-family="Poppins" font-weight="600" font-size="124" letter-spacing="-3" fill="{PETROL}">Aponte a câmera</text>')
    a(f'<text id="CTA-line-2" x="{COLX}" y="{BY+310}" font-family="Poppins" font-weight="600" font-size="124" letter-spacing="-3" fill="{PETROL}">e baixe o app</text>')
    a('</g>')
    a(f'<g id="16-QR-code" transform="translate({BX+30} {BY+30})"><g clip-path="url(#qr-mask)"><image id="QR-original-destino-tneve-com-br" width="{QS}" height="{QS}" xlink:href="{img64(os.path.join(HERE,"qr.png"))}"/></g></g>')
    by = BY + 372
    a(f'''<g id="17-App-Store-badge-PLACEHOLDER" data-placeholder="true">
<desc>PENDENTE — inserir badge oficial Apple "Baixar na App Store" (pt-BR, preto). Altura 160 un.; largura conforme arquivo oficial.</desc>
<rect x="{COLX}" y="{by}" width="{AS_W}" height="{BAD_H}" rx="28" fill="#F3F5F8" stroke="{PETROL}" stroke-opacity=".45" stroke-width="4" stroke-dasharray="18 12"/>
<text x="{COLX+AS_W/2}" y="{by+72}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="40" fill="{PETROL}" fill-opacity=".75">App Store</text>
<text x="{COLX+AS_W/2}" y="{by+118}" text-anchor="middle" font-family="Inter" font-weight="500" font-size="28" fill="{PETROL}" fill-opacity=".55">badge oficial pendente</text></g>''')
    a(f'<g id="18-Google-Play-badge-official"><image id="Google-Play-badge-pt-BR-official" x="{COLX+AS_W+36:.1f}" y="{by}" width="{GP_W:.1f}" height="{BAD_H}" xlink:href="{GP_URI}"/></g>')
    # 19 site + Instagram (rodapé do bloco)
    fy = BY + BH - 62
    gx0 = COLX
    a(f'<g id="19-Website" fill="none" stroke="{PETROL}" stroke-opacity=".7" stroke-width="6"><circle cx="{gx0+26}" cy="{fy-20}" r="25"/><ellipse cx="{gx0+26}" cy="{fy-20}" rx="11" ry="25"/><line x1="{gx0+1}" y1="{fy-20}" x2="{gx0+51}" y2="{fy-20}"/></g>')
    a(f'<text id="Website-url" x="{gx0+70}" y="{fy}" font-family="Inter" font-weight="600" font-size="58" letter-spacing="-1" fill="{PETROL}" fill-opacity=".85">tneve.app</text>')
    ix0 = gx0 + 70 + text_w('tneve.app', INTER_SB, 58, -1) + 80
    a(f'<g id="22-Instagram"><g fill="none" stroke="{PETROL}" stroke-opacity=".7" stroke-width="6"><rect x="{ix0+2:.0f}" y="{fy-44}" width="48" height="48" rx="14"/><circle cx="{ix0+26:.0f}" cy="{fy-20}" r="11"/></g>'
      f'<circle cx="{ix0+40:.0f}" cy="{fy-34}" r="3.6" fill="{PETROL}" fill-opacity=".7"/>'
      f'<text id="Instagram-handle" x="{ix0+70:.0f}" y="{fy}" font-family="Inter" font-weight="600" font-size="58" letter-spacing="-1" fill="{PETROL}" fill-opacity=".85">@tneve.app</text></g>')

    # ---------- 23 Nota ----------
    a(f'<g id="23-Legal-note"><text x="{BX+BW+90:.0f}" y="{BY+BH-8}" font-family="Inter" font-weight="500" font-size="46" fill="#FFFFFF" fill-opacity=".85">Interface ilustrativa.</text></g>')

    head = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            '<title>TNEVE — Outdoor 9x3 m — Versão rosa V2</title>\n'
            '<desc>Prancheta 9000x3000 un. (1 un. = 1 mm no outdoor). SVG híbrido: vetores e textos editáveis (Poppins, Inter); fotografia, mapa, ícone do app, QR code e badge Google Play como imagens incorporadas.</desc>\n')
    return head + '<defs>\n' + '\n'.join(D) + '\n</defs>\n' + '\n'.join(P) + '\n</svg>', locals()

def standalone_ui():
    d, body = screen_ui('ui')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{VW}" height="{VH}" viewBox="0 0 {VW} {VH}">'
            '<title>TNEVE — Interface demonstrativa (ilustrativa)</title>'
            '<desc>Baseada na estrutura real do app TNEVE. Mapa real de Maceió © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors. Eventos fictícios e atemporais; pins coloridos são recurso gráfico demonstrativo.</desc>'
            f'<defs>{d}</defs>{body}</svg>')

def standalone_mockup():
    d, body = screen_ui('ui')
    ground = []
    for pid, (mx, my), r, pal in [('Pin3D-A', PIN3D_A, 175, 'petrol'), ('Pin3D-B', PIN3D_B, 112, 'pink')]:
        lx, ly = map_to_local(mx, my)
        ground.append(f'<g transform="translate({lx:.1f} {ly:.1f})">{pin_ground(pid, r, pal)}</g>')
    defs = [phone_defs(), d]
    pins = []
    for pid, (mx, my), r, pal, tilt in [('Pin3D-B', PIN3D_B, 112, 'pink', 6), ('Pin3D-A', PIN3D_A, 175, 'petrol', 9)]:
        lx, ly = map_to_local(mx, my)
        dd, b = pin3d(pid, r, pal); defs.append(dd)
        pins.append(f'<g id="{pid}" transform="translate({lx+950:.1f} {ly+1550:.1f}) rotate({tilt}) scale(.96 1)">{b}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1900" height="3100" viewBox="0 0 1900 3100">'
            '<title>TNEVE — Mockup smartphone V2</title><desc>Aparelho com a interface demonstrativa e os pins 3D. Para trocar a tela, substitua o grupo Demo-interface-739x1600.</desc>'
            f'<defs>{"".join(defs)}</defs>{phone_group("translate(950 1550)", body, "".join(ground))}{"".join(pins)}</svg>')

def standalone_pin(pal, r):
    dd, b = pin3d(f'Pin3D-{pal}', r, pal)
    g = pin_ground(f'Pin3D-{pal}', r, pal)
    Wd = int(r * 7.0); Hd = int(r * 3.7)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}"><title>TNEVE — Pin 3D ({pal})</title>'
            f'<defs>{dd}</defs><g transform="translate({Wd*0.36:.0f} {Hd-r*0.8:.0f})"><g id="ground">{g}</g><g id="pin" transform="rotate(8)">{b}</g></g></svg>')

def standalone_capsule(cid, text, pal, icon):
    cd, cb, cw, ch = capsule3d(cid, text, pal, icon)
    Wd, Hd = int(cw + 260), int(ch + 360)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}"><title>TNEVE — Cápsula 3D "{text}"</title>'
            f'<defs>{cd}</defs><g transform="translate(90 {Hd/2 + 30:.0f}) rotate(-9) skewX(-10) translate(0 {-ch/2:.0f})">{cb}</g></svg>')

if __name__ == '__main__':
    out = sys.argv[1]
    svg, L = build()
    open(out, 'w', encoding='utf-8').write(svg)
    print('ok', out, os.path.getsize(out))
