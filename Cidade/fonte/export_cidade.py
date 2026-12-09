#!/usr/bin/env python3
"""Exporta a versão Cidade: SVG editável, PNG HQ/Preview, mockups, elementos 3D, assets, validações e ZIP."""
import base64, json, os, re, shutil, subprocess, sys, zipfile
import xml.etree.ElementTree as ET
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_cidade as B
OUT = os.path.join(HERE, 'out')
DST = '/home/user/OUTDOORTNEVE/Cidade'
SC = os.path.dirname(HERE)
A = lambda *p: os.path.join(DST, 'assets', *p)
NAME = 'TNEVE-Outdoor-Cidade'

def render(svg, png, w, h=None, scale=1):
    if h is None:
        subprocess.run(['node', os.path.join(SC, 'build/render.js'), svg, png, str(w)], check=True, capture_output=True)
    else:
        subprocess.run(['node', os.path.join(HERE, 'render_any.js'), svg, png, str(w), str(h), str(scale)], check=True, capture_output=True)

def wrap_png(png, svg, title):
    im = Image.open(png); w, h = im.size
    data = base64.b64encode(open(png, 'rb').read()).decode()
    open(svg, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                         f'<title>{title}</title><image width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}"/></svg>')

def validate(svg_path):
    s = open(svg_path, encoding='utf-8').read()
    root = ET.fromstring(s)
    ids = [e.get('id') for e in root.iter() if e.get('id')]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    refs = set(a or b for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', s))
    missing = sorted(refs - set(ids))
    external = re.findall(r'(?:xlink:)?href="(?!data:|#)([^"]+)"', s)
    filters = len(re.findall(r'<filter\b', s))
    return dict(elements=sum(1 for _ in root.iter()), ids=len(ids), duplicados=dup, refs_ausentes=missing, externos=external, filtros=filters)

def qr(png, size=None):
    import zxingcpp
    im = Image.open(png).convert('RGB')
    if size: im = im.resize((size, size // 3), Image.LANCZOS)
    return [r.text for r in zxingcpp.read_barcodes(im)]

def main():
    for d in ['', 'assets/mockup', 'assets/elementos-3d', 'assets/mapa', 'assets/fotografias', 'assets/figma-originais', 'assets/interface', 'fonte']:
        os.makedirs(os.path.join(DST, d), exist_ok=True)
    # 1) arte principal
    svg = os.path.join(DST, f'{NAME}-Editavel.svg')
    open(svg, 'w', encoding='utf-8').write(B.build())
    render(svg, os.path.join(DST, f'{NAME}-HQ.png'), 9000)
    render(svg, os.path.join(DST, f'{NAME}-Preview.png'), 3000)
    # 2) mockups
    shutil.copy(os.path.join(OUT, 'mockup_frontal.png'), A('mockup', 'TNEVE-Mockup-Frontal.png'))
    wrap_png(A('mockup', 'TNEVE-Mockup-Frontal.png'), A('mockup', 'TNEVE-Mockup-Frontal.svg'), 'TNEVE — mockup frontal com interface demonstrativa')
    ph = json.load(open(os.path.join(OUT, 'smartphone_perspectiva.json'))); win = json.load(open(os.path.join(OUT, 'mapa_tela_app.json')))
    comp = Image.new('RGBA', (ph['w'], ph['h']), (0, 0, 0, 0))
    wm = Image.open(os.path.join(OUT, 'mapa_tela_app.jpg')).convert('RGBA')
    mask = Image.new('L', wm.size, 0)
    from PIL import ImageDraw
    import prep
    ImageDraw.Draw(mask).polygon([(x - win['x'], y - win['y']) for x, y in prep.card_poly(2)], fill=255)
    wm.putalpha(mask); comp.alpha_composite(wm, (win['x'] - ph['x'], win['y'] - ph['y']))
    comp.alpha_composite(Image.open(os.path.join(OUT, 'smartphone_perspectiva.png')))
    comp.save(A('mockup', 'TNEVE-Mockup-Perspectiva.png'))
    wrap_png(A('mockup', 'TNEVE-Mockup-Perspectiva.png'), A('mockup', 'TNEVE-Mockup-Perspectiva.svg'), 'TNEVE — mockup em perspectiva (deitado sobre o mapa)')
    shutil.copy(os.path.join(OUT, 'interface.svg'), A('interface', 'Interface-demonstrativa-com-janela-do-mapa.svg'))
    # 3) elementos 3D
    for pid, col, h, *_ in B.SCENE_PINS:
        src = os.path.join(OUT, f'pins/Pin3D-{col}-{h}.png')
        nm = {'rosa': 'Rosa', 'amarelo': 'Amarelo', 'ciano': 'Ciano', 'petroleo': 'Petroleo'}[col]
        dst = A('elementos-3d', f'Pin3D-{nm}.png'); shutil.copy(src, dst)
        wrap_png(dst, A('elementos-3d', f'Pin3D-{nm}.svg'), f'TNEVE — Pin 3D {nm}')
    import pins as P
    for nm, col in [('Rosa', 'rosa'), ('Amarelo', 'amarelo'), ('Ciano', 'ciano'), ('Petroleo', 'petroleo')]:
        img, _ = P.pin(col, 1200); img.save(A('elementos-3d', f'Pin3D-{nm}-alta.png'))
    for cid, img, label, kind, *_ in B.CARDS:
        d, b = B.card3d(cid, img, label, kind); w = B.card_w(label)
        W2, H2 = w + 260, B.CH_ + 300
        s = (f'<svg xmlns="{B.SVGNS}" xmlns:xlink="{B.XL}" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}"><title>TNEVE — Card 3D {label}</title>'
             f'<defs>{d}</defs><g transform="translate(110 100)">{b}</g></svg>')
        p = A('elementos-3d', f'{cid}.svg'); open(p, 'w', encoding='utf-8').write(s)
        render(p, A('elementos-3d', f'{cid}.png'), W2 * 2, H2 * 2, 2)
    # 4) mapa, fotos, originais
    for src, dst in [('out/mapa_maceio_hq.jpg', 'mapa/Mapa-Maceio-OpenFreeMap-6000x3000.jpg'), ('out/mapa_tela_app.jpg', 'mapa/Mapa-da-tela-estilo-app.jpg'),
                     ('map_front.png', 'mapa/Mapa-frontal-estilo-app.png'), ('cidade_style.json', 'mapa/estilo-mapa-campanha.json'),
                     ('app_style.json', 'mapa/estilo-mapa-app.json'), ('cam.json', 'mapa/camera-projecao.json'), ('out/sombras.png', 'mapa/Sombras-de-contato.png'),
                     ('out/card_eventos.jpg', 'fotografias/card-eventos.jpg'), ('out/card_gastronomia.jpg', 'fotografias/card-gastronomia.jpg'),
                     ('out/card_lugares.jpg', 'fotografias/card-lugares.jpg'),
                     ('../mapa/figma/image1_47_3945.jpeg', 'fotografias/fonte-fotografia-show.jpg'), ('../mapa/figma/image0_47_3945.jpeg', 'fotografias/fonte-fotografia-lifestyle.jpg'),
                     ('../mapa/figma/image3_47_3945.png', 'figma-originais/QR-code-oficial.png'), ('../mapa/figma/image4_47_3945.png', 'figma-originais/Badge-Google-Play.png'),
                     ('../mapa/figma/image2_47_3945.jpeg', 'figma-originais/Icone-app.jpg'), ('../mapa/figma/image5_47_3945.png', 'figma-originais/Mockup-smartphone-Figma.png')]:
        shutil.copy(os.path.join(HERE, src), A(*dst.split('/')))
    json.dump(dict(camera=B.CAM, celular=B.PHONE, ancora=B.PHONE_ANCHOR, espessura_m=B.H_TOP), open(A('mapa', 'parametros-cena.json'), 'w'), indent=1, default=str)
    # 5) fonte
    for f in ['scene.py', 'cam.py', 'prep.py', 'build_phone.py', 'build_cidade.py', 'pins.py', 'pin_render.py', 'map.html', 'map.js', 'render_any.js', 'render_maps.py', 'export_cidade.py']:
        shutil.copy(os.path.join(HERE, f), os.path.join(DST, 'fonte', f))
    for f in ['build.py', 'build_v2.py', 'render.js']:
        shutil.copy(os.path.join(SC, 'build', f), os.path.join(DST, 'fonte', f))
    # 6) validações
    v = validate(svg)
    q = dict(hq=qr(os.path.join(DST, f'{NAME}-HQ.png')), preview=qr(os.path.join(DST, f'{NAME}-Preview.png')),
             p900=qr(os.path.join(DST, f'{NAME}-Preview.png'), 900))
    sizes = {k: Image.open(os.path.join(DST, f'{NAME}-{k}.png')).size for k in ('HQ', 'Preview')}
    rep = dict(svg=v, qr=q, png=sizes, svg_mb=round(os.path.getsize(svg) / 1e6, 2))
    json.dump(rep, open(os.path.join(OUT, 'validacao.json'), 'w'), indent=1, default=str)
    print(json.dumps(rep, indent=1, default=str))

def zip_all():
    z = os.path.join(DST, f'{NAME}-Pacote.zip')
    if os.path.exists(z): os.remove(z)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(DST):
            for f in sorted(files):
                p = os.path.join(root, f)
                if p == z: continue
                zf.write(p, os.path.relpath(p, DST))
    print('zip', round(os.path.getsize(z) / 1e6, 1), 'MB')

if __name__ == '__main__':
    if 'zip' in sys.argv: zip_all()
    else: main()
