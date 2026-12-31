#!/usr/bin/env node
// Packt das in Godot berechnete Lichtgitter fürs Spiel. Aufruf: node tools/licht/packen.js <zimmer-Ordner> <licht.bin> assets/grafik/licht
// Three.js und three-mesh-bvh aus node_modules oder aus NPM_SPIEGEL (<name>-<version>.tgz/package/…).
// licht.bin: float32, je Sonde x,y,z und 4×RGB Kugelflächenfunktionen (sh0..sh3), x läuft am schnellsten, danach 8 Zusatzsonden.
// Ergebnis: gitter.bin (gzip; 7 Ebenen E r, g, b, Lampensicht, Richtung x, y, z; je Zeile als Differenzen längs x) und licht.json.
const fs = require('fs'), path = require('path'), zlib = require('zlib'), Module = require('module');
const M = process.env.NPM_SPIEGEL;
if (M) {   // 'three' auch aus dem Spiegel auflösen (three-mesh-bvh lädt es nach)
  const alt = Module._resolveFilename;
  Module._resolveFilename = function (q, ...r) { return q === 'three' ? `${M}/three-0.169.0.tgz/package/build/three.cjs` : alt.call(this, q, ...r); };
}
const THREE = require('three');
const { MeshBVH } = require(M ? `${M}/three-mesh-bvh-0.8.3.tgz/package/build/index.umd.cjs` : 'three-mesh-bvh');

const [zimmer, quelle, ziel] = process.argv.slice(2);
if (!ziel) { console.error('Aufruf: node tools/licht/packen.js <zimmer-Ordner> <licht.bin> <Zielordner>'); process.exit(1); }
const G = [80, 50, 70], SCHRITT = 0.05, MIN = [-2, 0, -1.75], N = G[0] * G[1] * G[2];
const MAX = MIN.map((v, i) => +(v + G[i] * SCHRITT).toFixed(4));
const LAMPE = new THREE.Vector3(0, 2.15, 0), LAMPE_R = 0.1, GRENZE = 1.2e6;
const lum = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b;

// Zimmer als ein Dreiecksnetz
const liste = JSON.parse(fs.readFileSync(`${zimmer}/zimmer.json`));
const pos = new Float32Array(liste.reduce((s, m) => s + m.n * 3, 0));
let o = 0;
liste.forEach((m, i) => {
  const b = fs.readFileSync(`${zimmer}/m${i}.bin`);
  pos.set(new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + m.n * 12)), o); o += m.n * 3;
});
const geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
const bvh = new MeshBVH(geo);

// Sonden lesen und nach ihrer Position einsortieren
const roh = fs.readFileSync(quelle), f = new Float32Array(roh.buffer.slice(roh.byteOffset, roh.byteOffset + roh.length));
const anzahl = f.length / 15;
if (anzahl !== N + 8 && anzahl !== N) throw new Error(`licht.bin: ${anzahl} Sonden, erwartet ${N} (+8)`);
const e = [0, 1, 2].map(() => new Float32Array(N)), dir = [0, 1, 2].map(() => new Float32Array(N)), sicht = new Float32Array(N), da = new Uint8Array(N);
let umsortiert = 0, kaputt = 0;
for (let s = 0; s < N; s++) {
  const k = s * 15, q = [0, 1, 2].map(a => (f[k + a] - MIN[a]) / SCHRITT - 0.5), c = q.map(Math.round);
  if (q.some((v, a) => Math.abs(v - c[a]) > 0.02 || c[a] < 0 || c[a] >= G[a])) throw new Error(`Sonde ${s} liegt nicht im Gitter: ${f.slice(k, k + 3)}`);
  const i = c[0] + G[0] * (c[1] + G[1] * c[2]);
  if (i !== s) umsortiert++;
  if (da[i]) throw new Error(`Sonde doppelt: ${c}`);
  da[i] = 1;
  const sh = f.subarray(k + 3, k + 15);
  if (!sh.every(Number.isFinite)) { kaputt++; continue; }
  for (let j = 0; j < 3; j++) e[j][i] = Math.max(0, 0.886227 * sh[j]);
  const l = lum(e[0][i], e[1][i], e[2][i]);
  // E(n) = E0 + 2·0.511664·(sh3·nx + sh1·ny + sh2·nz)
  [3, 1, 2].forEach((b, a) => { dir[a][i] = l > 1e-6 ? Math.max(-1, Math.min(1, 2 * 0.511664 * lum(sh[b * 3], sh[b * 3 + 1], sh[b * 3 + 2]) / l)) : 0; });
}
console.log(`Sonden: ${N}, Reihenfolge ${umsortiert ? `abweichend (${umsortiert}, nach Position einsortiert)` : 'wie erwartet'}, nicht endlich: ${kaputt}`);

