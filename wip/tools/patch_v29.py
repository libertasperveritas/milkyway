# Nr. 11b: Nebel-Gas einmal in 3D-Textur vorrechnen (Quest-Leistung)
p='/home/user/milkyway/wip/mw/index.html'; s=open(p).read()
i=s.index("const VOL_COMMON = `"); j=s.index("const PILLARS_FIELD")
new = r'''const VOL_NOISE = `
precision highp float;
float h31(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
float fbm(vec3 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= 0.5; } return s; }
`;
const BAKE_VS = `varying vec2 vUv; void main() { vUv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const BAKE_FS = `varying vec2 vUv; uniform float uZ; uniform float uR; vec4 field(vec3 p); void main() { gl_FragColor = field((vec3(vUv, uZ) * 2.0 - 1.0) * uR); }`;
const VOL_FS = `
precision highp float; precision highp sampler3D; varying vec3 vP; varying vec3 vRo; uniform float uAlpha; uniform float uR; uniform float uSteps; uniform sampler3D uTex;
void main() {
  vec3 ro = vRo, rd = normalize(vP - ro);
  vec3 inv = 1.0 / rd, ta = (-vec3(uR) - ro) * inv, tb = (vec3(uR) - ro) * inv, tmn = min(ta, tb);
  float t0 = max(0.0, max(tmn.x, max(tmn.y, tmn.z))), t1 = dot(vP - ro, rd);
  if (t1 <= t0) discard;
  float sc = 8.0 / uR; float L = t1 - t0, dt = L / uSteps; float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  vec3 C = vec3(0.0); float T = 1.0;
  for (int i = 0; i < 64; i++) { if (float(i) >= uSteps) break;
    vec3 p = ro + rd * (t0 + (float(i) + jit) * dt); vec4 f = texture(uTex, p / (2.0 * uR) + 0.5);
    float sg = f.a * dt * sc; C += T * f.rgb * dt * sc * (1.0 - exp(-sg)) / max(sg, 1e-4); T *= exp(-sg); if (T < 0.03) break; }
  C = 1.0 - exp(-C * 0.9); gl_FragColor = vec4(C * uAlpha, (1.0 - T) * uAlpha);
}`;
function bakeVol(R, fieldGLSL, N) {
  const rt = new THREE.WebGL3DRenderTarget(N, N, N, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
  rt.texture.wrapS = rt.texture.wrapT = rt.texture.wrapR = THREE.ClampToEdgeWrapping;
  const bm = new THREE.ShaderMaterial({ uniforms: { uZ: { value: 0 }, uR: { value: R } }, vertexShader: BAKE_VS, fragmentShader: VOL_NOISE + BAKE_FS + fieldGLSL, depthTest: false, depthWrite: false });
  const bs = new THREE.Scene(), bc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); bs.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), bm));
  const prev = renderer.getRenderTarget(), xr = renderer.xr.enabled; renderer.xr.enabled = false;
  for (let z = 0; z < N; z++) { bm.uniforms.uZ.value = (z + 0.5) / N; renderer.setRenderTarget(rt, z); renderer.render(bs, bc); }
  renderer.setRenderTarget(prev); renderer.xr.enabled = xr; bm.dispose(); return rt;
}
function mkVol(nb, c, R, fieldGLSL, steps, N) {
  const F = nebFrame(c), rt = bakeVol(R, fieldGLSL, N || 96), mat = new THREE.ShaderMaterial({ uniforms: { uAlpha: { value: 0 }, uR: { value: R }, uSteps: { value: steps || 40 }, uTex: { value: rt.texture } }, vertexShader: volVS, fragmentShader: VOL_FS, transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
  const m = new THREE.Mesh(new THREE.BoxGeometry(2 * R, 2 * R, 2 * R), mat); m.matrixAutoUpdate = false; m.matrix.makeBasis(F.e1, F.e2, F.e3).setPosition(c); m.frustumCulled = false; m.renderOrder = 1; world.add(m);
  nb.vol = m; nb.volMat = mat; nb.volRT = rt; return nb;
}
'''
s=s[:i]+new+s[j:]
s=s.replace("PILLARS_FIELD, 44);","PILLARS_FIELD, 44, 128);").replace("CRAB_FIELD, 40);","CRAB_FIELD, 40, 128);")
s=s.replace("nb.volMat.uniforms.uSteps.value = vr ? 36 : 48;","nb.volMat.uniforms.uSteps.value = vr ? 32 : 48;")
open(p,'w').write(s)
