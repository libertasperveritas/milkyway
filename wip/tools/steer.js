const { chromium } = require('playwright'); const path=require('path'); const T=path.resolve(__dirname,'node_modules/three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:800,height:500}});
 p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/test_steer.html'); await p.waitForFunction(()=>window.__flying && !window.__flying(),null,{timeout:120000});
 const r = await p.evaluate(async()=>{ const T=window.__t, out=[];
   const L=T.ctrl[0], R=T.ctrl[1];
   const mk=(c,h,ax,ay)=>{ c.userData.hand=h; c.userData.gp={axes:[0,0,ax,ay],buttons:[]}; c.userData.line=c.userData.line||{scale:{z:0}}; };
   const snap=()=>({f:T.nav.focus.toArray().map(v=>+v.toFixed(3)), sc:+T.nav.scale.toPrecision(4), wp:T.world.position.toArray().map(v=>+v.toFixed(3))});
   const wait=ms=>new Promise(r=>setTimeout(r,ms));
   // Ziel Zentrum
   T.flyTo('gc'); while(window.__flying()) await wait(200);
   out.push(['am Zentrum',snap()]);
   mk(L,'left',0,0); mk(R,'right',0,0);
   // linker Stick vorwärts
   mk(L,'left',0,-1); for(let i=0;i<30;i++){ T.handleGamepads(0.016);} out.push(['links vorwärts',snap()]); mk(L,'left',0,0);
   // rechter Stick: zoom hinein
   mk(R,'right',0,-1); const w0=T.world.position.toArray(); for(let i=0;i<30;i++){ T.handleGamepads(0.016);} out.push(['rechts zoom',snap()]); mk(R,'right',0,0);
   // Snap-Turn
   mk(R,'right',1,0); T.handleGamepads(0.016); out.push(['snap',[T.world.position.toArray().map(v=>+v.toFixed(3))]]);
   return out; });
 for (const x of r) console.log(JSON.stringify(x));
 await b.close();
})();
