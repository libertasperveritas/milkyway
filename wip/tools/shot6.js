const { chromium } = require('playwright'); const path=require('path');
const T=path.resolve(__dirname,'node_modules/three'); const OUT=process.argv[2]||'/home/user/shots'; const ids=(process.argv[3]||'galaxy,mc,gc,gc,arm').split(',');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1280,height:760}});
 p.on('console',m=>{ if(m.type()==='error') console.log('CONSOLE',m.text())}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/test.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:120000}); await p.waitForTimeout(500);
 let n=0;
 for (const id of ids) { await p.click(`#dests button[data-id="${id}"]`); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000}); await p.waitForTimeout(2500); await p.screenshot({path:`${OUT}/${n++}-${id}.png`}); }
 const png=await p.evaluate(()=>window.__drawPanel()); require('fs').writeFileSync(`${OUT}/panel.png`,Buffer.from(png.split(',')[1],'base64'));
 await b.close();
})();
