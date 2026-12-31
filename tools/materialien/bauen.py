#!/usr/bin/env python3
"""Erzeugt die Material-Maker-Graphen (.ptex) aus den GLSL-Knoten und packt die Exporte für das Spiel.

  bauen.py graphen <Zielordner>            schreibt dielen.ptex, holz.ptex, teppich.ptex, putz.ptex, stoff.ptex
  bauen.py packen  <Exportordner> <assets/grafik/detail>
Dazwischen exportiert Material Maker 1.8 (läuft in Godot 4.8):
  godot --path <material-maker> -- --export-material -o <Exportordner> --size 2048 *.ptex
"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
lies = lambda n: (H / f'{n}.glsl').read_text()
def knoten(name, titel, fn, outs, x=0):
    return {'name': name, 'type': 'shader', 'node_position': {'x': x, 'y': 0}, 'parameters': {}, 'seed_int': 0,
            'shader_model': {'name': titel, 'shortdesc': titel, 'longdesc': 'Winzling: ' + titel, 'global': lies('gemeinsam') + fn, 'code': '', 'instance': '', 'inputs': [], 'parameters': [], 'outputs': outs}}
def export(name, i): return {'name': f'export_{i}', 'type': 'export', 'node_position': {'x': 400, 'y': i * 160}, 'parameters': {'size': 11, 'format': 0, 'suffix': name}}
def graph(name, titel, fn, outs, dateien):
    k = knoten('winzling_0', titel, fn, outs)
    return {'connections': [{'from': 'winzling_0', 'from_port': i, 'to': f'export_{i}', 'to_port': 0} for i in range(len(outs))], 'label': 'Graph', 'name': name, 'node_position': {'x': 0, 'y': 0}, 'parameters': {}, 'type': 'graph', 'nodes': [k] + [export(d, i) for i, d in enumerate(dateien)]}
ART = ['holz', 'teppich', 'putz', 'stoff']
if sys.argv[1] == 'graphen':
    z = pathlib.Path(sys.argv[2]); z.mkdir(parents=True, exist_ok=True)
    f = lambda s: {'type': 'f', 'f': s, 'shortdesc': 'Ausgang'}
    G = {'dielen': graph('dielen', 'Eichendielen', lies('dielen'), [{'type': 'rgb', 'rgb': 'wz_dielen($uv, 0.0).rgb', 'shortdesc': 'Farbe'}, f('wz_dielen($uv, 0.0).a')], ['dielen_farbe', 'dielen_hoehe'])}
    for a in ART: G[a] = graph(a, a.capitalize() + '-Mikrodetail', lies('details'), [f(f'wz_{a}($uv, 0.0).{c}') for c in 'xyz'], [f'{a}_hoehe', f'{a}_hell', f'{a}_rau'])
    for n, g in G.items(): (z / f'{n}.ptex').write_text(json.dumps(g, indent=1))
    print(*G)
else:
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    q, z = pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); z.mkdir(parents=True, exist_ok=True)
    N = 512
    def grau(n):
        a = np.asarray(Image.open(q / f'{n}.png').convert('RGB')).astype(float)[..., 0] / 255; s = a.shape[0] // N
        return a.reshape(N, s, N, s).mean((1, 3))
    # je Material 4 Graufelder: Gradient x | Gradient y / Helligkeit | Rauheit (getrennt, damit WebP nichts vermischt)
    STAERKE = {'holz': 5.0, 'teppich': 3.6, 'putz': 14.0, 'stoff': 2.4}
    for a in ART:
        h, b, r = (grau(f'{a}_{k}') for k in ('hoehe', 'hell', 'rau'))
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * STAERKE[a]; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * STAERKE[a]
        b = b - b.mean() + 0.5
        f = np.block([[0.5 + gx * 0.5, 0.5 + gy * 0.5], [b, r]]).clip(0, 1)
        Image.fromarray((f * 255 + 0.5).astype('uint8')).save(z / f'{a}.webp', quality=72, method=6)
        print(a, 'Gradient-Streuung', round(gx.std(), 3), round(gy.std(), 3), 'hell', round(b.std(), 3), (z / f'{a}.webp').stat().st_size // 1024, 'KB')
    d = Image.open(q / 'dielen_farbe.png').convert('RGB'); d.save(z / 'dielen.webp', quality=78, method=6); print('dielen', d.size, (z / 'dielen.webp').stat().st_size // 1024, 'KB')
