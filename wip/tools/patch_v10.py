# v10 (Vorschau): dritte Stufe der Taste „Schwarzes Loch“: Interstellar-Ansicht.
# Raytracing der Lichtwege um ein nicht rotierendes Schwarzes Loch (Schwarzschild) im Fragment-Shader,
# dünne Akkretionsscheibe fast von der Kante gesehen, Hintergrundsterne werden mit abgelenkt. Modell, keine Messung.
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)

rep("e('tour'), e('gcir'), e('sgra2'));", "e('tour'), e('gcir'), e('sgra2'), e('sgra3'));")
rep("const SGRA_S1 = 1 / (2500 * AU_PC), SGRA_S2 = 1 / (0.6 * AU_PC);", "const SGRA_S1 = 1 / (2500 * AU_PC), SGRA_S2 = 1 / (0.6 * AU_PC), SGRA_S3 = 1 / (0.9 * AU_PC);")
rep("    { id: 'tour', label: 'Sternenflug',", """    { id: 'sgra3', label: 'Interstellar-Ansicht', hidden: true, focus: () => new THREE.Vector3(0, 0, 0), scale: SGRA_S3, vr: [0, 0, 1.4], cam: [0, 0.08, 1.6],
      title: 'Sagittarius A* wie im Film Interstellar', text: 'So würdest du das Schwarze Loch aus der Nähe sehen, wenn eine flache, heiße Gasscheibe es umkreist. Alle Größen folgen aus der gemessenen Masse: Der Ereignishorizont misst 25 Millionen km, der Schatten 66 Millionen km, kleiner als die Bahn des Merkur. Die Scheibe beginnt 38 Millionen km vom Zentrum und dreht sich innen in 33 Minuten einmal herum, außen langsamer (Zeitraffer: 1 Minute pro Sekunde). Die Schwerkraft biegt das Licht: Die Rückseite der Scheibe erscheint als Bogen über und unter dem Schatten, die Sterne dahinter werden verzerrt. Genau so wurde Gargantua im Film berechnet. Beim echten Sgr A* schauen wir aber fast von oben drauf und das Gas ist eine dünne, heiße Wolke, deshalb sieht das EHT-Bild wie ein Ring aus. Wie beim Film fehlt hier der Effekt, dass die auf dich zukommende Seite heller leuchtet.', src: 'Lichtablenkung: allgemeine Relativitätstheorie (Schwarzschild-Loch), hier für jeden Bildpunkt berechnet. Masse 4,297 Mio. Sonnenmassen (GRAVITY 2022), daraus Horizont, Schatten, Scheiben-Innenrand (6 GM/c²) und Umlaufzeiten. Ob es die Scheibe so gibt, ihre Neigung und Farben: Modell. Vorbild: James et al. 2015 (Interstellar).', data: 'modell' },
    { id: 'tour', label: 'Sternenflug',""")
# Tasten: S-Sterne -> Schatten (EHT) -> Interstellar -> S-Sterne
rep("if (id === 'sgra' && (currentDest === 'sgra' || currentDest === 'sgra2')) { flyTo(currentDest === 'sgra' ? 'sgra2' : 'sgra'); return; }",
    "if (id === 'sgra' && ['sgra', 'sgra2', 'sgra3'].includes(currentDest)) { flyTo({ sgra: 'sgra2', sgra2: 'sgra3', sgra3: 'sgra' }[currentDest]); return; }")
rep("if (d.id === 'sgra') return currentDest === 'sgra' ? 'Schatten zeigen' : currentDest === 'sgra2' ? 'S-Sterne zeigen' : d.label;",
    "if (d.id === 'sgra') return currentDest === 'sgra' ? 'Schatten zeigen' : currentDest === 'sgra2' ? 'Interstellar-Ansicht' : currentDest === 'sgra3' ? 'S-Sterne zeigen' : d.label;")
