import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep("vec4 disk(vec3 p){","vec4 disk(vec3 p, vec3 rv){")
rep("        vec3 col = mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.93, 0.78), pow(1.0 - x, 3.0)) * (0.35 + 2.2 * I);\n        return vec4(col, clamp(0.25 + 1.6 * I, 0.0, 0.97)); }",
"""        vec3 col = mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.93, 0.78), pow(1.0 - x, 3.0)) * (0.35 + 2.2 * I);
        // Doppler-Effekt und Gravitations-Rotverschiebung: die auf uns zukommende Seite leuchtet heller und bläulicher
        vec3 vel = normalize(vec3(-p.z, 0.0, p.x)) / sqrt(r);
        float g = clamp(sqrt(max(1.0 - 2.0 / r, 0.05)) / (1.0 - dot(vel, -rv)), 0.35, 1.9);
        col *= clamp(pow(g, 3.0), 0.12, 2.6); col = mix(col * vec3(1.0, 0.62, 0.42), col * vec3(0.88, 1.0, 1.18), smoothstep(0.55, 1.35, g));
        return vec4(col, clamp(0.25 + 1.6 * I, 0.0, 0.97)); }""")
rep("uniform float uW;","uniform float uW; uniform float uSteps;")
rep("uW: { value: 300 / (SGRA_M * 4.9255e-6) } },","uW: { value: 300 / (SGRA_M * 4.9255e-6) }, uSteps: { value: 260 } },")
rep("vec3 acc = vec3(0.0); float a = 0.0; bool hole = false;","vec3 acc = vec3(0.0); float a = 0.0; bool hole = false, esc = false; float rmin = 1e3;")
rep("        for (int i = 0; i < 220; i++) {\n          float r = length(p);\n          if (r < 2.05) { hole = true; break; }\n          if (r > R + 0.5 && dot(p, v) > 0.0) break;",
    "        for (int i = 0; i < 300; i++) {\n          float r = length(p); rmin = min(rmin, r);\n          if (r < 2.05) { hole = true; break; }\n          if (r > R + 0.5 && dot(p, v) > 0.0) { esc = true; break; }\n          if (float(i) >= uSteps) { if (r < 3.4) hole = true; else esc = true; break; }")
rep("vec4 d = disk(q);","vec4 d = disk(q, v);")
rep("if (a > 0.97) break; }","if (a > 0.97) { esc = true; break; } }")
rep("        vec3 bg = hole ? vec3(0.0) : stars(v) * smoothstep(3.0, 3.9, rmin);","        if (!hole && !esc) hole = true;\n        if (!hole) acc += vec3(1.0, 0.83, 0.58) * 0.55 * exp(-pow((rmin - 3.1) / 0.1, 2.0)) * (1.0 - a);   // Photonenring\n        vec3 bg = hole ? vec3(0.0) : stars(v) * smoothstep(3.0, 3.9, rmin);")
rep("Wie beim Film fehlt hier der Effekt, dass die auf dich zukommende Seite heller leuchtet.","Die auf dich zukommende Seite der Scheibe leuchtet heller und bläulicher (Doppler-Effekt), die abgewandte dunkler und röter.")
rep("    sgra.gMat.uniforms.uT.value += dt; sgra.gMat.uniforms.uA.value = aH;",
"""    sgra.gMat.uniforms.uT.value += dt; sgra.gMat.uniforms.uA.value = aH;
    { // adaptive Qualität: in der Brille Schrittzahl der Strahlverfolgung an die Bildzeit anpassen
      const u = sgra.gMat.uniforms.uSteps; if (renderer.xr.isPresenting) { sgra.ema = (sgra.ema || dt) * 0.92 + dt * 0.08; const bud = 1 / 80;
        if (sgra.ema > bud * 1.15) u.value = Math.max(110, u.value * 0.96); else if (sgra.ema < bud * 0.9) u.value = Math.min(260, u.value * 1.01); } else u.value = 260; }""")
open(p,'w').write(s)
