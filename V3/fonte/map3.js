const {chromium}=require('playwright');(async()=>{
const [,,style,lat,lon,z,out]=process.argv;
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:679,height:600},deviceScaleFactor:1});
p.on('console',m=>console.log(m.text()));
await p.goto(`file://${__dirname}/map3.html?style=${style}&lat=${lat}&lon=${lon}&z=${z}`);
await p.waitForFunction(()=>window.READY,null,{timeout:90000});await p.waitForTimeout(500);
const data=await p.evaluate(()=>map.getCanvas().toDataURL('image/png'));
require('fs').writeFileSync(out,Buffer.from(data.split(',')[1],'base64'));console.log('ok',out);await b.close();})();
