#!/usr/bin/env node
// Rendert die exportierten Effekseer-Effekte (.efk) mit der Effekseer-Laufzeit im Browser zu Bildstreifen.
// Aufruf: node tools/effekte/backen.js <Ordner mit effekseer.js, effekseer.wasm und efk/> <Zielordner>
// Jeder Streifen ist ein WebP ohne Alphakanal: links Farbe (vormultipliziert, auf Schwarz), rechts die Deckung.
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const EFFEKTE = {   // cols × rows Bilder zu je px Pixeln, dauer in 1/60 s, sicht = halbe Kantenlänge des Ausschnitts
  explosion: { cols: 6, rows: 6, px: 168, dauer: 62, sicht: 1.35, start: 2 },
  muendung: { cols: 4, rows: 1, px: 128, dauer: 4, sicht: 0.95, start: 1, seeds: true },
  treffer: { cols: 4, rows: 4, px: 128, dauer: 18, sicht: 0.95, start: 1 },
  staub: { cols: 4, rows: 4, px: 128, dauer: 34, sicht: 1.05, start: 4 },
  funkeln: { cols: 5, rows: 5, px: 128, dauer: 40, sicht: 1.0, start: 3 },
};
const [src, dst] = process.argv.slice(2).map(p => path.resolve(p));
const srv = http.createServer((q, r) => {
  const f = path.join(src, decodeURIComponent(q.url.split('?')[0]));
  if (q.url === '/') { r.setHeader('content-type', 'text/html'); return r.end('<!doctype html><script src="effekseer.js"></script>'); }
  if (!f.startsWith(src) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  if (f.endsWith('.wasm')) r.setHeader('content-type', 'application/wasm');
  r.end(fs.readFileSync(f));
}).listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage();
  p.on('pageerror', e => console.error(e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`);
  const res = await p.evaluate(async EFF => {
    await new Promise((ok, no) => effekseer.initRuntime('effekseer.wasm', ok, no));
    const out = {};
    for (const [name, E] of Object.entries(EFF)) {
      const S = E.px * 2, c = document.createElement('canvas'); c.width = c.height = S;
      const gl = c.getContext('webgl2', { alpha: false, antialias: false, preserveDrawingBuffer: true }), x = effekseer.createContext();
      x.init(gl);
      const e = await new Promise((ok, no) => { const q = x.loadEffect(`efk/${name}.efk`, 1, () => ok(q), m => no(new Error(name + ': ' + m))); });
      x.setProjectionOrthographic(E.sicht * 2, E.sicht * 2, 0.1, 100);
      x.setCameraLookAt(0, 0, 10, 0, 0, 0, 0, 1, 0);
      const W = E.cols * E.px, H = E.rows * E.px, o = document.createElement('canvas'); o.width = W * 2; o.height = H;
      const g = o.getContext('2d'), n = E.cols * E.rows, tmp = document.createElement('canvas'); tmp.width = tmp.height = S; const tg = tmp.getContext('2d', { willReadFrequently: true });
      g.imageSmoothingQuality = 'high'; g.fillStyle = '#000'; g.fillRect(0, 0, W * 2, H);
      const shot = bg => { gl.disable(gl.SCISSOR_TEST); gl.viewport(0, 0, S, S); gl.clearColor(bg, bg, bg, 1); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); x.draw(); const a = new Uint8Array(S * S * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, S, S, gl.RGBA, gl.UNSIGNED_BYTE, a); return a; };
      const play = seed => { x.stopAll(); const h = x.play(e, 0, 0, 0); h.setRandomSeed(seed); };
      if (!E.seeds) { play(3); for (let i = 0; i < E.start; i++) x.update(1); }
      const BG = 102;
      for (let f = 0; f < n; f++) {
        if (E.seeds) { play(11 + f * 7); for (let i = 0; i < 3; i++) x.update(1); }
        const k = shot(0), w = shot(BG / 255), A = tg.createImageData(S, S), B = tg.createImageData(S, S);
        for (let y = 0; y < S; y++) for (let q = 0; q < S; q++) {
          const i = ((S - 1 - y) * S + q) * 4, j = (y * S + q) * 4;
          let m = 0; for (let t = 1; t < 3; t++) if (k[i + t] < k[i + m]) m = t;   // dunkelster Kanal: dort läuft nichts über
          const a = 1 - (w[i + m] - k[i + m]) / Math.min(BG, 255 - k[i + m] || 1);
          for (let t = 0; t < 3; t++) { A.data[j + t] = k[i + t]; B.data[j + t] = Math.max(0, Math.min(255, a * 255)); }
          A.data[j + 3] = B.data[j + 3] = 255;
        }
        const X = (f % E.cols) * E.px, Y = Math.floor(f / E.cols) * E.px;
        tg.putImageData(A, 0, 0); g.drawImage(tmp, X, Y, E.px, E.px);
        tg.putImageData(B, 0, 0); g.drawImage(tmp, X + W, Y, E.px, E.px);
        if (!E.seeds) x.update(E.dauer / n);
      }
      out[name] = o.toDataURL('image/webp', 0.86);
    }
    return out;
  }, EFFEKTE);
  fs.mkdirSync(dst, { recursive: true });
  for (const [n, d] of Object.entries(res)) { const buf = Buffer.from(d.split(',')[1], 'base64'); fs.writeFileSync(path.join(dst, n + '.webp'), buf); console.log(n, buf.length); }
  await b.close(); srv.close();
});
