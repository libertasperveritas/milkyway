// Screenshots der Ziele: node ds.js <html> <id[:zoomfaktor]> ... (HUD an)
const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{ const [html,...ids]=process.argv.slice(2);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1200,height:720}});
 p.on('pageerror',e=>console.log('PAGEERR',e.message)); p.on('console',m=>{ if(m.type()==='error') console.log('CONSOLE',m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file://'+html); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:180000});
 for (const spec of ids) { const [id,z]=spec.split(':'); await p.evaluate(i=>window.__dbg.flyTo(i),id); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000});
   if (z) { await p.evaluate(k=>window.__dbg.zoomBy(parseFloat(k)),z); }
   await p.waitForTimeout(2500); await p.screenshot({path:`/home/user/shots/ds_${spec.replace(':','_')}.png`}); console.log(spec, await p.evaluate(()=>document.getElementById('scaleRead').textContent)); }
 await b.close(); })();
