# v9 (Vorschau): echtes EHT-Bild von Sgr A* statt Modell-Ring.
# Bild selbst gerechnet aus den EHT-Messdaten 2017 (Datensatz 2022-D02-01, Tag 097, lo+hi, HOPS, normiert)
# mit eht-imaging nach der EHT-Pipeline 2022-D02-02, Mittel über mehrere Parametersätze. Bildfeld 150 µas.
# Aufruf: python patch_v9.py index.html eht.b64
import sys
f, b64f = sys.argv[1], sys.argv[2]; s = open(f, encoding='utf-8').read(); b64 = open(b64f).read().strip()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)

start = s.index("  // Ring mit drei hellen Knoten wie im EHT-Bild (Lage der Knoten: Modell)")
end = s.index("  const glowTex = tex(")
s = s[:start] + """  // Echtes EHT-Bild (Graustufen, 150 µas Bildfeld, Norden oben, Osten links), eingefärbt wie im EHT-Bild
  const ringTex = new THREE.Texture(); ringTex.colorSpace = THREE.SRGBColorSpace;
  { const img = new Image(); img.onload = () => { const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d');
      x.imageSmoothingQuality = 'high'; x.drawImage(img, 0, 0, n, n); const d = x.getImageData(0, 0, n, n);
      for (let i = 0; i < d.data.length; i += 4) { const v = Math.max(0, d.data[i] / 255 - 0.06) / 0.94;
        d.data[i] = 255 * Math.min(1, v * 1.15); d.data[i + 1] = 255 * Math.min(1, Math.max(0, v * 1.05 - 0.2)); d.data[i + 2] = 255 * Math.min(1, Math.max(0, v * 1.3 - 0.85)); d.data[i + 3] = 255 * Math.min(1, v * 1.1); }
      x.putImageData(d, 0, 0); ringTex.image = c; ringTex.needsUpdate = true; };
    img.src = 'data:image/png;base64,' + EHT_SGRA_PNG; }
  const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: ringTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
  ring.scale.setScalar(150e-6 * SGRA_D * AU_PC); ring.renderOrder = 2; h.add(ring);  // Bildfeld 150 µas
""" + s[end:]
rep("const AU_PC = 1 / 206264.8,", "const EHT_SGRA_PNG = '" + b64 + "';\nconst AU_PC = 1 / 206264.8,")
rep("addLabel('Ring: EHT-Messung (51,8 µas) · Aussehen: Modell'", "addLabel('Bild: EHT-Messdaten April 2017'")
rep("src: 'Ringgröße: EHT 2022 (Messung). Helle Knoten, Schatten und Glühen: Modell nach dem EHT-Bild.", "src: 'Bild: aus den öffentlichen EHT-Messdaten vom 7. April 2017 (EHT-Kollaboration 2022, Datensatz 2022-D02-01) mit der EHT-Software eht-imaging nachgerechnet, Mittel aus 9 Bildrechnungen. Schwarze Kugel: Modell.")
rep("Das Event Horizon Telescope hat einen leuchtenden Ring von 51,8 Mikrobogensekunden gemessen,", "Das ist das echte Bild des Event Horizon Telescope, aus seinen Messdaten berechnet: ein leuchtender Ring von 51,8 Mikrobogensekunden,")
open(f, 'w', encoding='utf-8').write(s)
