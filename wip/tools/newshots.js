const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('http://localhost:8765/mw/page.html'); await p.waitForFunction(()=>window.__flying&&!window.__flying(),null,{timeout:60000}); await p.waitForTimeout(1500);
 await p.screenshot({path:'mw/n_start.png'});
 console.log('buttons',await p.evaluate(()=>document.querySelectorAll('button').length), await p.evaluate(()=>[...document.querySelectorAll('button')].map(b=>b.textContent.trim()).join('|')));
 for (const id of ['gc','pleiades','orion','m31']) {
  const ok = await p.evaluate((id)=>{const bs=[...document.querySelectorAll('button')]; const d=window.__dests&&window.__dests.find(x=>x.id===id); return !!d;}, id);
  console.log(id,'dest exposed',ok);
 }
 console.log('errors',JSON.stringify(errs.filter(e=>!/GL Driver|ReadPixels/.test(e)))); await b.close();
})();
