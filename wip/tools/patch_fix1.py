import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def rep(o,n):
    global s
    assert s.count(o)==1,(s.count(o),o[:80]); s=s.replace(o,n)
rep("objPts, objMat, m31Pts, m31Mat;","objPts, objMat, m31Pts, m31Mat, gcPts, gcMat;")
rep("  m31Mat = objMat.clone();","  m31Mat = objMat.clone(); gcMat = objMat.clone();")
rep("  o.add(0, 0, 0, [1.0, 0.85, 0.6], 450, 0.35); o.add(0, 0, 0, [1.0, 1.0, 0.9], 120, 0.6);\n",
    "  const gcb = cloudBuilder(); gcb.add(0, 0, 0, [1.0, 0.85, 0.6], 450, 0.35); gcb.add(0, 0, 0, [1.0, 1.0, 0.9], 120, 0.6);\n  gcPts = new THREE.Points(gcb.geo(), gcMat); gcPts.frustumCulled = false; world.add(gcPts);\n")
rep("objMat.uniforms.uH.value = Hpx; m31Mat.uniforms.uH.value = Hpx;","objMat.uniforms.uH.value = Hpx; m31Mat.uniforms.uH.value = Hpx; gcMat.uniforms.uH.value = Hpx;")
rep("objMat.uniforms.uAlpha.value = sstep(lg(1 / 8000), lg(1 / 1500), ls) * (1 - sstep(lg(1 / 60), lg(1 / 8), ls));",
    "objMat.uniforms.uAlpha.value = sstep(lg(1 / 400), lg(1 / 40), ls);\n    gcMat.uniforms.uAlpha.value = sstep(lg(1 / 8000), lg(1 / 1500), ls) * (1 - sstep(lg(1 / 300), lg(1 / 60), ls));\n    gcPts.visible = gcMat.uniforms.uAlpha.value > 0.005;")
open(p,'w',encoding='utf-8').write(s)
