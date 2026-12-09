"""Celular plano (vista frontal) com a interface demonstrativa aprovada e o cartão do mapa vazado (janela)."""
import sys, os, re, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'build'))
import build_v2 as V
from scene import *
UI_USER = (300, 760)
UI_PIN3D = (560, 700)
UI_PINS = [(560, 700, V.CYAN, 19, True), (210, 480, V.PINK, 19, True), (380, 640, V.GOLD, 19, True), (110, 700, V.PETROL, 18, False), (640, 440, V.PETROL, 18, False)]
S2 = 2                                  # supersample do aparelho plano
F = SCREEN_PX[2] / 739.0                # px do corpo por unidade da tela virtual

def ui_svg(pins_xy, user=None):
    defs, body = V.screen_ui('ui')
    body = re.sub(r'<image id="ui-map-Maceio-OpenFreeMap"[^>]*/>', '', body)
    body = re.sub(r'<g id="ui-map-pins-official">.*?</g>', '<g id="ui-map-pins-official"></g>', body, flags=re.S)
    body = re.sub(r'<g id="ui-map-pins-demonstrative-colors">.*?</g>', '<g id="ui-map-pins-demonstrative-colors"></g>', body, flags=re.S)
    body = re.sub(r'<g id="ui-user-location">.*?</g>', '', body, flags=re.S)
    cx, cy, cw, ch = V.CARD
    hole = (f'<path id="ui-background" fill-rule="evenodd" fill="#F4F6FA" d="M0,0 H739 V1600 H0 Z '
            f'M{cx+30},{cy} H{cx+cw-30} A30,30 0 0 1 {cx+cw},{cy+30} V{cy+ch-30} A30,30 0 0 1 {cx+cw-30},{cy+ch} '
            f'H{cx+30} A30,30 0 0 1 {cx},{cy+ch-30} V{cy+30} A30,30 0 0 1 {cx+30},{cy} Z"/>')
    body = body.replace(f'<rect id="ui-background" width="{V.VW}" height="{V.VH}" fill="#F4F6FA"/>', hole)
    assert 'ui-background" fill-rule' in body
    # pins planos da interface (estilo do app) em posições georreferenciadas
    pins = []
    for (x, y, c, r, ring) in pins_xy:
        pins.append(V.flat_pin(x, y, c, r=r, ring=ring))
    if user:
        ux, uy = user
        pins.append(f'<g id="ui-user-location"><circle cx="{ux}" cy="{uy}" r="34" fill="#2D8CFF" fill-opacity=".16"/><circle cx="{ux}" cy="{uy}" r="15" fill="#2D8CFF" stroke="#FFFFFF" stroke-width="5.5"/></g>')
    body = body.replace('<g id="ui-map-pins-official"></g>', '<g id="ui-map-pins">' + ''.join(pins) + '</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 739 1600" width="739" height="1600">'
            f'<defs>{defs}</defs>{body}</svg>')

def geo_to_body(P):
    """Inverso afim de P (body px -> lon/lat) — P é linear no plano local."""
    o = np.array(P(0, 0)); ex = np.array(P(1, 0)) - o; ey = np.array(P(0, 1)) - o
    M = np.linalg.inv(np.stack([ex, ey], 1))
    return lambda ll: M @ (np.array(ll) - o)

def build(pins_xy, user, ui_out='out/interface.svg'):
    svg = ui_svg(pins_xy, user); open(os.path.join(HERE, ui_out), 'w').write(svg)
    W2, H2 = SCREEN_PX[2] * S2, round(1600 * F * S2)
    subprocess.run(['node', os.path.join(HERE, 'render_any.js'), os.path.join(HERE, ui_out), os.path.join(HERE, 'out/ui.png'), str(W2), str(H2), '2'], check=True, capture_output=True)
    ui = Image.open(os.path.join(HERE, 'out/ui.png')).convert('RGBA')
    body = Image.open(os.path.join(HERE, 'body_native.png')).convert('RGBA')
    big = body.resize((body.width * S2, body.height * S2), Image.LANCZOS)
    sx, sy, sw, sh = [v * S2 for v in SCREEN_PX]
    scr = Image.new('RGBA', (sw, sh), (0, 0, 0, 0)); scr.paste((244, 246, 250, 255), (0, ui.height - 2, sw, sh)); scr.alpha_composite(ui, (0, 0))
    # ilha dinâmica do mockup original
    isl = big.crop((415 * S2, 56 * S2, 642 * S2, 151 * S2)); scr.alpha_composite(isl, (415 * S2 - sx, 56 * S2 - sy))
    m = Image.new('L', (sw * 4, sh * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw * 4 - 1, sh * 4 - 1), radius=118 * S2 * 4, fill=255)
    m = m.resize((sw, sh), Image.LANCZOS)
    a = np.array(big); s_np = np.array(scr).astype(float); mm = np.array(m)[..., None] / 255.0
    region = a[sy:sy + sh, sx:sx + sw].astype(float)
    region[..., :3] = region[..., :3] * (1 - mm) + s_np[..., :3] * mm
    region[..., 3] = np.maximum(region[..., 3] * (1 - mm[..., 0]), s_np[..., 3] * mm[..., 0])
    a[sy:sy + sh, sx:sx + sw] = region.astype(np.uint8)
    flat = Image.fromarray(a, 'RGBA'); flat.save(os.path.join(HERE, 'out/phone_front_full.png'))
    return flat, pins_xy

if __name__ == '__main__':
    flat, _ = build(UI_PINS, UI_USER)
    flat.resize((flat.width // 4, flat.height // 4)).save(os.path.join(HERE, 'out/phone_check.png'))
