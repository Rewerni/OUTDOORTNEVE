// Renderiza o SVG via Chromium com Poppins (woff2 local) e Inter (sistema).
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
 const [,,svgPath,out,outW]=process.argv; const W=+outW, H=W/3;
 const fdir=path.resolve(__dirname,'../npmf/node_modules/@fontsource/poppins/files');
 const ff=[400,500,600,700].map(w=>`@font-face{font-family:Poppins;font-weight:${w};src:url(file://${fdir}/poppins-latin-${w}-normal.woff2)}`).join('');
 const svg=fs.readFileSync(svgPath,'utf8').replace(/<\?xml[^>]*\?>/,'');
 const html=`<!doctype html><html><head><style>${ff}html,body{margin:0;background:#fff}svg{display:block;width:${W/(W>4000?2:1)}px;height:${H/(W>4000?2:1)}px}</style></head><body>${svg}</body></html>`;
 const tmp=path.resolve(__dirname,'_render.html'); fs.writeFileSync(tmp,html);
 const dsf=W>4000?2:1; const b=await chromium.launch();
 const p=await b.newPage({viewport:{width:W/dsf,height:H/dsf},deviceScaleFactor:dsf});
 await p.goto('file://'+tmp); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(800);
 const fonts=await p.evaluate(()=>[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+f.weight));
 await p.screenshot({path:out}); console.log('rendered',out,fonts.join(',')); await b.close();
})();