// Strahlen: Gültigkeit (Sonde in einem Körper sieht Rückseiten) und Sichtbarkeit der Deckenlampe
const gueltig = new Uint8Array(N);
const richtungen = Array.from({ length: 16 }, (_, i) => { const y = 1 - (i + 0.5) / 8, r = Math.sqrt(1 - y * y), a = i * 2.399963; return new THREE.Vector3(r * Math.cos(a), y, r * Math.sin(a)); });
const lampe = [LAMPE.clone()];
for (let i = 0; i < 8; i++) lampe.push(new THREE.Vector3(i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1).normalize().multiplyScalar(LAMPE_R).add(LAMPE));
const ray = new THREE.Ray(), p = new THREE.Vector3(), t0 = Date.now();
for (let z = 0, i = 0; z < G[2]; z++) for (let y = 0; y < G[1]; y++) for (let x = 0; x < G[0]; x++, i++) {
  p.set(MIN[0] + (x + 0.5) * SCHRITT, MIN[1] + (y + 0.5) * SCHRITT, MIN[2] + (z + 0.5) * SCHRITT);
  let hinten = 0;
  for (const d of richtungen) {
    ray.origin.copy(p); ray.direction.copy(d);
    const h = bvh.raycastFirst(ray, THREE.DoubleSide);
    if (h && h.face.normal.dot(d) > 0) hinten++;
  }
  if (hinten > richtungen.length * 0.25) continue;
  gueltig[i] = 1;
  let frei = 0;
  for (const l of lampe) {
    ray.origin.copy(p); ray.direction.subVectors(l, p);
    const weit = ray.direction.length(); ray.direction.divideScalar(weit);
    const h = bvh.raycastFirst(ray, THREE.DoubleSide);
    if (!h || h.distance > weit) frei++;
  }
  sicht[i] = frei / lampe.length;
}
const nGueltig = gueltig.reduce((s, v) => s + v, 0);
console.log(`Strahlen: ${((Date.now() - t0) / 1000).toFixed(1)} s, ungültig ${N - nGueltig} Sonden (${(100 - 100 * nGueltig / N).toFixed(1)} %)`);

