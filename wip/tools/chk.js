const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1200,height:720}});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'text/javascript'})});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 p.on('console',m=>{const t=m.text(); if(/error|warn|GL/i.test(t)) console.log('C:',t.slice(0,300))});
 await p.goto('file:///home/user/test_lg.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:180000});
 console.log(await p.evaluate(()=>{ const n=window.__dbg.scene; let o=[]; n.traverse(x=>{ if(x.material&&x.material.uniforms&&x.material.uniforms.uTex){const t=x.material.uniforms.uTex.value; o.push([t.minFilter,t.magFilter,t.type,t.generateMipmaps])}}); return JSON.stringify(o)}));
 await b.close(); })();
