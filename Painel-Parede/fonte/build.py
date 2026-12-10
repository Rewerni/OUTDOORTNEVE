import re
P=open('p.svg').read(); O=open('o.svg').read()
pd=P[P.index('<defs>'):P.rindex('</defs>')+7]; od=O[O.index('<defs>'):O.rindex('</defs>')+7]
PL=P[:P.index('<defs>')].split('\n'); OL=O[:O.index('<defs>')].split('\n')
def pr(a,b,skip=()): return '\n'.join(PL[i] for i in range(a,b+1) if i not in skip)
def orr(a,b,skip=()): return '\n'.join(OL[i] for i in range(a,b+1) if i not in skip)
W,H=2720,2260
S=0.5; G=f'translate({2100-S*6050} {1500-S*1550}) scale({S})'
# --- mapa (parte A do outdoor) ---
A=OL[1].replace(' clip-path="url(#clip0_17_2)"','')+'\n'+orr(2,59,skip={10,11,12})+'\n'+orr(379,380)+'\n</g></g></g>'
# --- celular, pins, ícones, cards (parte B) ---
def mv(a,b,dx,dy,idn,sc=1.0,c=(0,0)):
    t=f'translate({dx+c[0]*(1-sc)} {dy+c[1]*(1-sc)}) scale({sc})'
    return f'<g id="{idn}" transform="{t}">'+orr(a,b)+'</g>'
B=(f'<g id="Smartphone-e-interface">'+orr(115,153)+'</g>'
   f'<g id="Icone-musica-3D">'+orr(154,193)+'</g>'
   f'<g id="Icone-gastronomia-3D">'+orr(327,367)+'</g>'
   +mv(243,283,-60,-20,'Card-Gastronomia',1.05,(4650,2230))
   +mv(387,434,330,-60,'Card-Eventos',1.12,(4450,860))
   +mv(435,477,-930,40,'Card-Lugares',0.95,(7850,1290)))
# --- fundo, logo, headline e ícones do panfleto ---
k=W/863
bg=f'<g id="Fundo-grafismos" transform="scale({k})">'+pr(3,119)+'</g>'
ls=1.45; logo=f'<g id="Logo-institucional" transform="translate({80-58*ls} {580-46*ls}) scale({ls})">'+pr(123,125)+pr(134,138)+pr(159,161)+'</g>'
hs=1.36; head=f'<g id="Headline" transform="translate({80-79*hs} {1110-671*hs}) scale({hs})">'+pr(139,147)+'</g>'
ics=1.1; icons=f'<g id="Categorias" transform="translate({70-142*ics} {1840-1082*ics}) scale({ics})">'+pr(148,158)+'</g>'
wave=('<g id="Area-clara">'
 '<linearGradient id="offw" x1="0" y1="1000" x2="0" y2="2260" gradientUnits="userSpaceOnUse"><stop stop-color="#FFFFFF"/><stop offset="1" stop-color="#F4F1EC"/></linearGradient>'
 '<path d="M0 1075C330 1040 690 1075 930 1210C1160 1340 1240 1560 1215 1820C1200 1990 1160 2140 1120 2260H0Z" fill="#0B2E3D" fill-opacity="0.25" transform="translate(14 18)"/>'
 '<path d="M0 1075C330 1040 690 1075 930 1210C1160 1340 1240 1560 1215 1820C1200 1990 1160 2140 1120 2260H0Z" fill="url(#offw)"/>'
 '<path d="M0 2060C260 1990 560 2010 820 2110C930 2150 1010 2210 1050 2260H0Z" fill="#ECE6DF"/>'
 '<path d="M1900 2260C2150 2150 2450 2120 2720 2150V2260Z" fill="#F45B88" fill-opacity="0.9"/>'
 '<path d="M2380 0H2720V300C2620 170 2500 70 2380 0Z" fill="#FFC857"/></g>')
svg=(f'<svg width="2720mm" height="2260mm" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
 f'<rect id="Base-petroleo" width="{W}" height="{H}" fill="#1C3E52"/>'+bg+
 f'<g id="Mapa-Maceio" transform="{G}">'+A+'</g>'+wave+logo+head+icons+
 f'<g id="App-e-cards-3D" transform="{G}">'+B+'</g>'+pd+od+'</svg>')
open('TNEVE-Painel-Parede-Editavel.svg','w').write(svg); print(len(svg)//1024,'KB')
