// Startfenster, Stufen, Sicherheitscheck, Selbsteinschätzung und 7 Sterne (MODELL), nach dem Vorbild der Drehmaschine
import * as THREE from 'three';
import { scene, canvas, A } from './base.js';
export const STUFE = { e: 'Einsteiger', f: 'Fortgeschritten', p: 'Profi' };
export const Z = { phase: 'fenster', seite: 0, stufe: 'e', check: 'offen', ohneSchutz: 0, selbst: '', feedback: null };
const ACC = '#637d96', INK = '#1d2630', MUT = '#55636f';
const P = canvas(1000, 700); let btn = [], ctx = null;
export const panel = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.56), new THREE.MeshBasicMaterial({ map: P.t, toneMapped: false }));
panel.renderOrder = 12; scene.add(panel);
const logo = new Image(); logo.onload = () => draw(); logo.src = A.tex.logo;
const SEITEN = [
  ['So bedienst du (Controller)', ['Schalter, Ventil, Helm, Handschuhe: anzielen, Trigger.', 'Bleche und Zwingen: Trigger halten, loslassen = ablegen.', 'Stick: seitlich drehen, vor und zurück Höhe anpassen.', 'Am PC: anklicken, nochmal klicken = ablegen.']],
  ['Der Brenner', ['Greiftaste oder Trigger: Brenner aufnehmen.', 'Trigger halten = schweißen, der Controller vibriert.', 'Greiftaste: Brenner ablegen.', 'Am PC: Maus führt, Leertaste schweißt, Q/E A/D R/F.']],
  ['Deine Aufgabe', ['1 Auftragraupe, 2 Kehlnaht, 3 Kehlnaht steigend.', 'Wähle das Werkstück oben an der Tafel mit den Arbeitsschritten.', 'Erst Sicherheit, dann Bleche setzen und schweißen.', 'Ohne Helm blendet der Lichtbogen. Bis zu 7 Sterne.']]];
function wrap(g, t, x, y, w, lh) { let l = ''; for (const s of t.split(' ')) { if (g.measureText(l + s).width > w && l) { g.fillText(l, x, y); y += lh; l = ''; } l += s + ' '; } g.fillText(l, x, y); return y + lh; }
function knopf(id, x, y, w, h, text, on) { const g = P.g; btn.push({ id, x, y, w, h }); g.fillStyle = on ? ACC : '#fff'; g.fillRect(x, y, w, h); g.lineWidth = 4; g.strokeStyle = ACC; g.strokeRect(x, y, w, h);
  g.fillStyle = on ? '#fff' : ACC; g.font = `800 ${h > 80 ? 46 : 34}px 'Arial Narrow', Arial`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, x + w / 2, y + h / 2 + 2, w - 16); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; }
export function init(c) { ctx = c; draw(); }
// Lage je Phase: Fenster groß vor dem Tisch, Check rechts daneben, damit nichts verdeckt wird
function lage() { const c = Z.phase === 'check'; panel.visible = Z.phase !== 'arbeit';
  panel.position.set(c ? 0.6 : 0, c ? 1.45 : 1.34, c ? -0.85 : -0.45); panel.rotation.set(0, c ? -0.55 : 0, 0); panel.scale.setScalar(c ? 0.65 : 1); }
