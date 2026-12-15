# Monta a arte A4 (210x297 mm) reaproveitando panfleto (fundo), painel de parede (marca, headline,
# categorias, mapa, celular, pins, cards 3D) e outdoor (QR original, pílula, instrução, selos).
# uso: python3 build.py params.json out.svg
import re, sys, json
from lxml import etree
P = json.load(open(sys.argv[1]))
SC = '/tmp/claude-0/s/224507875595/scratchpad/'
FR = '/root/.claude/uploads/063e7248-fee8-5fea-aff6-3e3f3f7a4b34/c8e5b4bb-FRENTE.svg'
WA = SC + 'wall3/out/TNEVE-Painel-Parede-Impressao-Editavel.svg'
OD = SC + 'od/final/TNEVE-Outdoor-COM-QRCode.svg'
W, H = 863, 863 * 297 / 210

def split(f):
    s = open(f).read(); i = s.index('<defs>'); j = s.rindex('</defs>')
    return s[:i].split('\n'), s[i:j + 7]
FL, FD = split(FR); WL, WD = split(WA); OL, OD_ = split(OD)

def place(box, x, y, s):
    x0, y0 = box[0], box[1]
    return f'translate({x:.3f} {y:.3f}) scale({s:.6f}) translate({-x0} {-y0})'

out = []
A = out.append
A(f'<svg width="210mm" height="297mm" viewBox="0 0 {W} {W*297/210:.3f}" fill="none" '
  'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">')
A('<g id="TNEVE-A4-Expositor" clip-path="url(#a4page)">')

# ---------- FUNDO (panfleto) ----------
A('<g id="Fundo">')
A(f'<rect width="{W}" height="{H}" fill="white"/>')
A(f'<rect width="{W}" height="{H}" fill="url(#paint0_linear_24_2)"/>')
A('\n'.join(FL[4:7]))
A('<g id="Fundo-petroleo-grafismos">' + '\n'.join(FL[7:120]) + '</g>')
A(f'<g id="Area-clara" transform="translate(0 {P["light_dy"]})">' + '\n'.join(FL[120:129]) + '</g>')
A(f'<rect id="Base-clara" y="{P["base_y"]}" width="{W}" height="{H}" fill="#FAF5F4"/>')
A('<g id="Onda-rodape" transform="translate(0 4.5)">' + FL[133] + '</g>')
A('</g>')

# ---------- MARCA ----------
lg = P['logo']
LOGO_BOX = (2885, 2035)
A(f'<g id="Marca" transform="{place(LOGO_BOX, lg[0], lg[1], lg[2])}">')
A('\n'.join(WL[222:230]))
A('</g>')

# ---------- MAPA + CELULAR + PINS ----------
t113 = re.search(r'transform="([^"]+)"', WL[113]).group(1)
mp = P['map']   # x,y,s  sobre o box do celular
PH = (5412, 5227)
M = place(PH, mp[0], mp[1], mp[2])
cx, cy, r = P['circle']
# sombra suave do círculo (vetorial, sem filtros)
A('<g id="Sombra-mapa">' + ''.join(
    f'<circle cx="{cx+2}" cy="{cy+10+k*1.2}" r="{r+6+k*3}" fill="#0B2633" fill-opacity="0.028"/>' for k in range(9)) + '</g>')
