// Seitenansicht: node side.js <html> <dest> <winkelGrad> <ausgabe.png>
const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{ const [html,id,ang,out]=process.argv.slice(2);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1200,height:720}});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'text/javascript'})});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file://'+html); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:180000});
 await p.evaluate(i=>window.__dbg.flyTo(i),id); await p.waitForTimeout(500); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:60000});
 await p.evaluate(a=>{const c=window.__dbg.camera, ct=window.__dbg.controls; const t=ct.target; const v=c.position.clone().sub(t); const r=a*Math.PI/180; const x=v.x*Math.cos(r)+v.z*Math.sin(r), z=-v.x*Math.sin(r)+v.z*Math.cos(r); c.position.set(t.x+x,t.y+v.y,t.z+z); c.lookAt(t); ct.update&&ct.update();},parseFloat(ang));
 await p.waitForTimeout(2500); await p.screenshot({path:out}); await b.close(); })();
