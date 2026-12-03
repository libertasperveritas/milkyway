const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs');
const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 p.on('console',m=>{ if(m.type()==='error'||m.type()==='warning') console.log('CONSOLE',m.type(),m.text())}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('http://localhost:8765/'+(process.argv[2]||'test/page.html')); await p.waitForTimeout(4000);
 const out=process.argv[3]||'test';
 await p.screenshot({path:out+'-space.png'});
 await p.mouse.click(640,380); await p.waitForTimeout(500); await p.screenshot({path:out+'-click.png'});
 await p.click('#mSky'); await p.waitForTimeout(2500); await p.screenshot({path:out+'-sky.png'});
 await p.click('#mHR'); await p.waitForTimeout(2500); await p.screenshot({path:out+'-hr.png'});
 await p.click('#mSpace'); await p.evaluate(()=>{const t=document.getElementById('time'); t.value=300000; t.dispatchEvent(new Event('input'));}); await p.waitForTimeout(2500); await p.screenshot({path:out+'-time.png'});
 await b.close();
})();
