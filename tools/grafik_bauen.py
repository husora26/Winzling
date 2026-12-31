#!/usr/bin/env python3
"""Packt assets/grafik/** in grafik.js (window.GRAFIK), damit das Spiel ohne Server und ohne Nachladen läuft.

Aufruf: python3 tools/grafik_bauen.py
Fehlt grafik.js oder ein Teil davon, nimmt das Spiel seine eingebauten Texturen und Effekte.
"""
import base64, json, pathlib
W = pathlib.Path(__file__).resolve().parent.parent
A = W / 'assets/grafik'
def uri(p, typ): return f'data:{typ};base64,' + base64.b64encode(p.read_bytes()).decode()
TYP = {'.webp': 'image/webp', '.bin': 'application/octet-stream'}
# Bildstreifen der Effekseer-Effekte: cols × rows Bilder, s = Dauer in Sekunden, sicht = halbe Kantenlänge (1 = Radius des Effekts)
FX = {
    'explosion': dict(cols=6, rows=6, s=1.03, sicht=1.35), 'treffer': dict(cols=4, rows=4, s=0.30, sicht=0.95),
    'staub': dict(cols=4, rows=4, s=0.57, sicht=1.05), 'funkeln': dict(cols=5, rows=5, s=0.67, sicht=1.0),
    'muendung': dict(cols=4, rows=1, s=0.05, sicht=0.95),
}
out = {'v': 1, 'fx': {k: {**v, 'src': uri(A / f'fx/{k}.webp', 'image/webp')} for k, v in FX.items()}}
for teil in ('detail', 'licht'):
    d = A / teil
    if d.is_dir():
        out[teil] = {p.stem: uri(p, TYP[p.suffix]) for p in sorted(d.iterdir()) if p.suffix in TYP}
        for p in d.glob('*.json'): out[teil][p.stem] = json.loads(p.read_text())
js = '// Erzeugt von tools/grafik_bauen.py aus assets/grafik. Nicht von Hand ändern.\nwindow.GRAFIK=' + json.dumps(out, separators=(',', ':')) + ';\n'
(W / 'grafik.js').write_text(js)
print('grafik.js', len(js) // 1024, 'KB')
