// Schweißhalle: länger, Seitenwände roter Backstein mit Fenstern, rechts hellgraue Metalltür
import * as T from 'three';
import {model,raw,tex as assetTex} from './base.js';
import {gasflasche,schatten} from './room.js';
export const HALLE={Z0:-1.35,Z1:8.6,X:6.8,H:4.0};
export async function addHalle(scene,sideMat){const {Z0,Z1,X,H}=HALLE,L=Z1-Z0,cz=(Z0+Z1)/2;
  const basic=o=>new T.MeshBasicMaterial({toneMapped:false,...o});
  const add=(geo,mat,x,y,z,ry=0)=>{const o=new T.Mesh(geo,mat);o.position.set(x,y,z);o.rotation.y=ry;scene.add(o);return o;};
  const brick=assetTex('brick_Color',1,1,true);
  const wall=(w,x,z,ry)=>{const t=brick.clone();t.repeat.set(w/1.3,H/1.3);t.needsUpdate=true;add(new T.PlaneGeometry(w,H),basic({map:t,color:0xf2efec}),x,H/2,z,ry);};
  wall(L,-X,cz,Math.PI/2);wall(L,X,cz,-Math.PI/2);wall(2*X,0,Z1,Math.PI);
  const ceil=add(new T.PlaneGeometry(2*X,L),basic({color:0xdfe2e5,side:T.DoubleSide}),0,H,cz);ceil.rotation.x=Math.PI/2;
  for(const x of [-2.2,0,2.2])for(const z of [4.6,6.8])add(new T.BoxGeometry(1.2,.04,.18),basic({color:0xffffff}),x,H-.03,z);
  for(const z of [1.5,3.8,6.1,8.3])add(new T.BoxGeometry(2*X,.18,.14),basic({color:0x9aa1a8}),0,H-.09,z);
  const tex=(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t;};
  // Fenster wie im Werkstattraum (env2.js): 1,3 x 1,9 m, grauer Rahmen, Sprossen, Wolkenhimmel, Sims
  const P=360,ww=1.3*P,wh=1.9*P;
  const win=tex(ww+32,wh+42,(g)=>{const wx=16,wy=12;g.fillStyle='#9aa3ab';g.fillRect(wx-12,wy-12,ww+24,wh+24);
    const sky=g.createLinearGradient(0,wy,0,wy+wh);for(const [o,c] of [[0,'#79aee6'],[.55,'#b9d8f3'],[.8,'#e6f1fa'],[.81,'#8aa6c4'],[1,'#a9b9c9']])sky.addColorStop(o,c);g.fillStyle=sky;g.fillRect(wx,wy,ww,wh);
    g.fillStyle='rgba(255,255,255,0.55)';for(let k=0;k<4;k++){g.beginPath();g.ellipse(wx+ww*(.15+.22*k),wy+wh*(.2+.08*(k%2)),ww*.1,wh*.045,0,0,7);g.fill();}
    g.fillStyle='#f4f6f7';for(let k=0;k<=2;k++)g.fillRect(wx+k*ww/2-6,wy,12,wh);g.fillRect(wx,wy+wh*.38-6,ww,12);g.fillRect(wx,wy+wh*.72-6,ww,12);
    g.fillStyle='#d5d9dd';g.fillRect(0,wy+wh+12,ww+32,18);});
  // Kein einfallendes Licht: flüssiger Lauf geht vor (Vorgabe 22.12.)
  for(const z of [1.7,3.5,5.3,7.1])add(new T.PlaneGeometry((ww+32)/P,(wh+42)/P),basic({map:win,transparent:true}),-X+.02,2.17,z,Math.PI/2);
  const door=tex(400,840,(g,W,Hh)=>{g.fillStyle='#c6cbcf';g.fillRect(0,0,W,Hh);g.strokeStyle='#a7adb3';g.lineWidth=6;g.strokeRect(34,40,W-68,330);g.strokeRect(34,430,W-68,360);
    g.fillStyle='#9ea4aa';g.fillRect(0,Hh-110,W,110);for(const y of [110,420,730]){g.fillStyle='#7c838a';g.fillRect(W-14,y-40,14,80);}
    g.fillStyle='#3a3f45';g.fillRect(38,430,34,100);g.fillRect(46,450,100,22);g.fillStyle='#22262a';g.beginPath();g.arc(55,505,8,0,7);g.fill();});
  add(new T.BoxGeometry(.06,2.2,1.18),basic({color:0x8d949b}),X-.02,1.1,1.95);add(new T.PlaneGeometry(1.04,2.12),basic({map:door}),X-.06,1.06,1.95,-Math.PI/2);

  // Rückwand: Verbreiterung und Streifen bis zur Decke
  for(const sx of [-1,1])add(new T.PlaneGeometry(X-4.4,3.4),sideMat,sx*(4.4+(X-4.4)/2),1.7,Z0);
  add(new T.PlaneGeometry(2*X,H-3.4),basic({color:0xcfccc6}),0,3.7,Z0);
  for(const x of [-2.95,-.45,2.05])add(new T.CylinderGeometry(.11,.11,H-3.4,8),new T.MeshStandardMaterial({color:0x9da3a8,metalness:.7,roughness:.4}),x,(H+3.4)/2,-.9);
  await werkzeug(scene,Z0);
  const pf=await raw('potted_plant_01');pf.scale.setScalar(1.2);const bb=new T.Box3().setFromObject(pf);pf.position.set(-6.35,-bb.min.y,.35);scene.add(pf); // genau EINE Pflanze, links
}
async function werkzeug(scene,Z0){
  const std=(c,r=.5,m=.6)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});
  const dark=std(0x23262a,.5,.5),steel=std(0x8d9299,.4,.8),red=std(0xa8231c,.45,.2),yel=std(0xe0a21a,.5,.2),leder=std(0x9a6a3a,.8,0),blau=std(0x2f5f9e,.5,.3),amb=std(0x3b3e42,.45,.85);
  const add=(geo,mat,x,y,z,par=scene)=>{const o=new T.Mesh(geo,mat);o.position.set(x,y,z);par.add(o);return o;};
  const bx=(w,h,d,mat,x,y,z,par)=>add(new T.BoxGeometry(w,h,d),mat,x,y,z,par);
  const poly=async(n,x,y,z,len,ry=0,flach=false)=>{const g=await raw(n);const s=new T.Box3().setFromObject(g).getSize(new T.Vector3()).toArray();const o=[0,1,2].sort((a,b)=>s[b]-s[a]);const e=i=>new T.Vector3().setComponent(i,1);
    const lang=e(o[0]),duenn=e(o[2]);const up=flach?duenn:lang,nz=flach?lang:duenn;g.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3().crossVectors(up,nz),up,nz).transpose());
    const w=new T.Group();w.add(g);w.scale.setScalar(len/s[o[0]]);w.rotation.y=ry;const b=new T.Box3().setFromObject(w),m=b.getCenter(new T.Vector3());w.position.set(x-m.x,flach?y-b.min.y:y-m.y,z-m.z);scene.add(w);};
  const schild=(txt,x)=>{const c=document.createElement('canvas');c.width=768;c.height=110;const g=c.getContext('2d');g.fillStyle='#2f4a66';g.fillRect(0,0,768,110);g.fillStyle='#fff';g.font='700 52px Arial';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,384,58,730);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;add(new T.PlaneGeometry(1.4,.2),new T.MeshBasicMaterial({map:t,toneMapped:false}),x,2.62,Z0+.06);};
  const tafel=(x)=>{bx(2.05,1.5,.04,std(0x6f757b,.8,.2),x,1.72,Z0+.03);bx(2.12,.05,.06,dark,x,2.49,Z0+.04);bx(2.12,.05,.06,dark,x,.95,Z0+.04);};
  const helm=(x,y,mat)=>{const h=new T.Group();h.position.set(x,y,Z0+.14);scene.add(h);const s=add(new T.SphereGeometry(.14,10,7,0,Math.PI),mat,0,0,-.04,h);s.scale.set(.95,1.25,.75);bx(.13,.075,.02,std(0x14180f,.08,.6),0,0,.07,h);};
  const ring=(x,y,r,t,mat,arc=Math.PI*2)=>add(new T.TorusGeometry(r,t,4,14,arc),mat,x,y,Z0+.09);
  const zwinge=(x,y)=>{bx(.025,.42,.02,steel,x,y,Z0+.08);bx(.11,.03,.03,dark,x+.05,y+.2,Z0+.08);bx(.11,.03,.03,dark,x+.05,y-.1,Z0+.08);add(new T.CylinderGeometry(.018,.022,.12,6),leder,x+.09,y-.18,Z0+.08);};
  // links: Schutzausrüstung und Spannzeug
  tafel(-5.60);schild('SCHUTZ UND SPANNEN',-5.60);
  helm(-6.35,2.2,dark);helm(-5.95,2.2,red);helm(-5.55,2.2,blau);
  for(const x of [-5.10,-4.80]){const g=await model('leather-work-gloves',.3,'y');g.position.set(x,2.0,Z0+.12);scene.add(g);}
  for(const x of [-6.40,-6.17,-5.94])zwinge(x,1.45);
  for(const x of [-5.50,-5.20]){const s=new T.Shape();s.moveTo(0,0);s.lineTo(.2,0);s.lineTo(0,.2);s.closePath();add(new T.ExtrudeGeometry(s,{depth:.035,bevelEnabled:false}),red,x,1.4,Z0+.06);} // Schweißmagnete
  bx(.36,.55,.05,leder,-4.80,1.35,Z0+.09);ring(-4.80,1.68,.09,.012,dark,Math.PI); // Lederschürze
  // rechts: Schweiß- und Nacharbeitswerkzeug
  tafel(5.60);schild('BRENNER UND NACHARBEIT',5.60);
  for(const x of [4.85,5.20]){ring(x,2.05,.14,.014,dark);ring(x,2.05,.11,.014,dark);bx(.04,.16,.04,dark,x+.13,1.94,Z0+.1);add(new T.CylinderGeometry(.02,.026,.08,6),std(0xb08d3c,.35,.9),x+.13,2.06,Z0+.1);} // MAG-Brenner mit Schlauch
  for(const x of [5.55,5.65]){ring(x+(x-5.55)*2.2,2.12,.11,.045,std(0xb87333,.35,.85));} // Drahtrollen
  for(const x of [6.20,6.40]){ // Winkelschleifer
    bx(.08,.26,.08,x<6.25?blau:yel,x,2.08,Z0+.1);const d=add(new T.CylinderGeometry(.085,.085,.012,6),std(0x5b5048,.8,.2),x,2.27,Z0+.11);d.rotation.x=Math.PI/2;bx(.12,.03,.03,dark,x+.05,2.16,Z0+.1);}
  for(const x of [4.85,5.01]){bx(.03,.3,.025,leder,x,1.42,Z0+.08);bx(.13,.035,.035,steel,x,1.58,Z0+.08);} // Schlackehämmer
  for(const x of [5.25,5.39,5.53]){bx(.05,.3,.02,leder,x,1.42,Z0+.08);bx(.045,.14,.04,steel,x,1.5,Z0+.1);} // Drahtbürsten
  await poly('pliers',5.80,1.45,Z0+.09,.3);await poly('tongue_groove_pliers',6.00,1.45,Z0+.09,.34);await poly('rusted_hacksaw',6.30,1.45,Z0+.1,.5);await poly('cross_pein_hammer',6.55,1.45,Z0+.09,.38);
  // Gasflaschen in den Ecken
  for(const x of [-6.60,-6.35,6.35,6.60]){const g=gasflasche(x,Z0+.2,scene);g.scale.y=1.15;}
  schatten(0,3.0,2.5,1.5,scene);schatten(-6.35,.35,.7,.7,scene);
  // Metalltisch in der Raummitte mit Amboss usw.
  const tz=3.0,H=.86;const platte=std(0x5d6166,.45,.8);bx(2.0,.05,1.0,platte,0,H-.025,tz);bx(1.9,.03,.9,dark,0,.25,tz);
  for(const x of [-.92,.92])for(const z of [-.42,.42]){bx(.08,H-.05,.08,dark,x,(H-.05)/2,tz+z);bx(.14,.015,.14,dark,x,.008,tz+z);}
  // Amboss: Fuß, Taille, Bahn und rundes Horn
  const a=new T.Group();a.position.set(-.3,H,tz);scene.add(a);
  bx(.34,.05,.2,amb,0,.025,0,a);bx(.24,.04,.15,amb,0,.07,0,a);bx(.14,.09,.1,amb,0,.135,0,a);bx(.42,.09,.13,amb,.02,.225,0,a);
  const horn=add(new T.ConeGeometry(.063,.24,8),amb,-.31,.225,0,a);horn.rotation.z=Math.PI/2;bx(.08,.05,.11,amb,.27,.245,0,a);
  const v=await model('metal-bench-vise',.34,'y');v.position.set(.78,H,tz+.22);scene.add(v);
  await poly('sledgehammer_01',.2,H,tz+.3,.6,1.9,true);await poly('cross_pein_hammer',-.72,H,tz+.25,.36,.5,true);await poly('tongue_groove_pliers',.25,H,tz-.2,.4,1.2,true);await poly('pliers',.45,H,tz-.05,.26,-.5,true);
  bx(.3,.012,.04,steel,.55,H+.006,tz-.3);bx(.04,.012,.22,steel,.42,H+.006,tz-.2); // Anschlagwinkel
  for(let i=0;i<4;i++)bx(.26,.012,.09,steel,-.75,H+.008+i*.013,tz-.25).rotation.y=i*.06; // Blechzuschnitte
}