export function draw() {
  if (!ctx) return; const g = P.g; btn = []; lage();
  g.fillStyle = '#c3c8cd'; g.fillRect(0, 0, 1000, 700); g.fillStyle = '#eef0f1'; g.fillRect(10, 10, 980, 680); g.lineWidth = 5; g.strokeStyle = ACC; g.strokeRect(26, 26, 948, 648);
  const kopf = t => { g.fillStyle = ACC; g.font = "800 58px 'Arial Narrow', Arial"; g.fillText(t, 56, 100, 560); if (logo.width) { const k = Math.min(300 / logo.width, 90 / logo.height); g.drawImage(logo, 946 - logo.width * k, 46, logo.width * k, logo.height * k); } };
  if (Z.phase === 'fenster') { kopf('VR- WERKSTATT · Schweißen');
    const [titel, zeilen] = SEITEN[Z.seite]; g.fillStyle = INK; g.font = 'bold 40px Arial'; g.fillText(titel, 150, 180);
    g.font = '30px Arial'; let y = 235; for (const z of zeilen) y = wrap(g, z, 150, y, 720, 40) + 10;
    knopf('zurueck', 52, 270, 70, 130, '‹'); knopf('weiter', 878, 270, 70, 130, '›');
    Object.entries(STUFE).forEach(([k, t], i) => knopf('stufe:' + k, 60 + i * 298, 490, 282, 66, t, Z.stufe === k));
    knopf('skip', 60, 578, 431, 84, 'Überspringen'); knopf('start', 508, 578, 431, 84, 'Start', true);
  } else if (Z.phase === 'check') { kopf('Sicherheitscheck');
    g.font = '38px Arial'; g.fillStyle = MUT; g.fillText('Greife alles, was du vor dem Schweißen brauchst.', 56, 170, 890);
    ctx.checks().forEach(([t, ok], i) => { g.fillStyle = ok ? '#2e7450' : INK; g.font = 'bold 50px Arial'; g.fillText(ok ? '✓' : '○', 60, 260 + i * 92); g.fillText(t, 140, 260 + i * 92, 800); });
    knopf('skip', 60, 590, 880, 74, 'Überspringen (wird im Protokoll vermerkt)');
  } else if (Z.phase === 'selbst') { kopf('Wie ist deine Naht?');
    g.font = '38px Arial'; g.fillStyle = INK; wrap(g, 'Schau dir die Naht genau an und schätze sie selbst ein. Danach siehst du die Messwerte.', 56, 200, 880, 52);
    ['Gut', 'Nacharbeit', 'Ausschuss'].forEach((t, i) => knopf('selbst:' + t, 60 + i * 298, 420, 282, 120, t));
  } else if (Z.phase === 'ergebnis') { const f = Z.feedback; kopf('Dein Ergebnis');
    g.font = '96px Arial'; g.fillStyle = '#d99a00'; g.fillText('★'.repeat(f.sterne), 56, 220); const w = g.measureText('★'.repeat(f.sterne)).width; g.fillStyle = '#b8bfc6'; g.fillText('☆'.repeat(7 - f.sterne), 56 + w, 220);
    g.fillStyle = INK; g.font = 'bold 34px Arial'; g.fillText(`Sicherheit ${f.sicher}/2 · Naht ${f.naht}/3 · Arbeitsweise ${f.arbeit}/2`, 56, 285, 890);
    g.font = '34px Arial'; g.fillText(`Messung: ${f.urteil} (${f.punkte} von 100) · du: ${f.selbst}`, 56, 335, 890);
    g.fillStyle = '#2e7450'; let y = wrap(g, f.lob, 56, 405, 880, 46); g.fillStyle = '#8a5a00'; wrap(g, 'Tipp: ' + f.tipp, 56, y + 14, 880, 46);
    knopf('nochmal', 60, 578, 431, 84, 'Neuer Versuch', true); knopf('anfang', 508, 578, 431, 84, 'Zum Anfang');
  }
  P.t.needsUpdate = true;
}
export function klick(uv) { if (!uv) return; const x = uv.x * 1000, y = (1 - uv.y) * 700, b = btn.find(b => x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h); if (b) wahl(b.id); }
export function wahl(id) {
  const [a, v] = id.split(':');
  if (a === 'zurueck') Z.seite = (Z.seite + 2) % 3; if (a === 'weiter') Z.seite = (Z.seite + 1) % 3;
  if (a === 'stufe') { Z.stufe = v; ctx.stufe(); }
  if (a === 'start') Z.phase = 'check';
  if (a === 'skip') { Z.check = 'übersprungen'; Z.phase = 'arbeit'; }
  if (a === 'selbst') { Z.feedback = sterne(v); Z.phase = 'ergebnis'; ctx.abgegeben(Z.feedback); }
  if (a === 'nochmal') { Z.phase = 'arbeit'; ctx.nochmal(); }
  if (a === 'anfang') { Z.phase = 'fenster'; Z.seite = 0; Z.check = 'offen'; ctx.anfang(); }
  draw();
}
export function pruefeCheck() { if (Z.phase === 'check' && ctx.checks().every(c => c[1])) { Z.check = 'bestanden'; Z.phase = 'arbeit'; ctx.bestanden(); } draw(); }
// Sterne: Sicherheit 2 · Naht 3 · Arbeitsweise 2 (Vorschlag, hier ändern)
function sterne(selbst) {
  const r = ctx.ergebnis(), D = ctx.daten(), poren = D.noGas > 0.5;
  const urteil = poren || r.total < 50 ? 'Ausschuss' : r.total >= 80 ? 'Gut' : 'Nacharbeit';
  const s1 = [Z.check === 'bestanden' && !Z.ohneSchutz, D.noVent <= 0.5], naht = poren ? 0 : r.total >= 85 ? 3 : r.total >= 65 ? 2 : r.total >= 40 ? 1 : 0, s2 = [D.breaks === 0 && D.offSeam <= 1.5, selbst === urteil];
  const sicher = s1.filter(Boolean).length, arbeit = s2.filter(Boolean).length, schwach = [...r.crit].sort((a, b) => a.score - b.score)[0];
  const lob = sicher === 2 ? 'Du hast sicher gearbeitet.' : naht === 3 ? 'Deine Naht passt.' : s2[0] ? 'Du hast ruhig und in einem Zug gearbeitet.' : 'Du hast eine Naht gezogen.';
  const tipp = !s1[0] ? 'Mach vor dem Schweißen den ganzen Sicherheitscheck.' : !s1[1] ? 'Schalte die Absaugung ein.' : poren ? 'Öffne das Gasventil, sonst entstehen Poren.' : schwach.score < 75 ? schwach.tipp : !s2[1] ? 'Vergleiche deine Naht mit den Messwerten.' : 'Stark! Probier die nächste Stufe.';
  return { sterne: sicher + naht + arbeit, sicher, naht, arbeit, selbst, urteil, punkte: r.total, lob, tipp };
}
