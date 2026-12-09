# Neues Sgr A*-Modell (EHT-Look) in wip/mw/index.html einbauen. Aufruf: python3 patch_sgra_neu.py <pfad/zu/index.html>
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
prev = open('/mnt/project-files/milchstrassenflug/sgra-neu/vorschau.html', encoding='utf-8').read()

# 1) Funktionen (emis, afmhot, stars, n3, hash) aus der Vorschau-Seite übernehmen
a = prev.index('float hash(vec3 p)'); b = prev.index('void main(){', a)
funcs = prev[a:b].rstrip() + '\n'

frag = '''
      precision highp float; varying vec3 vW; uniform mat4 uInv; uniform float uT; uniform float uA; uniform float uW; uniform float uSteps; uniform float uExp;
      const float SP = 1.0;
''' + funcs.replace('uT', 'uTs') + '''
      void main(){
        vec3 cam = (uInv * vec4(cameraPosition, 1.0)).xyz, w = (uInv * vec4(vW, 1.0)).xyz;
        vec3 v = normalize(w - cam), p = cam;
        float Rs = 40.0, b0 = dot(p, v), c0 = dot(p, p) - Rs * Rs;
        if (c0 > 0.0) { float D = b0 * b0 - c0; if (D < 0.0 || b0 > 0.0) discard; p += v * (-b0 - sqrt(D)); }
        float front = smoothstep(0.78, 0.5, abs(normalize(cam).y));   // von oben: Schatten ganz schwarz; von der Seite darf Gas davor leuchten
        vec3 L = cross(p, v); float h2 = dot(L, L);
        float I = 0.0; bool hole = false;
        for (int i = 0; i < 320; i++) {
          float r = length(p);
          if (r < 2.02) { hole = true; break; }
          if (r > Rs + 0.5 && dot(p, v) > 0.0) break;
          if (float(i) >= uSteps) { if (r < 3.0) hole = true; break; }
          float dt = clamp(0.06 * (r - 1.8), 0.025, r < 16.0 ? 0.4 : 1.5);
          vec3 pm = p + v * dt * 0.5; float rm = length(pm);
          vec3 v2 = normalize(v - 1.5 * h2 * pm / pow(rm, 5.0) * dt);
          I += emis(pm, normalize(v + v2)) * dt;
          vec3 pn = p + (v + v2) * 0.5 * dt;
          if (p.y * pn.y <= 0.0 && p.y != pn.y) I += diskEm(mix(p, pn, p.y / (p.y - pn.y)), v) * smoothstep(0.0, 0.25, abs(v.y));
          p = pn; v = v2;
        }
        if (hole) I *= front;
        float ex = mix(0.4, 1.0, smoothstep(0.0, 0.7, abs(normalize(cam).y)));
        float x = pow(max(I * uExp * ex, 0.0), 0.75); x = x / (1.0 + 0.25 * x) * 1.25;
        vec3 col = afmhot(x);
        if (hole) { gl_FragColor = vec4(col, uA); return; }
        col += stars(v) * (1.0 - clamp(x * 1.5, 0.0, 1.0));
        gl_FragColor = vec4(col, uA * clamp(max(col.r, max(col.g, col.b)) * 2.0, 0.0, 1.0));
      }` });
'''
# uTs = Zeit in Einheiten GM/c³ (mit Zeitraffer)
frag = frag.replace('precision highp float;', 'precision highp float; float uTs;', 1) if False else frag
i0 = s.index('    fragmentShader: `\n      precision highp float; varying vec3 vW; uniform mat4 uInv;')
i1 = s.index("      }` });", i0) + len("      }` });")
frag = frag.replace('void main(){\n        vec3 cam', 'void main(){\n        uTs = uT * uW;\n        vec3 cam', 1)
frag = frag.replace('const float SP = 1.0;\n', 'const float SP = 1.0; float uTs = 0.0;\n', 1).replace('float uTs;', '')
s = s[:i0] + '    fragmentShader: `' + frag.rstrip('\n').rsplit('}` });', 1)[0] + "}` });" + s[i1:]
s = s.replace('uSteps: { value: 260 } },   // Zeitraffer 300x', 'uSteps: { value: 260 }, uExp: { value: 1 / 0.075 } },   // Zeitraffer 300x', 1)

# 2) Ausrichtung: Blick 30° von der Drehachse (statt fast von der Kante)
old = 'n.normalize().multiplyScalar(Math.cos(0.16)).addScaledVector(v3g, Math.sin(0.16)).normalize();'
assert old in s
s = s.replace(old, 'n.normalize().multiplyScalar(Math.sin(Math.PI / 6)).addScaledVector(v3g, Math.cos(Math.PI / 6)).normalize();', 1)
s = s.replace('// Scheibe fast von der Kante: beim Ankommen einmal zum Betrachter hin um 9° kippen', '// Drehachse beim Ankommen 30° zum Betrachter geneigt (EHT: Neigung höchstens 30°)', 1)

# 3) Texte
s = s.replace("label: 'Interstellar-Ansicht'", "label: 'Schwarzes Loch'", 1)
s = s.replace("currentDest === 'sgra2' ? 'Interstellar-Ansicht'", "currentDest === 'sgra2' ? 'Schwarzes Loch'", 1)
t0 = s.index("title: 'Das Schwarze Loch Sagittarius A*', text: '", s.index("id: 'sgra3'"))
t1 = s.index("data: 'modell' }", t0)
new_txt = ("title: 'Das Schwarze Loch Sagittarius A*', text: 'So sähe das Schwarze Loch aus der Nähe aus, wenn du fast von oben darauf schaust (höchstens 30° schräg, so sehen wir es von der Erde). "
 "Die schwarze Fläche ist der Schatten, rund 66 Millionen km breit. Der Ereignishorizont darin misst 25 Millionen km, kleiner als die Bahn des Merkur. "
 "Das Gas ist keine flache Scheibe, sondern ein dicker, heißer, durchsichtiger Wulst. Er kreist im Uhrzeigersinn, innen schnell (Kepler), außen langsam. Die helle Seite ist die, die auf dich zukommt (Doppler-Effekt). "
 "Der helle Fleck ist ein Flare, der in etwa 80 Minuten umläuft. Zeitraffer: 5 Minuten pro Sekunde. Die Falschfarben sind wie im Bild des Event Horizon Telescope. "
 "Die Schwerkraft biegt das Licht, das Gas hinter dem Loch erscheint rund um den Schatten. Zieh den Blick zur Seite: Dann zieht Gas vor dem Loch vorbei.', "
 "src: 'Gemessen: Masse 4,297 Mio. Sonnenmassen (GRAVITY 2022), Ringgröße 51,8 µas und Schatten (EHT 2022), Neigung höchstens 30° und Uhrzeigersinn (EHT-Modellvergleich 2022/2024, ALMA-Flare 2017). Lichtablenkung: Schwarzschild, für jeden Bildpunkt berechnet. Modell: Form und Schlieren des Gases, Flare, Farben, Spin 0,94 (bevorzugt, nicht gemessen). ', ")
s = s[:t0] + new_txt + s[t1:]
open(p, 'w', encoding='utf-8').write(s); print('ok', len(s))
