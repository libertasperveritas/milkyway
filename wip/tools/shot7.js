const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/test.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:120000});
 await p.click('#dests button[data-id="tour"]'); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000});
 const r1=await p.textContent('#scaleRead'); await p.waitForTimeout(6000); const r2=await p.textContent('#scaleRead');
 console.log(r1,'|',r2,'|',await p.textContent('#dests button[data-id="tour"]'));
 await p.screenshot({path:'/home/user/shots/tour.png'});
 await p.click('#dests button[data-id="tour"]'); await p.waitForTimeout(2000); const r3=await p.textContent('#scaleRead'); await p.waitForTimeout(2000);
 console.log('nach Stopp',r3,'|',await p.textContent('#scaleRead'),'|',await p.textContent('#dests button[data-id="tour"]'));
 await b.close();
})();
