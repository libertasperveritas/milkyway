const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1200,height:720}});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'text/javascript'})});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file:///home/user/test_lg.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:180000});
 await p.click('button[data-id=gc]'); await p.evaluate(()=>window.__dbg.skip(1)); await p.waitForTimeout(2500);
 console.log(await p.evaluate(()=>document.querySelector('#story h2, #sTitle, .title')?.textContent||document.body.innerText.slice(0,200)));
 await p.screenshot({path:'/home/user/shots/gcclick.png'}); await b.close(); })();
