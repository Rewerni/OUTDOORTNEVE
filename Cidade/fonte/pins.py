import os, json
from pin_render import render
HERE = os.path.dirname(os.path.abspath(__file__))
COLORS = {'rosa': '#F45B88', 'amarelo': '#FFC857', 'ciano': '#28BCD3', 'petroleo': '#2B5A72'}
def pin(name, h, yaw=22, pitch=-16):
    """Pin 3D com altura ~h px do canvas. Cache em out/pins."""
    os.makedirs(os.path.join(HERE, 'out/pins'), exist_ok=True)
    f = os.path.join(HERE, f'out/pins/Pin3D-{name}-{h}.png'); meta = f + '.json'
    if os.path.exists(f) and os.path.exists(meta):
        from PIL import Image; return Image.open(f), tuple(json.load(open(meta)))
    W = int(h * 1.3); Hh = int(h * 1.75)
    img, tip = render(COLORS[name], f, W=W, Hh=Hh, ss=2, yaw=yaw, pitch=pitch)
    json.dump(tip, open(meta, 'w')); return img, tip
if __name__ == '__main__':
    import sys
    for n, h in [('rosa', 600), ('amarelo', 440), ('ciano', 470), ('petroleo', 300)]:
        im, t = pin(n, h); print(n, im.size, t)
