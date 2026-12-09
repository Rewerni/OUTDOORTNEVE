// node render_any.js in.svg out.png W H [scale]  — fundo transparente, Poppins local + Inter do sistema
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
 const [,,svgPath,out,W,H,sc]=process.argv; const s=+(sc||1);
 const fdir=path.resolve(__dirname,'../npmf/node_modules/@fontsource/poppins/files');
 const ff=[400,500,600,700].map(w=>`@font-face{font-family:Poppins;font-weight:${w};src:url(file://${fdir}/poppins-latin-${w}-normal.woff2)}`).join('');
 const svg=fs.readFileSync(svgPath,'utf8').replace(/<\?xml[^>]*\?>/,'');
 const html=`<!doctype html><html><head><style>${ff}html,body{margin:0;background:transparent}svg{display:block;width:${W/s}px;height:${H/s}px}</style></head><body>${svg}</body></html>`;
 const tmp=path.resolve(path.dirname(path.resolve(svgPath)),'_r_'+path.basename(svgPath)+'.html'); fs.writeFileSync(tmp,html);
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:Math.round(W/s),height:Math.round(H/s)},deviceScaleFactor:s});
 await p.goto('file://'+tmp); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(500);
 await p.screenshot({path:out,omitBackground:true}); fs.unlinkSync(tmp); console.log('ok',out); await b.close();
})();
