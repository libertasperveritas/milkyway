const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('http://localhost:8765/mw/page.html'); await p.waitForFunction(()=>window.__flying&&!window.__flying(),null,{timeout:60000}); await p.waitForTimeout(1000);
 console.log('home 2D:', await p.textContent('#homeRead'));
 const d1=await p.evaluate(()=>window.__drawPanel()); fs.writeFileSync('mw/panel1.png',Buffer.from(d1.split(',')[1],'base64'));
 await p.mouse.click(700,400); await p.waitForTimeout(400);
 const d2=await p.evaluate(()=>window.__drawPanel()); fs.writeFileSync('mw/panel2.png',Buffer.from(d2.split(',')[1],'base64'));
 await p.click('#dests button[data-id="galaxy"]'); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000}); await p.waitForTimeout(600);
 console.log('home Galaxie:', await p.textContent('#homeRead'));
 await p.screenshot({path:'mw/home-galaxy.png'});
 console.log('errors',JSON.stringify(errs.filter(e=>!/GL Driver|ReadPixels/.test(e)))); await b.close();
})();