const felder = [...e, sicht, ...dir], schrittI = [1, G[0], G[0] * G[1]];
const koord = i => [i % G[0], Math.floor(i / G[0]) % G[1], Math.floor(i / (G[0] * G[1]))];
// Rauschen glätten (1-2-1 je Achse), nur zwischen Sonden, die sich sehen: Licht läuft so nicht durch Platten und Wände
const GLATT = 12;   // Durchgänge fürs Licht (Streuung √(12/2) ≈ 2,4 Zellen = 12 cm), die Lampensicht bekommt nur einen
const kante = [0, 1, 2].map(() => new Uint8Array(N));   // offen zum nächsten Nachbarn entlang der Achse?
const achsen = [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)];
for (let i = 0; i < N; i++) if (gueltig[i]) {
  const c = koord(i);
  for (let a = 0; a < 3; a++) {
    if (c[a] + 1 >= G[a] || !gueltig[i + schrittI[a]]) continue;
    ray.origin.set(...c.map((v, k) => MIN[k] + (v + 0.5) * SCHRITT)); ray.direction.copy(achsen[a]);
    const h = bvh.raycastFirst(ray, THREE.DoubleSide);
    kante[a][i] = !h || h.distance > SCHRITT ? 1 : 0;
  }
}
for (const feld of felder) for (let r = 0; r < (feld === sicht ? 1 : GLATT); r++) for (let a = 0; a < 3; a++) {
  const alt = feld.slice(), k = kante[a], d = schrittI[a];
  for (let i = 0; i < N; i++) {
    let s = 2 * alt[i], w = 2;
    if (k[i]) { s += alt[i + d]; w++; }
    if (i >= d && k[i - d]) { s += alt[i - d]; w++; }
    feld[i] = s / w;
  }
}
// Abstimmung fürs Spiel: Farbstich zur Hälfte zurücknehmen (das Auge gleicht ihn aus) und die dunkelsten Ecken spielbar halten
const WEISS = 0.6, GRUND = 0.32;   // dazu weiche Deckelung über dem Mittel, damit Flächen am Fenster nicht ausbleichen
{
  const m = [0, 0, 0]; for (let i = 0; i < N; i++) if (gueltig[i]) for (let k = 0; k < 3; k++) m[k] += e[k][i] / nGueltig;
  const l = lum(...m), f = m.map(v => Math.pow(l / v, WEISS));
  console.log('mittlere Farbe', m.map(v => v.toFixed(3)).join(' '), '→ Faktoren', f.map(v => v.toFixed(2)).join(' '));
  for (let i = 0; i < N; i++) for (let k = 0; k < 3; k++) e[k][i] = e[k][i] * f[k] + GRUND * l * (m[k] / l) ** (1 - WEISS);
  const knie = l * (1 + GRUND);
  for (let i = 0; i < N; i++) {
    const h = lum(e[0][i], e[1][i], e[2][i]) / knie;
    if (h > 1) { const g = (1 + (h - 1) / (1 + (h - 1) / 0.8)) / h; for (let k = 0; k < 3; k++) e[k][i] *= g; }
  }
}
// ungültige Sonden aus dem dunkelsten gefüllten Nachbarn auffüllen, sonst scheint Licht durch Platten, die dünner als das Raster sind
const voll = gueltig.slice();
let offen = []; for (let i = 0; i < N; i++) if (!voll[i]) offen.push(i);
while (offen.length) {
  const neu = [], rest = [];
  for (const i of offen) {
    const c = koord(i), nb = [];
    for (let a = 0; a < 3; a++) for (const d of [-1, 1]) if (c[a] + d >= 0 && c[a] + d < G[a] && voll[i + d * schrittI[a]]) nb.push(i + d * schrittI[a]);
    if (!nb.length) { rest.push(i); continue; }
    const hell = j => lum(e[0][j], e[1][j], e[2][j]), q = nb.reduce((m, j) => hell(j) < hell(m) ? j : m);
    for (const feld of felder) feld[i] = feld[q];
    neu.push(i);
  }
  if (!neu.length) break;
  for (const i of neu) voll[i] = 1;
  offen = rest;
}

// gemeinsamer Höchstwert (99,9 %, ohne Ausreißer) und mittlere Helligkeit über die gültigen Sonden
const werte = []; let summe = 0;
for (let i = 0; i < N; i++) if (gueltig[i]) { summe += lum(e[0][i], e[1][i], e[2][i]); werte.push(Math.max(e[0][i], e[1][i], e[2][i])); }
werte.sort((a, b) => a - b);
const emax = werte[Math.floor(werte.length * 0.999)] || 1, mittel = summe / nGueltig;

function packe(q) {   // q = Quantisierungsschritt in Stufen von 255
  const out = Buffer.alloc(7 * N);
  felder.forEach((feld, k) => {
    for (let i = 0; i < N; i += G[0]) {
      let vor = 0;
      for (let x = 0; x < G[0]; x++) {
        const v = feld[i + x], b = k < 3 ? Math.sqrt(Math.min(1, v / emax)) * 255 : k === 3 ? v * 255 : (v * 0.5 + 0.5) * 255;
        const w = Math.max(0, Math.min(255, Math.round(b / q) * q));
        out[k * N + i + x] = (w - vor) & 255; vor = w;
      }
    }
  });
  return zlib.gzipSync(out, { level: 9 });
}
let gz, q;
for (q of [1, 2, 4, 8]) { gz = packe(q); console.log(`Quantisierung ${q}: gzip ${(gz.length / 1e6).toFixed(2)} MB`); if (gz.length <= GRENZE) break; }
if (gz.length > GRENZE) console.warn('Über der Zielgröße von 1,2 MB');
fs.mkdirSync(ziel, { recursive: true });
fs.writeFileSync(path.join(ziel, 'gitter.bin'), gz);
fs.writeFileSync(path.join(ziel, 'licht.json'), JSON.stringify({ g: G, min: MIN, schritt: SCHRITT, max: MAX, emax: +emax.toFixed(4), mittel: +mittel.toFixed(4) }) + '\n');
console.log(`emax ${emax.toFixed(3)}, mittlere Helligkeit ${mittel.toFixed(3)} → ${ziel}`);
