# Nr. 11: alle Nebel als Volumen
p='/home/user/milkyway/wip/mw/index.html'; s=open(p).read()
def cut(a,b,keepb=True):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+s[j:]
# Pfadlängen-Skalierung für große Nebel
s=s.replace("float L = t1 - t0, dt = L / uSteps;","float sc = 8.0 / uR; float L = t1 - t0, dt = L / uSteps;",1)
s=s.replace("float sg = f.a * dt;","float sg = f.a * dt * sc;",1)
s=s.replace("C += T * f.rgb * dt * (1.0 - exp(-sg)) / max(sg, 1e-4);","C += T * f.rgb * dt * sc * (1.0 - exp(-sg)) / max(sg, 1e-4);",1)
# Gas-Punkte entfernen
cut("    for (let k = 0; k < 4500; k++) add(gS(2.4), gS(1.8) + 0.2","    for (let k = 0; k < 160; k++) add(2.5 + gS(1.4)")
cut("    const ca = Math.cos(0.7), sa = Math.sin(0.7)","  });\n  { const pm = objMat.clone()")
cut("    for (let k = 0; k < 6500; k++) add(gS(26), gS(17)","    for (let k = 0; k < 450; k++) add(-2 + gS(2.4)")
cut("    for (let k = 0; k < 3500; k++) add(gS(32), gS(32)","    for (let k = 0; k < 1400; k++) { const q = ballPt(1); add(q[0] * 2.2")
cut("    for (let k = 0; k < 900; k++) add(gS(5500)","  });\n  const LB = ")
fields = r'''
const PILLARS_FIELD = `
vec2 pil(vec3 o, vec2 a, vec2 b, float w0, float w1, float zc, float nz) {
  vec2 ab = b - a; float t = clamp(dot(o.xy - a, ab) / dot(ab, ab), 0.0, 1.0); vec2 c = a + ab * t + vec2(0.12 * sin(t * 9.0 + a.x), 0.0);
  float w = mix(w0, w1, t) * (1.0 + 0.3 * sin(t * 17.0 + a.y)) * (1.0 + 0.7 * (nz - 0.5));
  vec3 d3 = vec3(o.x - c.x, o.y - c.y, (o.z - zc) / 0.9); float d = length(d3) / w;
  return vec2(d, atan(d3.z, d3.x)); }
vec4 field(vec3 o) {
  float n = fbm(o * 2.5), n2 = fbm(o * 5.0 + 4.0);
  float wall = exp(-pow(o.z + 2.6 - 0.5 * (n - 0.5), 2.0) / 0.6) * exp(-(o.x * o.x / 11.5 + pow(o.y - 0.2, 2.0) / 6.5)) * (0.15 + 2.4 * n * n);
  vec3 col = mix(vec3(0.95, 0.5, 0.28), vec3(0.3, 0.85, 0.65), smoothstep(0.35, 0.75, fbm(o * 0.8 + 9.0)));
  vec3 em = col * wall * 0.8; float ext = wall * 0.4;
  float dustAcc = 0.0; vec3 rim = vec3(0.0);
  for (int k = 0; k < 3; k++) {
    vec2 a = k == 0 ? vec2(-1.1, -2.7) : k == 1 ? vec2(0.7, -2.7) : vec2(2.3, -2.7);
    vec2 b = k == 0 ? vec2(-0.55, 2.0) : k == 1 ? vec2(1.05, 0.5) : vec2(2.1, -0.7);
    float w0 = k == 0 ? 0.95 : k == 1 ? 0.8 : 0.6, w1 = k == 0 ? 0.28 : k == 1 ? 0.3 : 0.22, zc = k == 0 ? -0.3 : k == 1 ? -0.6 : -0.9;
    vec2 r = pil(o, a, b, w0, w1, zc, n2); float d = r.x;
    float inside = 1.0 - smoothstep(0.7, 1.0, d);
    float lit = smoothstep(0.1, 0.9, cos(r.y - 0.7));
    float band = exp(-pow((d - 0.95) / 0.16, 2.0));
    dustAcc += inside * 5.0; rim += vec3(1.0, 0.62, 0.28) * band * lit * 2.2 + vec3(0.32, 0.17, 0.09) * inside * 0.35;
  }
  em += rim; ext += dustAcc;
  float tip = exp(-dot(o - vec3(-0.55, 2.0, -0.3), o - vec3(-0.55, 2.0, -0.3)) / 0.2) + exp(-dot(o - vec3(1.05, 0.5, -0.6), o - vec3(1.05, 0.5, -0.6)) / 0.12);
  em += vec3(1.0, 0.45, 0.3) * tip * 0.9;
  return vec4(em, ext);
}`;
const CRAB_FIELD = `
vec4 field(vec3 o) {
  float ca = cos(0.7), sa = sin(0.7); vec3 q = vec3(o.x * ca + o.y * sa, -o.x * sa + o.y * ca, o.z);
  float ell = length(q / vec3(2.2, 1.45, 1.45));
  float f = 1.0 - abs(2.0 * fbm(o * 3.2) - 1.0); float fil = pow(f, 7.0) * smoothstep(0.15, 0.5, ell) * (1.0 - smoothstep(0.92, 1.08, ell));
  float f2 = 1.0 - abs(2.0 * fbm(o * 6.0 + 3.0) - 1.0); fil += 0.5 * pow(f2, 8.0) * smoothstep(0.3, 0.6, ell) * (1.0 - smoothstep(0.9, 1.05, ell));
  vec3 fc = mix(vec3(1.0, 0.45, 0.18), vec3(0.7, 0.95, 0.4), smoothstep(0.4, 0.7, fbm(o * 1.5 + 8.0)));
  float syn = (1.0 - smoothstep(0.0, 0.95, ell)) * (0.35 + 0.9 * fbm(o * 2.0 + 17.0));
  float wisp = exp(-pow(length(q.xy * vec2(1.0, 2.0)) - 0.4, 2.0) / 0.01) * exp(-q.z * q.z / 0.02);
  vec3 em = fc * fil * 2.4 + vec3(0.32, 0.46, 1.0) * syn * 0.9 + vec3(0.8, 0.9, 1.0) * wisp * 1.2;
  return vec4(em, fil * 0.8 + syn * 0.12);
}`;
const CARINA_FIELD = `
vec4 field(vec3 o) {
  float e = exp(-(o.x * o.x / 392.0 + o.y * o.y / 162.0 + o.z * o.z / 50.0));
  float n1 = fbm(o * 0.11), n2 = fbm(o * 0.24 + 5.0);
  float gas = e * (0.15 + 2.6 * pow(n1, 2.0)) * (0.6 + 0.8 * n2);
  float ridge = pow(1.0 - abs(2.0 * fbm(o * 0.2 + 12.0) - 1.0), 6.0) * e;
  float lane = smoothstep(0.55, 0.74, fbm(o * 0.14 + 3.0)) * exp(-o.z * o.z / 20.0) * exp(-(o.x * o.x / 500.0 + o.y * o.y / 120.0));
  vec3 col = mix(vec3(1.0, 0.3, 0.4), vec3(0.28, 0.9, 0.8), smoothstep(0.55, 0.8, n2));
  float key = exp(-dot(o, o) / 60.0);
  vec3 em = col * gas * 0.5 + vec3(0.85, 0.45, 0.25) * ridge * 2.0 + vec3(1.0, 0.8, 0.55) * key * 0.9;
  return vec4(em * (1.0 - 0.75 * lane), gas * 0.1 + ridge * 0.12 + lane * 0.35);
}`;
const TARANTULA_FIELD = `
vec4 field(vec3 o) {
  float e = exp(-(o.x * o.x + o.y * o.y) / 1300.0 - o.z * o.z / 400.0);
  float f = pow(1.0 - abs(2.0 * fbm(o * 0.07) - 1.0), 4.0), f2 = pow(1.0 - abs(2.0 * fbm(o * 0.16 + 6.0) - 1.0), 5.0);
  float gas = e * (0.12 + 1.3 * f + 0.9 * f2) * (0.5 + fbm(o * 0.1 + 2.0));
  vec3 col = mix(vec3(1.0, 0.3, 0.45), vec3(0.35, 0.9, 0.85), smoothstep(0.5, 0.8, fbm(o * 0.09 + 14.0)));
  float core = exp(-dot(o, o) / 30.0);
  vec3 em = col * gas * 0.9 + vec3(0.6, 0.75, 1.0) * core * 1.1;
  return vec4(em, gas * 0.08);
}`;
const ANTENNAE_FIELD = `
vec4 field(vec3 o) {
  vec3 q = o / 1000.0;
  float ov = exp(-(pow(o.x - 400.0, 2.0) + o.y * o.y) / 2.2e7 - o.z * o.z / 1.0e6);
  float hii = ov * pow(1.0 - abs(2.0 * fbm(q * 1.2) - 1.0), 3.0) * (0.4 + fbm(q * 2.5 + 3.0));
  float d1 = exp(-(pow(o.x + 3800.0, 2.0) + pow(o.y - 3600.0, 2.0)) / 2.2e7 - o.z * o.z / 8.0e5), d2 = exp(-(pow(o.x - 3600.0, 2.0) + pow(o.y + 3400.0, 2.0)) / 2.4e7 - o.z * o.z / 8.0e5);
  float dust = (d1 + d2 + 0.7 * ov) * smoothstep(0.5, 0.75, fbm(q * 1.6 + 9.0));
  vec3 em = vec3(1.0, 0.45, 0.65) * hii * 1.6 + vec3(0.5, 0.65, 1.0) * ov * 0.12;
  return vec4(em * (1.0 - 0.7 * dust), hii * 0.15 + dust * 0.5);
}`;
'''
s=s.replace("const ORION_FIELD",fields+"const ORION_FIELD",1)
calls = """  mkVol(NEBS.find(n => n.id === 'pillars'), NEBPOS.pillars(), 5, PILLARS_FIELD, 44);
  mkVol(crab, NEBPOS.crab(), 3, CRAB_FIELD, 40);
  mkVol(NEBS.find(n => n.id === 'carina'), NEBPOS.carina(), 40, CARINA_FIELD, 44);
  mkVol(NEBS.find(n => n.id === 'tarantula'), NEBPOS.tarantula(), 60, TARANTULA_FIELD, 44);
  mkVol(NEBS.find(n => n.id === 'antennae'), NEBPOS.antennae(), 1.2e5, ANTENNAE_FIELD, 40);
  const LB = """
s=s.replace("  const LB = ",calls,1)
open(p,'w').write(s)
