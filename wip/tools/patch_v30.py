# Nr. 15: Endbild "Kosmisches Netz" am Ende des Fluges "Unser Universum"
p='/home/user/milkyway/wip/mw/index.html'; s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b,1)
r("function columns(meta, buf) {\n  const n = meta.count, cols = {};","function columns(meta, buf) {\n  if (meta.raw) return { raw: new Uint8Array(buf) };\n  const n = meta.count, cols = {};")
r("cosD = d.cos;","cosD = d.cos; webImgD = d.cosimg;")
r("let sdssD,","let webImgD, webImg, sdssD,")
# Aufbau im Anschluss an buildCos
r("function buildNG() {\n  if (cosD) buildCos();","""function buildWebImg() {
  const url = URL.createObjectURL(new Blob([webImgD.raw], { type: 'image/jpeg' }));
  new THREE.TextureLoader().load(url, (tex) => {
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    webImg = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false }));
    webImg.renderOrder = 15; webImg.visible = false; webImg.frustumCulled = false; scene.add(webImg);
  });
}
function updateWebImg() {
  if (!webImg) return;
  const a = 0.97 * sstep(lg(1 / 6e8), lg(1 / 1.9e9), lg(nav.scale));
  webImg.material.opacity = a; webImg.visible = a > 0.004; if (!webImg.visible) return;
  const vr = renderer.xr.isPresenting, k = vr ? 1.25 : 1;
  webImg.scale.set(k, k, 1); webImg.position.copy(nav.anchor);
  const cp = new THREE.Vector3(); (vr ? renderer.xr.getCamera() : camera).getWorldPosition(cp); cp.y = webImg.position.y; webImg.lookAt(cp);
}
function buildNG() {
  if (cosD) buildCos(); if (webImgD) buildWebImg();""")
r("  const ls = lg(nav.scale);\n","  const ls = lg(nav.scale); updateWebImg();\n")
open(p,'w').write(s)
