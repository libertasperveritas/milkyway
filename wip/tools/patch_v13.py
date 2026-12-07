# v13: Versionsangabe (damit man auf der Quest sieht, welcher Stand läuft) und Korrektur des Sprungs beim Zoomen am Zentrum.
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read(); VER = sys.argv[2]
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("<h1>Milchstraßenflug</h1>", "<h1>Milchstraßenflug <small id=\"ver\" style=\"font:400 11px var(--font-ui);opacity:.6;margin-left:6px\"></small></h1>")
rep("const XR_SCALE = 1.3;", "const APP_VERSION = '" + VER + "'; document.getElementById('ver').textContent = 'Stand ' + APP_VERSION;\nconst XR_SCALE = 1.3;")
rep("px.fillText('Milchstraßenflug', 30, 56);", "px.fillText('Milchstraßenflug', 30, 56); px.fillStyle = '#6b7590'; px.font = '400 20px \"IBM Plex Mono\", monospace'; px.fillText(APP_VERSION, 372, 56); px.fillStyle = '#e4e8f3';")
# Sprung beim Zoomen am Zentrum: erst Anker auf die aktuelle Lage von Sgr A* setzen, dann Fokus auf 0 (Bild bleibt unverändert)
rep("if (gcz) { nav.focus.set(0, 0, 0); applyNav(); }", "if (gcz && nav.focus.lengthSq() > 1e-12) { nav.anchor.copy(world.position); nav.focus.set(0, 0, 0); applyNav(); }")

# Automatisch neu laden, wenn auf dem Server eine neuere Fassung liegt (die Quest hält die App beim Zurückkehren oft im Speicher)
rep("const XR_SCALE = 1.3;", """const XR_SCALE = 1.3;
(function autoUpdate() {
  let etag = null, busy = false;
  const head = () => fetch(location.pathname, { method: 'HEAD', cache: 'no-store' }).then(r => r.headers.get('etag') || r.headers.get('last-modified')).catch(() => null);
  head().then(e => { etag = e; });
  const check = async () => { if (busy || !etag || (typeof xrSession !== 'undefined' && xrSession)) return; busy = true; const e = await head(); busy = false; if (e && e !== etag) location.reload(); };
  document.addEventListener('visibilitychange', () => { if (!document.hidden) check(); });
  setInterval(check, 120000);
})();""")
open(f, 'w', encoding='utf-8').write(s)