rep("(id === 'sgra2' && b.dataset.id === 'sgra');", "((id === 'sgra2' || id === 'sgra3') && b.dataset.id === 'sgra');")
rep("(d.id === 'sgra' && currentDest === 'sgra2') })),", "(d.id === 'sgra' && (currentDest === 'sgra2' || currentDest === 'sgra3')) })),")
rep("currentDest === 'sgra2' ? 'sgra' : currentDest));", "(currentDest === 'sgra2' || currentDest === 'sgra3') ? 'sgra' : currentDest));")
rep("  if (currentDest === 'sgra2' && !flight) return 'Zeitraffer: 1 Minute pro Sekunde';",
    "  if (currentDest === 'sgra2' && !flight) return 'Zeitraffer: 1 Minute pro Sekunde';\n  if (currentDest === 'sgra3' && !flight) return 'Zeitraffer: 1 Minute pro Sekunde';")
# Beschriftungen je nach Ansicht
rep("const L = { s, pc, range, aspect,", "const L = { when: o.when, s, pc, range, aspect,")
rep("&& (!L.ir || irFade > 0.5); L.s.visible = on;", "&& (!L.ir || irFade > 0.5) && (!L.when || L.when()); L.s.visible = on;")
notG = "when: () => currentDest !== 'sgra3'"
rep("{ color: '#ffc46b', size: 32, center: 0.5, always: true });\n  const flareLbl", "{ color: '#ffc46b', size: 32, center: 0.5, always: true, " + notG + " });\n  const flareLbl")
rep("{ color: '#b9a6ff', size: 32, center: 0.5, always: true });", "{ color: '#b9a6ff', size: 32, center: 0.5, always: true, " + notG + " });")
rep("{ color: '#fff0d0', size: 30, ang: 0.022 });", "{ color: '#fff0d0', size: 30, ang: 0.022, " + notG + " });")

# Interstellar-Kugel mit Raytracing-Shader
rep("  sgra = { g, h, stars, sp, hot, xray, flareLbl, hotLbl, north, east, HS_R, HS_P };", r"""  // Interstellar-Ansicht: Kugel (Radius 40 Rg) um das Loch, jeder Bildpunkt verfolgt seinen Lichtweg zurück
  const gMat = new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, depthTest: false,
    uniforms: { uInv: { value: new THREE.Matrix4() }, uT: { value: 0 }, uA: { value: 0 }, uW: { value: 60 / (SGRA_M * 4.9255e-6) } },   // Zeitraffer 60x, GM/c³ = 21 s
    vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `
      precision highp float; varying vec3 vW; uniform mat4 uInv; uniform float uT; uniform float uA; uniform float uW;
      float hash(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        float a = hash(vec3(i, 1.0)), b = hash(vec3(i + vec2(1, 0), 1.0)), c = hash(vec3(i + vec2(0, 1), 1.0)), d = hash(vec3(i + vec2(1, 1), 1.0));
        return mix(mix(a, b, f.x), mix(c, d, f.x), f.y); }
      vec3 stars(vec3 d){ vec3 q = d * 160.0; vec3 c = floor(q); float h = hash(c); vec3 o = q - c - 0.5; float s = smoothstep(0.12, 0.0, length(o)) * step(0.985, h);
        return vec3(s) * (0.6 + 0.8 * fract(h * 37.0)); }
      vec4 disk(vec3 p){ float r = length(p.xz); if (r < 6.0 || r > 20.0) return vec4(0.0);
        float ph = atan(p.z, p.x) - uT * uW / pow(r, 1.5);   // Kepler: Winkelgeschwindigkeit ~ r^-1,5
        float stre = 0.55 + 0.45 * n2(vec2(r * 2.2, ph * 3.0 / 3.14159 * 4.0)) * (0.6 + 0.4 * n2(vec2(r * 7.0, ph * 12.0)));
        float x = (r - 6.0) / 14.0, I = pow(1.0 - x, 2.2) * smoothstep(0.0, 0.06, x) * stre;
        vec3 col = mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.93, 0.78), pow(1.0 - x, 3.0)) * (0.35 + 2.2 * I);
        return vec4(col, clamp(0.25 + 1.6 * I, 0.0, 0.97)); }
      void main(){
        vec3 cam = (uInv * vec4(cameraPosition, 1.0)).xyz, w = (uInv * vec4(vW, 1.0)).xyz;
        vec3 v = normalize(w - cam), p = cam;
        float R = 40.0, b = dot(p, v), c = dot(p, p) - R * R;
        if (c > 0.0) { float D = b * b - c; if (D < 0.0 || b > 0.0) discard; p += v * (-b - sqrt(D)); }
        vec3 L = cross(p, v); float h2 = dot(L, L);
        vec3 acc = vec3(0.0); float a = 0.0; bool hole = false;
        for (int i = 0; i < 220; i++) {
          float r = length(p);
          if (r < 2.05) { hole = true; break; }
          if (r > R + 0.5 && dot(p, v) > 0.0) break;
          float dt = clamp(0.09 * r * (r - 1.6) / r, 0.04, 2.0);
          vec3 pm = p + v * dt * 0.5; float rm = length(pm);
          vec3 v2 = normalize(v - 1.5 * h2 * pm / pow(rm, 5.0) * dt);
          vec3 pn = p + (v + v2) * 0.5 * dt;
          if (p.y * pn.y <= 0.0 && p.y != pn.y) { vec3 q = mix(p, pn, p.y / (p.y - pn.y)); vec4 d = disk(q); acc += (1.0 - a) * d.rgb * d.a; a += (1.0 - a) * d.a; if (a > 0.97) break; }
          p = pn; v = v2;
        }
        vec3 bg = hole ? vec3(0.0) : stars(v);
        float out_a = hole ? 1.0 : max(a, max(bg.r, 0.0));
        vec3 col = acc + (1.0 - a) * bg;
        gl_FragColor = vec4(col, uA * (hole ? 1.0 : clamp(a + bg.r, 0.0, 1.0)));
        if (hole) gl_FragColor = vec4(acc, uA);
      }` });
  const garg = new THREE.Mesh(new THREE.SphereGeometry(40, 48, 32), gMat); garg.scale.setScalar(RG_AU * AU_PC); garg.renderOrder = 3; garg.frustumCulled = false; garg.visible = false; world.add(garg);
  addLabel('Schatten Ø 66 Mio. km · Ereignishorizont Ø 25 Mio. km', new THREE.Vector3(0, -9 * RG_AU * AU_PC, 0), L2, { color: '#ffe0a0', size: 30, center: 0.5, always: true, when: () => currentDest === 'sgra3' });
  addLabel('Modell: Lichtablenkung berechnet (wie im Film Interstellar)', new THREE.Vector3(0, 16 * RG_AU * AU_PC, 0), L2, { color: '#ffb070', size: 32, center: 0.5, always: true, when: () => currentDest === 'sgra3' });
  sgra = { g, h, stars, sp, hot, xray, flareLbl, hotLbl, north, east, HS_R, HS_P, garg, gMat, gOri: false };""")