A(f'<circle id="Aro-mapa" cx="{cx}" cy="{cy}" r="{r+7}" fill="white"/>')
A(f'<g id="Mapa-Maceio" clip-path="url(#a4circ)"><g transform="{M}">')
A(WL[113]); A('\n'.join(WL[114:166] + WL[169:171])); A('</g></g></g>')
A(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#4EB2C9" stroke-width="2.2" fill="none"/>')
A(f'<g id="Celular" transform="{M}"><g transform="{t113}">' + '\n'.join(WL[171:177]) + '</g></g>')
pins = '\n'.join(WL[177:210]); pins = pins[:pins.rindex('</g>')]
A(f'<g id="Pins" transform="{M}"><g transform="{t113}">' + pins + '</g></g>')

# ---------- CARDS 3D ----------
t255 = re.search(r'transform="([^"]+)"', WL[255]).group(1)
first = WL[255][WL[255].index('>') + 1:]
last = WL[467][:WL[467].rindex('</g>')]
CL = WL[:]; CL[255] = first; CL[467] = last
cards = {'Card-Eventos': (256 - 1, 302, (3873, 4116)), 'Card-Lugares': (303, 345, (8124, 3714)),
         'Card-Gastronomia': (346, 386, (4103, 7071)), 'Icone-3D-Musica': (387, 426, (7830, 5358)),
         'Icone-3D-Gastronomia': (427, 467, (7719, 7947))}
for name, (a, b, box) in cards.items():
    if name not in P['cards']: continue
    x, y, s = P['cards'][name]
    A(f'<g id="{name}" transform="{place(box, x, y, s)}"><g transform="{t255}">' + '\n'.join(CL[a:b + 1]) + '</g></g>')

# ---------- HEADLINE ----------
hd = P['head']
A(f'<g id="Headline" transform="{place((302, 4403), hd[0], hd[1], hd[2])}">' + '\n'.join(WL[231:243]) + '</g>')

# ---------- BLOCO QR ----------
q = P['qrcard']   # x,y,w,h
x, y, w, h = q
A('<g id="Bloco-download">')
A('<g id="Sombra-card-QR">' + ''.join(
    f'<rect x="{x-k*1.5}" y="{y+6-k*0.6}" width="{w+k*3}" height="{h+k*3}" rx="{30+k*1.5}" fill="#0B2633" fill-opacity="0.03"/>'
    for k in range(10)) + '</g>')
A(f'<rect id="Card-QR" x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="white"/>')
qs = P['qr']  # x,y,s  sobre box da máscara do QR (472,2046)
A(f'<g id="QR-Code-original" transform="{place((472, 2046), qs[0], qs[1], qs[2])}">' + '\n'.join(OL[94:100]) + '</g>')
pl = P['pill']
A(f'<g id="Chamada-BAIXE-O-APP" transform="{place((499, 1837), pl[0], pl[1], pl[2])}">' + '\n'.join(OL[100:102]) + '</g>')
it = P['instr']
A(f'<g id="Instrucao-QR" transform="{place((1811, 1946), it[0], it[1], it[2])}">' + '\n'.join(OL[103:106]) + '</g>')
bd = P['badges']
A(f'<g id="Selo-App-Store" transform="{place((1809, 2349), bd[0], bd[1], bd[2])}">' + '\n'.join(OL[106:111]) + '\n'.join(OL[118:120]) + '</g>')
A(f'<g id="Selo-Google-Play" transform="{place((2792, 2349), bd[3], bd[1], bd[2])}">' + '\n'.join(OL[111:118]) + '</g>')
# site + instagram (texto editável Inter)
sx, sy, fs = P['site']
A(f'''<g id="Site-Instagram" font-family="Inter" font-weight="600" font-size="{fs}" fill="#1C3E52">
<g id="Icone-site" transform="translate({sx} {sy-fs*0.78}) scale({fs/24:.4f})" stroke="#28BCD3" stroke-width="2" fill="none" stroke-linecap="round">
<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2c2.8 3 4 6.4 4 10s-1.2 7-4 10c-2.8-3-4-6.4-4-10s1.2-7 4-10z"/></g>
<text x="{sx+fs*1.35}" y="{sy}">tneve.app</text>
<g id="Icone-instagram" transform="translate({sx+P["ig_dx"]} {sy-fs*0.78}) scale({fs/24:.4f})" stroke="#F45B88" stroke-width="2" fill="none">
<rect x="2" y="2" width="20" height="20" rx="6"/><circle cx="12" cy="12" r="4.6"/><circle cx="17.6" cy="6.4" r="1.1" fill="#F45B88" stroke="none"/></g>
<text x="{sx+P["ig_dx"]+fs*1.35}" y="{sy}">@tneve.app</text></g>''')
A('</g>')

# ---------- CATEGORIAS ----------
ct = P['cats']
A(f'<g id="Categorias" transform="{place((365, 7424), ct[0], ct[1], ct[2])}">' + '\n'.join(WL[243:254]) + '</g>')

A('</g>')
body = '\n'.join(out)

# ---------- DEFS: só o que é referenciado ----------
pool = {}
for d in (FD, WD, OD_):
    root = etree.fromstring(d.replace('<defs>','<defs xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">',1).encode(), etree.XMLParser(huge_tree=True))
    for el in root:
        i = el.get('id')
        if i: pool[i] = el
XL = '{http://www.w3.org/1999/xlink}href'
def refs(txt): return set(re.findall(r'url\(#([^)]+)\)', txt)) | set(re.findall(r'href="#([^"]+)"', txt))
need, todo = set(), refs(body)
while todo:
    i = todo.pop()
    if i in need or i not in pool: continue
    need.add(i); todo |= refs(etree.tostring(pool[i]).decode())
missing = refs(body) - set(pool) - {'a4page', 'a4circ'}
inline = set(re.findall(r'id="([^"]+)"', body))
missing -= inline
if missing: print('FALTANDO:', missing)
defs = ['<defs>', f'<clipPath id="a4page"><rect width="{W}" height="{H:.3f}"/></clipPath>',
        f'<clipPath id="a4circ"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>']
for i in sorted(need): defs.append(etree.tostring(pool[i]).decode().replace(' xmlns="http://www.w3.org/2000/svg"', '').replace(' xmlns:xlink="http://www.w3.org/1999/xlink"', ''))
defs.append('</defs>')
open(sys.argv[2], 'w').write(body + '\n' + '\n'.join(defs) + '\n</svg>\n')
print('ok', len(need), 'defs')
