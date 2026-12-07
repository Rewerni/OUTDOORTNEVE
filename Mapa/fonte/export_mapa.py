import os, re, sys, json, shutil, xml.etree.ElementTree as ET
sys.path.insert(0, '.')
import build_mapa as B
V2 = B.V2
D = '/home/user/OUTDOORTNEVE/Mapa/'
for sub in ['assets/elementos-3d', 'assets/mapa', 'assets/fotografias', 'assets/figma-originais', 'fonte']:
    os.makedirs(D + sub, exist_ok=True)
svg = B.build(); main = D + 'TNEVE-Outdoor-Mapa-Editavel.svg'; open(main, 'w', encoding='utf-8').write(svg)

# superfície cartográfica independente (closure dos defs)
root = ET.fromstring(svg); ns = '{http://www.w3.org/2000/svg}'
defs = {e.get('id'): B.ser(e) for e in root.find(ns + 'defs')}
grp = svg[svg.index('<g id="03-Mapa-expandido">'):svg.index('<g id="04-')]
need = {a or b for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', grp)}; got = []; seen = set()
while need:
    i = need.pop()
    if i in seen or i not in defs: continue
    seen.add(i); got.append(defs[i]); need |= {a or b for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', defs[i])}
slab = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="5100" height="3200" viewBox="4050 -40 5100 3200">'
        '<title>TNEVE — Superfície cartográfica 2.5D (Maceió)</title><desc>Mapa © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors</desc>'
        f'<defs>{"".join(got)}</defs>{grp}</svg>')
files = {
 'assets/elementos-3d/TNEVE-Superficie-Mapa-2.5D.svg': slab,
 'assets/elementos-3d/TNEVE-Pin3D-Rosa.svg': V2.standalone_pin('pink', 215),
 'assets/elementos-3d/TNEVE-Pin3D-Petroleo.svg': V2.standalone_pin('petrol', 215),
 'assets/elementos-3d/TNEVE-Pin3D-Amarelo.svg': V2.standalone_pin('yellow', 215),
 'assets/elementos-3d/TNEVE-Pin3D-Ciano.svg': V2.standalone_pin('cyan', 215),
 'assets/elementos-3d/TNEVE-Card3D-Eventos.svg': B.standalone_card('Card3D-Eventos', 'card_musica.jpg', 'Eventos', 'eventos'),
 'assets/elementos-3d/TNEVE-Card3D-Lugares.svg': B.standalone_card('Card3D-Lugares', 'card_gastro.jpg', 'Lugares', 'lugares'),
}
for k, v in files.items(): open(D + k, 'w', encoding='utf-8').write(v)
for f in [main] + [D + k for k in files]:
    s = open(f).read(); ET.fromstring(s)
    ids = re.findall(r'\bid="([^"]+)"', s); refs = {a or b for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', s)}
    dup = {i for i in ids if ids.count(i) > 1}; miss = refs - set(ids)
    bad = [k for k in ['<script', 'foreignObject', '<style'] if k in s]
    ext = re.findall(r'(?:xlink:)?href="(?!data:|#)[^"]+"', s)
    print(os.path.basename(f), '| ids', len(ids), '| dup', sorted(dup) or 0, '| missing', sorted(miss) or 0, '| forbidden', bad or 0,
          '| external', ext or 0, '| filters', s.count('<filter'), '| MB', round(len(s) / 1e6, 1))
