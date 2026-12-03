const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('http://localhost:8765/mw/page.html'); await p.waitForFunction(()=>window.__flying&&!window.__flying(),null,{timeout:60000}); await p.waitForTimeout(1000);
 for (const [id,name] of [['galaxy','Milchstraße'],['sun','Sonnenumgebung'],['hyades','Hyaden']]) {
  await p.click(`button:text-is("${name}")`); await p.waitForTimeout(500);
  await p.waitForFunction(()=>!window.__flying(),null,{timeout:60000}); await p.waitForTimeout(1500);
  await p.screenshot({path:`mw/n_${id}.png`}); console.log('shot',id);
 }
 const url = await p.evaluate(()=>window.__drawPanel()); require('fs').writeFileSync('mw/n_panel.png', Buffer.from(url.split(',')[1],'base64'));
 console.log('errors',JSON.stringify(errs.filter(e=>!/GL Driver|ReadPixels/.test(e)))); await b.close();
})();
