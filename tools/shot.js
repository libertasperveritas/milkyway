const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs'); const T=path.resolve(__dirname,'node_modules/three');
const OUT=process.argv[2]||'/home/user/motor/shots';
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:1400,height:820}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.route('https://cdn.jsdelivr.net/npm/three@0.160.0/**',r=>{const rel=r.request().url().split('three@0.160.0/')[1]; r.fulfill({path:path.join(T,rel),contentType:'application/javascript'});});
 await p.route('https://fonts.googleapis.com/**',r=>r.fulfill({body:'',contentType:'text/css'}));
 await p.goto('file:///home/user/motor/app/index.html'); await p.waitForFunction(()=>window.__api,null,{timeout:30000}); await p.waitForTimeout(1500);
 const shot=async n=>{await p.waitForTimeout(700); await p.screenshot({path:`${OUT}/${n}.png`}); console.log('shot',n)};
 const st=async n=>{const u=await p.evaluate(()=>window.__stereo()); fs.writeFileSync(`${OUT}/${n}.png`,Buffer.from(u.split(',')[1],'base64')); console.log('stereo',n)};
 await shot('1_start'); await st('1_start_stereo');
 // 3 Teile richtig, 1 falsch
 await p.evaluate(()=>{const A=window.__api; A.pickPart(A.PARTS[0]);}); await p.waitForFunction(()=>!window.__api.busy());
 await p.evaluate(()=>{const A=window.__api; A.pickPart(A.PARTS[4]);});
 for (const i of [1,2,3]) { await p.evaluate(i=>window.__api.pickPart(window.__api.PARTS[i]),i); await p.waitForFunction(()=>!window.__api.busy()); }
 await shot('2_bau');
 await p.evaluate(()=>window.__api.autoBuild()); await shot('3_montiert');
 await p.evaluate(()=>{const A=window.__api; A.toggleBridge('h1'); A.toggleBridge('h2'); const c=A.cables; for (const [k,s] of [[0,'U1'],[1,'V1'],[2,'W1'],[3,'PE']]) { A.pickCable(c[k]); A.pickStud(s);} A.pickCable(c[0]);});
 await shot('4_anschluss'); await st('4_anschluss_stereo');
 await p.evaluate(()=>{const A=window.__api; A.pickCable(A.cables[0]); A.S.sel=null; A.finishConnect(); A.S.fault='iso'; A.S.faultFixed=false;
   A.setMode('R'); A.probe('PEz'); A.probe('G'); A.probe('U1'); A.probe('V1'); A.probe('V1'); A.probe('W1'); A.probe('W1'); A.probe('U1');
   A.setMode('ISO'); A.probe('U1'); A.probe('G'); A.probe('V1'); A.probe('G'); A.probe('W1'); A.probe('G'); A.dirty();});
 await shot('5_pruefen'); console.log(await p.evaluate(()=>JSON.stringify(window.__api.S.prot)));
 await p.evaluate(()=>{const A=window.__api; A.S.faultMenu=true; A.dirty();}); await shot('6_fehlermenue');
 await p.evaluate(()=>{const A=window.__api; A.repair('iso'); A.setMode('R'); A.probe('PEz'); A.probe('G'); A.probe('U1'); A.probe('V1'); A.probe('V1'); A.probe('W1'); A.probe('W1'); A.probe('U1');
   A.setMode('ISO'); A.probe('U1'); A.probe('G'); A.probe('V1'); A.probe('G'); A.probe('W1'); A.probe('G'); A.toInbetrieb(); A.S.phaseFault=true; A.pickLid();});
 await p.waitForFunction(()=>!window.__api.busy());
 await p.evaluate(()=>{window.__api.toggleMain();}); await p.waitForTimeout(2500); await shot('7_betrieb');
 await st('7_betrieb_stereo');
 console.log(await p.evaluate(()=>{const A=window.__api; const r=[A.rotationCW()]; A.answerDir(false); A.toggleMain(); A.swapPhases(); A.toggleMain(); r.push(A.rotationCW()); return JSON.stringify(r);}));
 await p.waitForTimeout(2000); await p.evaluate(()=>window.__api.answerDir(true)); await shot('8_fertig');
 console.log('errors',JSON.stringify(errs.filter(e=>!/GL Driver|ReadPixels|fonts/.test(e)))); await b.close();
})();
