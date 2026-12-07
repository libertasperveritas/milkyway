const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1100,height:500}});
 p.on('pageerror',e=>console.log('PAGEERR',e.message)); p.on('console',m=>{ if(m.type()==='error') console.log('CONSOLE',m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/test_steer.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:120000}); await p.waitForTimeout(1500);
 console.log(await p.evaluate(()=>document.getElementById('ver').textContent+' | '+document.title));
 await p.screenshot({path:'/home/user/shots/ver.png',clip:{x:0,y:0,width:700,height:80}}); await b.close(); })();
