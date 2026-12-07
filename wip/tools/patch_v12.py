# v12 (Vorschau): Bildqualität in der Brille.
# 1) 1,3-fache Auflösung, wenig Randunschärfe (Foveation 0,25 statt 1)
# 2) 90 Hz, wenn die Brille es anbietet; schafft sie es nicht, automatisch zurück auf 72 Hz
# 3) helle Sterne mit sanftem Leuchten (Halo wächst mit der Helligkeit, Kern bleibt klein)
import sys
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local-floor');",
    "renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local-floor');\nconst XR_SCALE = 1.3; renderer.xr.setFramebufferScaleFactor(XR_SCALE); renderer.xr.setFoveation(0.25);")
rep("  await renderer.xr.setSession(s); vrBtn.textContent = 'VR beenden';",
    """  await renderer.xr.setSession(s); renderer.xr.setFoveation(0.25); startFps(s); vrBtn.textContent = 'VR beenden';""")
rep("let xrSession = null, desktopCam = null;", """let xrSession = null, desktopCam = null;
// Bildrate: 90 Hz versuchen, bei Ruckeln zurück auf 72 Hz
const fps = { hz: 72, t0: 0, n: 0, slow: 0, tried: false };
function startFps(s) {
  fps.hz = 72; fps.n = 0; fps.slow = 0; fps.t0 = performance.now(); fps.tried = false;
  const r = s.supportedFrameRates; if (!r || !s.updateTargetFrameRate) return;
  if ([...r].includes(90)) s.updateTargetFrameRate(90).then(() => { fps.hz = 90; fps.t0 = performance.now(); fps.n = 0; }).catch(() => {});
}
function checkFps() {
  if (!xrSession || fps.hz !== 90) return;
  fps.n++; const now = performance.now(), span = now - fps.t0;
  if (span < 3000) return;
  const rate = fps.n * 1000 / span; fps.n = 0; fps.t0 = now;
  fps.slow = rate < 82 ? fps.slow + 1 : 0;
  if (fps.slow >= 2) { fps.hz = 72; xrSession.updateTargetFrameRate(72).catch(() => {}); }
}""")
rep("function frame() {\n", "function frame() {\n  checkFps();\n")
rep("const pix = vr ? 1.5 : renderer.getPixelRatio();", "const pix = vr ? 1.5 * XR_SCALE : renderer.getPixelRatio();")
rep("uPix.value = renderer.xr.isPresenting ? 1.5 : renderer.getPixelRatio();", "uPix.value = renderer.xr.isPresenting ? 1.5 * XR_SCALE : renderer.getPixelRatio();")
# Sterne: Leuchten für helle Sterne
rep("""  varying vec3 vColor; varying float vAlpha;
  void main(){
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    // scheinbare Helligkeit""", """  varying vec3 vColor; varying float vAlpha; varying float vGlow;
  void main(){
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    // scheinbare Helligkeit""")
rep("""    gl_PointSize = clamp(3.0 * sqrt(f), 1.5, uMaxSize) * uPix;
    vAlpha = clamp(f * 3.0, uMinAlpha, 1.0) * uAlpha * (1.0 - 0.6 * unc);""", """    float base = clamp(3.0 * sqrt(f), 1.5, uMaxSize);
    vGlow = clamp(log(max(f, 1.0)) * 0.22, 0.0, 1.0);          // nur helle Sterne bekommen ein Leuchten
    gl_PointSize = base * (1.0 + 2.2 * vGlow) * uPix;
    vAlpha = clamp(f * 3.0, uMinAlpha, 1.0) * uAlpha * (1.0 - 0.6 * unc);""")
rep("""  varying vec3 vColor; varying float vAlpha;
  void main(){
    float r = length(gl_PointCoord - 0.5) * 2.0; if (r > 1.0) discard;
    float core = exp(-r * r * 7.0); float halo = exp(-r * 2.6) * 0.45;
    gl_FragColor = vec4(mix(vColor, vec3(1.0), core * 0.5), (core + halo) * vAlpha);""", """  varying vec3 vColor; varying float vAlpha; varying float vGlow;
  void main(){
    float r = length(gl_PointCoord - 0.5) * 2.0; if (r > 1.0) discard;
    float k = 1.0 + 2.2 * vGlow, rc = r * k;                  // Kern bleibt so groß wie vorher
    float core = exp(-rc * rc * 7.0); float halo = exp(-rc * 2.6) * 0.45;
    float glow = vGlow * 0.35 * exp(-r * 4.0) * (1.0 - r);    // weiches Leuchten bis zum Rand
    gl_FragColor = vec4(mix(vColor, vec3(1.0), core * 0.5), (core + halo + glow) * vAlpha);""")
open(f, 'w', encoding='utf-8').write(s)
