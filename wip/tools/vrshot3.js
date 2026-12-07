const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:900,height:900}});
 p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/test_vr.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:120000});
 for (const [n,wait] of [[1,3000],[2,3000],[3,6000]]) {
  await p.click('#dests button[data-id="sgra"]'); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000});
  await p.waitForTimeout(wait);
  for (const eye of [-0.032, 0.032]) {
   await p.evaluate((eye)=>{ const d=window.__dbg; d.setHUD(false); d.controls.enabled=false; d.camera.fov=96; d.camera.aspect=1; d.camera.updateProjectionMatrix();
     d.camera.position.set(eye,0.05,1.4); d.camera.lookAt(eye,0.0,0); },eye);
   await p.waitForTimeout(400);
   await p.screenshot({path:`/home/user/shots/g${n}_${eye<0?'L':'R'}.png`});
  }
  const png=await p.evaluate(()=>window.__drawPanel()); require('fs').writeFileSync(`/home/user/shots/g${n}_panel.png`,Buffer.from(png.split(',')[1],'base64'));
  await p.evaluate(()=>{ const d=window.__dbg; d.setHUD(true); d.controls.enabled=true; });
 }
 await b.close();
})();
