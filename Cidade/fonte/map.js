const {chromium}=require('playwright');const fs=require('fs');(async()=>{
const cfg=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const out=process.argv[3];
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:cfg.w,height:cfg.h}});
p.on('console',m=>console.log('[c]',m.text()));p.on('pageerror',e=>console.log('[err]',e.message));
await p.goto(`file://${__dirname}/map.html`);
const r=await p.evaluate(c=>window.go(c),cfg);
if(!cfg.noimg)fs.writeFileSync(out,Buffer.from(r.img.split(',')[1],'base64'));
fs.writeFileSync(out.replace(/\.png$/,'.pts.json'),JSON.stringify({cfg,pts:r.pts,polys:r.polys,epts:r.epts,epolys:r.epolys,ppm:r.ppm,places:r.places}));
console.log('ok',out);await b.close();})();
