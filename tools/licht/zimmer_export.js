#!/usr/bin/env node
// Schreibt das Demo-Zimmer als rohe Dreiecke für Godot (tools/licht/godot). Aufruf: node tools/licht/zimmer_export.js <Zielordner>
// Lädt Three.js über das CDN aus index.html, oder aus einem Ordner in der Umgebungsvariable NPM_SPIEGEL (<name>-<version>.tgz/package/…).
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http');
const W = path.resolve(__dirname, '../..'), dst = path.resolve(process.argv[2] || 'build'), M = process.env.NPM_SPIEGEL;
const srv = http.createServer((q, r) => { const f = path.join(W, q.url.split('?')[0]); if (!f.startsWith(W) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', f.endsWith('.html') ? 'text/html' : 'text/javascript'); r.end(fs.readFileSync(f)); }).listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage();
  if (M) await p.route('**/*', rt => { const u = rt.request().url(), m = u.match(/npm\/(three|three-mesh-bvh)@([\d.]+)\/(.*)/); return m ? rt.fulfill({ path: `${M}/${m[1]}-${m[2]}.tgz/package/${m[3]}`, contentType: 'text/javascript' }) : u.startsWith('http://127') ? rt.continue() : rt.abort(); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?debug=1`);
  await p.waitForFunction(() => window.__winzling, null, { timeout: 60000 });
  await p.waitForTimeout(4000);   // Dielen aus grafik.js laden asynchron, ihre Farbe zählt für den Farbabglanz
  const meshes = await p.evaluate(() => {
    const { getDemoWorld, THREE } = window.__winzling, root = getDemoWorld().root, out = [];
    root.updateWorldMatrix(true, true);
    const mittel = map => {   // mittlere Farbe einer Textur (linear)
      const c = document.createElement('canvas'); c.width = c.height = 1; const g = c.getContext('2d'); g.drawImage(map.image, 0, 0, 1, 1);
      const d = g.getImageData(0, 0, 1, 1).data; return new THREE.Color().setRGB(d[0] / 255, d[1] / 255, d[2] / 255, THREE.SRGBColorSpace);
    };
    root.traverse(m => {
      if (!m.isMesh || !m.material.isMeshStandardMaterial) return;
      for (let q = m; q; q = q.parent) if (!q.visible) return;
      const g = (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()).applyMatrix4(m.matrixWorld), n = g.attributes.position.count, box = new THREE.Box3().setFromBufferAttribute(g.attributes.position);
      const c = m.material.color.clone(); if (m.material.map && !g.attributes.color) c.copy(mittel(m.material.map));
      const col = new Float32Array(n * 3), v = g.attributes.color;
      for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) col[i * 3 + k] = (v ? v.array[i * v.itemSize + k] : 1) * c.toArray()[k];
      const b64 = a => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); };
      out.push({ n, min: box.min.toArray(), max: box.max.toArray(), pos: b64(g.attributes.position.array), nor: b64(g.attributes.normal.array), col: b64(col), vorhang: m.geometry.attributes.position.count === 623 });
    });
    return out;
  });
  fs.mkdirSync(dst, { recursive: true });
  const idx = meshes.map((m, i) => { fs.writeFileSync(`${dst}/m${i}.bin`, Buffer.concat(['pos', 'nor', 'col'].map(k => Buffer.from(m[k], 'base64')))); return { n: m.n, min: m.min, max: m.max, vorhang: m.vorhang }; });
  fs.writeFileSync(`${dst}/zimmer.json`, JSON.stringify(idx));
  console.log(idx.length, 'Körper,', idx.reduce((s, m) => s + m.n / 3, 0), 'Dreiecke');
  await b.close(); srv.close();
});
