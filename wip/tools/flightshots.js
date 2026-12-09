// Zwischenbilder eines Fluges: node flightshots.js <html> <ziel> <t1,t2,...> <prefix>
const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{ const [html,id,ts,pre]=process.argv.slice(2);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1200,height:720}});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'text/javascript'})});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file://'+html); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:180000});
 await p.evaluate(i=>window.__dbg.flyTo(i),id);
 for (const t of ts.split(',')) { await p.evaluate(t=>window.__dbg.skip(parseFloat(t)),t); await p.waitForTimeout(1500); if (process.env.ZOOM) { await p.evaluate(k=>window.__dbg.zoomBy(parseFloat(k)),process.env.ZOOM); await p.waitForTimeout(1500); } if (process.env.UP) await p.evaluate(()=>{const d=window.__dbg,t=d.controls.target;d.camera.position.set(t.x+0.001,t.y+1.5,t.z);d.controls.update();}); await p.waitForTimeout(800); await p.screenshot({path:`/home/user/shots/${pre}_${t}.png`}); console.log(t, await p.evaluate(()=>document.getElementById('scaleRead')&&document.getElementById('scaleRead').textContent)); }
 await b.close(); })();
