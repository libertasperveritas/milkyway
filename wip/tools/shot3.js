const { chromium } = require('playwright'); const path=require('path');
const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 p.on('console',m=>{ if(m.type()==='error') console.log('CONSOLE',m.text())}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/milchstrassenflug.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:60000}); await p.waitForTimeout(500);
 await p.screenshot({path:'mw/x-galaxy.png'});
 for (const id of ['arm','sun','hyades','mc']) { await p.click(`#dests button[data-id="${id}"]`); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000}); await p.waitForTimeout(800); await p.screenshot({path:`mw/x-${id}.png`}); }
 await p.click('#dests button[data-id="sun"]'); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000}); await p.waitForTimeout(800); await p.mouse.click(700,400); await p.waitForTimeout(500); await p.screenshot({path:'mw/x-click.png'});
 await b.close();
})();
