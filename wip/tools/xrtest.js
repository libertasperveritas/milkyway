const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.addInitScript(()=>{ window.__log=[]; Object.defineProperty(navigator,'xr',{value:{isSessionSupported:async()=>true,offerSession:(m,o)=>{window.__log.push('offer:'+m);return new Promise(()=>{});},requestSession:async()=>{window.__log.push('request@'+(window.__loaded?'nach':'vor')+'-Laden');throw new Error('gesture');}},configurable:true}); });
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('http://localhost:8765/mw/page.html'); await p.waitForFunction(()=>window.__flying&&!window.__flying(),null,{timeout:60000}); await p.waitForTimeout(800);
 console.log('log',JSON.stringify(await p.evaluate(()=>window.__log)),'overlay visible',await p.isVisible('#vrstart'),'btn',await p.textContent('#vrbtn'));
 await p.click('#vrgo'); await p.waitForTimeout(300); console.log('after click',JSON.stringify(await p.evaluate(()=>window.__log)),'note:',await p.textContent('#vrnote'));
 await p.screenshot({path:'mw/xr-overlay.png'}); console.log('errors',JSON.stringify(errs.filter(e=>!/GL Driver|ReadPixels/.test(e)))); await b.close();
})();
