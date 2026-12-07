# Nr. 11: Volumen-Nebel (Raymarching) – Prototyp Orion
import re
p='/home/user/milkyway/wip/mw/index.html'; s=open(p).read()

# 1) Volumen-Baustein
vol = r'''
const volVS = `varying vec3 vP; varying vec3 vRo; void main() { vP = position; vRo = (inverse(modelMatrix) * vec4(cameraPosition, 1.0)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const VOL_COMMON = `
precision highp float; varying vec3 vP; varying vec3 vRo; uniform float uAlpha; uniform float uR; uniform float uSteps;
float h31(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
float fbm(vec3 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= 0.5; } return s; }
// liefert Emission (rgb) und Extinktion (a) an Punkt p
vec4 field(vec3 p);
void main() {
  vec3 ro = vRo, rd = normalize(vP - ro);
  vec3 inv = 1.0 / rd, ta = (-vec3(uR) - ro) * inv, tb = (vec3(uR) - ro) * inv, tmn = min(ta, tb);
  float t0 = max(0.0, max(tmn.x, max(tmn.y, tmn.z))), t1 = dot(vP - ro, rd);
  if (t1 <= t0) discard;
  float L = t1 - t0, dt = L / uSteps; float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  vec3 C = vec3(0.0); float T = 1.0;
  for (int i = 0; i < 64; i++) { if (float(i) >= uSteps) break;
    vec3 p = ro + rd * (t0 + (float(i) + jit) * dt); vec4 f = field(p);
    float sg = f.a * dt; C += T * f.rgb * dt * (1.0 - exp(-sg)) / max(sg, 1e-4); T *= exp(-sg); if (T < 0.02) break; }
  gl_FragColor = vec4(C * uAlpha, (1.0 - T) * uAlpha);
}`;
function mkVol(nb, c, R, fieldGLSL, steps) {
  const F = nebFrame(c), mat = new THREE.ShaderMaterial({ uniforms: { uAlpha: { value: 0 }, uR: { value: R }, uSteps: { value: steps || 40 } }, vertexShader: volVS, fragmentShader: VOL_COMMON + fieldGLSL, transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
  const m = new THREE.Mesh(new THREE.BoxGeometry(2 * R, 2 * R, 2 * R), mat); m.matrixAutoUpdate = false; m.matrix.makeBasis(F.e1, F.e2, F.e3).setPosition(c); m.frustumCulled = false; m.renderOrder = 1; world.add(m);
  nb.vol = m; nb.volMat = mat; return nb;
}
const ORION_FIELD = `
float seg(vec3 p, vec3 a, vec3 b) { vec3 pa = p - a, ba = b - a; return length(pa - ba * clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0)); }
vec4 field(vec3 p) {
  float r2 = p.x * p.x + p.y * p.y; vec3 q = p * 0.55;
  float w = fbm(q + 3.0), w2 = fbm(q * 2.1 - 5.0);
  float zw = -1.2 - 0.09 * r2 + 1.9 * (w - 0.5);
  float s = p.z - zw, rm = 1.0 - smoothstep(4.0, 6.8, sqrt(r2) * vec2(1.0 / 1.15, 1.0 / 0.85).x);
  float shell = exp(-s * s / 0.5) * rm * (0.25 + 2.2 * w2 * w2);
  float veil = (1.0 - smoothstep(2.0, 3.6, length(p * vec3(1.0, 1.25, 1.6) - vec3(0.0, 0.0, 0.6)))) * 0.45 * fbm(q * 3.0 + 11.0);
  float gas = shell + veil;
  float bar = exp(-pow(seg(p, vec3(0.4, -1.0, -1.1), vec3(3.4, -3.0, -1.6)), 2.0) / 0.22) * (0.5 + 0.8 * w2);
  float m43 = exp(-dot(p - vec3(-0.2, 2.3, -1.0), p - vec3(-0.2, 2.3, -1.0)) / 0.3);
  float blue = (1.0 - smoothstep(0.0, 4.6, length(p - vec3(0.0, 3.6, -0.6)))) * (0.2 + 0.9 * fbm(q * 2.0 + 21.0));
  float lane = smoothstep(0.52, 0.78, fbm(p * 0.7 + 7.0)) * exp(-pow((p.z - 0.2) / 1.4, 2.0)) * smoothstep(1.2, 2.6, sqrt(r2)) * (1.0 - smoothstep(4.5, 6.5, sqrt(r2)));
  float core = exp(-r2 / 3.5), lit = 1.0 / (1.0 + dot(p, p) / 5.0);
  vec3 col = mix(vec3(1.0, 0.26, 0.38), vec3(0.4, 1.0, 0.75), clamp(core * 1.6, 0.0, 1.0)) * (0.35 + 1.5 * lit);
  vec3 em = col * gas * 0.5 + vec3(1.0, 0.95, 0.7) * bar * 0.9 + vec3(0.6, 0.8, 1.0) * m43 * 1.6 + vec3(0.25, 0.4, 1.0) * blue * 0.28;
  float ext = gas * 0.22 + bar * 0.2 + blue * 0.05 + lane * 1.2;
  return vec4(em * (1.0 - 0.8 * lane), ext);
}`;
'''
s=s.replace("const gS = (s) => gauss() * s,", vol+"const gS = (s) => gauss() * s,",1)

# 2) Orion: Gas-Punkte raus, Volumen rein
a=s.index("  mkNeb('orion', NEBPOS.orion(), 10, (add) => {")
b=s.index("    for (let k = 0; k < 700; k++) { const q = ballPt(2.4);",a)
s=s[:a]+"  const orionNb = mkNeb('orion', NEBPOS.orion(), 10, (add) => {\n"+s[b:]
# schließe Orion-Block mit Volumen
s=s.replace("""    for (const q of [[0, 0, 0], [0.12, -0.07, 0.03], [-0.1, -0.12, 0], [-0.05, 0.1, 0.02]]) add(q[0], q[1], q[2], [0.8, 0.88, 1.0], -3.2, 1);
  });""","""    for (const q of [[0, 0, 0], [0.12, -0.07, 0.03], [-0.1, -0.12, 0], [-0.05, 0.1, 0.02]]) add(q[0], q[1], q[2], [0.8, 0.88, 1.0], -3.2, 1);
  });
  mkVol(orionNb, NEBPOS.orion(), 8, ORION_FIELD, 44);""",1)

# 3) Frame-Schleife
s=s.replace("nb.mat.uniforms.uAlpha.value = a; nb.pts.visible = a > 0.005;","nb.mat.uniforms.uAlpha.value = a; nb.pts.visible = a > 0.005; if (nb.vol) { nb.volMat.uniforms.uAlpha.value = a; nb.vol.visible = a > 0.005; nb.volMat.uniforms.uSteps.value = vr ? 36 : 48; }",1)
s=s.replace("Nr. 10","Nr. 11")
open(p,'w').write(s)
