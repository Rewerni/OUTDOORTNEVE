set -e
D=/home/user/OUTDOORTNEVE/V2
python3 - <<'PY'
import sys, os, re, xml.etree.ElementTree as ET
sys.path.insert(0,'.')
import build_v2 as B
D='/home/user/OUTDOORTNEVE/V2/'
svg,_=B.build(); open(D+'TNEVE-Outdoor-Rosa-V2-Editavel.svg','w').write(svg)
files={
 'assets/interface-demonstrativa/TNEVE-Interface-Demonstrativa.svg': B.standalone_ui(),
 'assets/mockup-smartphone/TNEVE-Mockup-Smartphone-V2.svg': B.standalone_mockup(),
 'assets/elementos-3d/TNEVE-Pin3D-Petroleo.svg': B.standalone_pin('petrol',175),
 'assets/elementos-3d/TNEVE-Pin3D-Rosa.svg': B.standalone_pin('pink',175),
 'assets/elementos-3d/TNEVE-Capsula3D-Eventos.svg': B.standalone_capsule('Capsule-Eventos','Eventos','pink',lambda x,y,s:B.calendar_icon(x,y,s,B.WHITE)),
 'assets/elementos-3d/TNEVE-Capsula3D-Lugares.svg': B.standalone_capsule('Capsule-Lugares','Lugares','yellow',lambda x,y,s:B.pin_icon(x,y,s,B.PETROL,B.YELLOW)),
}
for k,v in files.items(): open(D+k,'w').write(v)
for f in [D+'TNEVE-Outdoor-Rosa-V2-Editavel.svg']+[D+k for k in files]:
    s=open(f).read(); ET.fromstring(s)
    ids=re.findall(r'\bid="([^"]+)"',s); refs=set(re.findall(r'url\(#([^)]+)\)',s))
    dup={i for i in ids if ids.count(i)>1}; miss=refs-set(ids)
    bad=[k for k in ['<filter','<script','foreignObject','<style'] if k in s]
    ext=re.findall(r'(?:xlink:)?href="(?!data:|#)[^"]+"',s)
    print(os.path.basename(f), '| ids', len(ids), '| dup', sorted(dup) or 0, '| missing', sorted(miss) or 0, '| forbidden', bad or 0, '| external', ext or 0)
PY
node render.js $D/TNEVE-Outdoor-Rosa-V2-Editavel.svg $D/TNEVE-Outdoor-Rosa-V2-Preview.png 3000
node render.js $D/TNEVE-Outdoor-Rosa-V2-Editavel.svg $D/TNEVE-Outdoor-Rosa-V2-HQ.png 9000
node ../shot.js $D/assets/interface-demonstrativa/TNEVE-Interface-Demonstrativa.svg $D/assets/interface-demonstrativa/TNEVE-Interface-Demonstrativa.png 739 1600 3
node ../shot.js $D/assets/mockup-smartphone/TNEVE-Mockup-Smartphone-V2.svg $D/assets/mockup-smartphone/TNEVE-Mockup-Smartphone-V2.png 1900 3100
for f in $D/assets/elementos-3d/*.svg; do W=$(grep -o 'width="[0-9]*"' $f | head -1 | tr -dc 0-9); H=$(grep -o 'height="[0-9]*"' $f | head -1 | tr -dc 0-9); node ../shot.js $f ${f%.svg}.png $W $H 2; done