rep("  sgra.g.visible = aS > 0.01; sgra.h.visible = aH > 0.01;", """  const gOn = currentDest === 'sgra3';
  sgra.g.visible = aS > 0.01; sgra.h.visible = aH > 0.01 && !gOn;
  sgra.garg.visible = gOn && aH > 0.01;
  if (sgra.garg.visible) {
    // Scheibe fast von der Kante: beim Ankommen einmal zum Betrachter hin um 9° kippen
    if (!sgra.gOri && !flight) { camera.getWorldPosition(v3g); world.worldToLocal(v3g);
      if (v3g.lengthSq() > 0) { v3g.normalize(); const up = new THREE.Vector3(0, 1, 0), n = up.clone().addScaledVector(v3g, -v3g.y);
        if (n.lengthSq() < 1e-6) n.set(0, 0, 1); n.normalize().multiplyScalar(Math.cos(0.16)).addScaledVector(v3g, Math.sin(0.16)).normalize();
        sgra.garg.quaternion.setFromUnitVectors(up, n); } sgra.gOri = true; }
    sgra.garg.updateMatrixWorld(); sgra.gMat.uniforms.uInv.value.copy(sgra.garg.matrixWorld).invert();
    sgra.gMat.uniforms.uT.value += dt; sgra.gMat.uniforms.uA.value = aH;
  } else if (!gOn) sgra.gOri = false;""")
rep("function stepSgrA(dt) {", "const v3g = new THREE.Vector3();\nfunction stepSgrA(dt) {")
open(f, 'w', encoding='utf-8').write(s)
