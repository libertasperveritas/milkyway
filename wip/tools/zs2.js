const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:900,height:900}});
 p.on('pageerror',e=>console.log('PAGEERR',e.message)); p.on('console',m=>{ if(m.type()==='error') console.log('CONSOLE',m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/test_vr.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:120000});
 await p.click('#dests button[data-id="gc"]'); await p.waitForTimeout(300); await p.waitForFunction(()=>!window.__flying(),null,{timeout:90000});
 console.log(await p.evaluate(()=>[...document.querySelectorAll('#dests button')].map(b=>b.textContent).join(' | ')));
 await p.evaluate(()=>{ const d=window.__dbg; d.controls.enabled=false; d.camera.position.set(0,0.03,1.5); d.camera.lookAt(0,0,0); });
 for (let i=1;i<=15;i++){ await p.click('#zin'); await p.waitForTimeout(250); if(i==15){ await p.waitForTimeout(2000);
   console.log(i, await p.evaluate(()=>document.getElementById('sTitle').textContent+' / '+document.getElementById('scaleRead').textContent));
   await p.evaluate(()=>{ const d=window.__dbg; d.setHUD(false);}); await p.screenshot({path:`/home/user/shots/z${i}.png`}); for (const eye of [-0.032,0.032]) { await p.evaluate((eye)=>{ const d=window.__dbg; d.controls.enabled=false; d.camera.fov=96; d.camera.aspect=1; d.camera.updateProjectionMatrix(); const c=d.camera.position.clone(); d.camera.position.set(eye, c.y*0+0.03, 1.5); d.camera.lookAt(eye,0,0); },eye); await p.waitForTimeout(500); await p.screenshot({path:`/home/user/shots/i_${eye<0?'L':'R'}.png`}); }
   await p.evaluate(()=>window.__dbg.setHUD(true)); } }
 const png=await p.evaluate(()=>window.__drawPanel()); require('fs').writeFileSync(`/home/user/shots/z_panel.png`,Buffer.from(png.split(',')[1],'base64'));
 await b.close();
})();
