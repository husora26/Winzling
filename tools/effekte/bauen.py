#!/usr/bin/env python3
"""Baut die Effekseer-Projekte (.efkproj) und ihre Texturen für Winzling.

Aufruf: python3 tools/effekte/bauen.py <Zielordner>
Danach exportiert der Effekseer-Exporter (1.62e) jede .efkproj nach .efk, und backen.js rendert sie zu Bildstreifen.
Einheit: 1 = Radius der Explosion. Zeit in Bildern (60 je Sekunde).
"""
import os, sys
import numpy as np
from PIL import Image

out = sys.argv[1] if len(sys.argv) > 1 else 'build'
os.makedirs(out + '/T', exist_ok=True)
rng = np.random.default_rng(7)
N = 256
yy, xx = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1
rr = np.hypot(xx, yy)

def noise(cells, octaves=4, seed=0):
    r, a, s, t = np.random.default_rng(seed), np.zeros((N, N)), 1., 0.
    for o in range(octaves):
        c = cells * 2 ** o
        g = r.random((c, c)); p = (np.arange(N) + .5) / N * c
        i = p.astype(int) % c; f = p % 1; f = f * f * (3 - 2 * f); j = (i + 1) % c
        A = g[i][:, i] * (1 - f) + g[i][:, j] * f; B = g[j][:, i] * (1 - f) + g[j][:, j] * f
        a += s * (A * (1 - f[:, None]) + B * f[:, None]); t += s; s *= .5
    return a / t

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def save(name, rgb, a):
    im = np.dstack([np.broadcast_to(rgb, (N, N, 3)), a]) if np.ndim(rgb) != 2 else np.dstack([rgb] * 3 + [a])
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('uint8'), 'RGBA').save(f'{out}/T/{name}.png')

# Rauchballen: mehrere Kugeln, von oben links beleuchtet, Rand durch Rauschen zerfressen
def ballen(name, seed, hart):
    r = np.random.default_rng(seed); h = np.full((N, N), -1.)
    for _ in range(20):
        a, d, R = r.random() * 6.28, r.random() ** .6 * .48, .2 + r.random() * .24
        q = R * R - (xx - np.cos(a) * d) ** 2 - (yy - np.sin(a) * d) ** 2
        h = np.maximum(h, np.where(q > 0, np.sqrt(np.maximum(q, 0)) + .25 * (1 - d), -1))
    n = noise(5, 5, seed)
    h2 = np.maximum(h, 0) + (n - .5) * .34
    gy, gx = np.gradient(h2 * N / 2); k = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    licht = np.clip((-gx * -.45 - gy * -.7) * -k * .55 + k * .62, 0, 1)
    a = smooth(0, .3, np.maximum(h, 0) + (n - .55) * .5) * smooth(1, .6, rr)
    save(name, .32 + .68 * licht if hart else .55 + .45 * licht, a)
ballen('rauch1', 3, True); ballen('rauch2', 11, True); ballen('staub', 5, False)
# Flamme: Rauschgrate, die nach außen ausfransen
for i, s in enumerate((21, 34)):
    n = noise(4, 5, s); grat = 1 - np.abs(noise(5, 4, s + 1) * 2 - 1)
    k = np.clip(1.15 - rr * 1.25 + (n - .5) * 1.3, 0, 1)
    v = np.clip(k * (.45 + .75 * grat ** 2), 0, 1) * smooth(1, .7, rr)
    save(f'feuer{i + 1}', np.dstack([.55 + .45 * v, .35 + .65 * v ** 1.2, .2 + .8 * v ** 2]), smooth(.04, .55, v))
save('glut', np.ones((N, N)), np.clip(1 - rr, 0, 1) ** 2.2)
save('punkt', np.ones((N, N)), np.clip(smooth(.95, .2, rr), 0, 1))
save('strahl', np.ones((N, N)), np.clip(1 - np.abs(xx), 0, 1) ** 3 * smooth(1, .1, np.abs(yy)))
save('stern', np.ones((N, N)), np.clip(np.clip(1 - rr, 0, 1) ** 4 + .9 * np.clip(1 - np.abs(xx) * 16, 0, 1) * np.clip(1 - np.abs(yy), 0, 1) ** 2 + .9 * np.clip(1 - np.abs(yy) * 16, 0, 1) * np.clip(1 - np.abs(xx), 0, 1) ** 2, 0, 1))
save('ring', np.ones((N, N)), np.exp(-((rr - .8) / .05) ** 2) + .35 * np.exp(-((rr - .7) / .12) ** 2) * (rr < .82))
w = np.arctan2(yy, xx); zack = np.zeros((N, N))
for k in range(9):
    a, l, b = rng.random() * 6.28, .55 + rng.random() * .42, .05 + rng.random() * .07
    d = np.abs((w - a + np.pi) % (2 * np.pi) - np.pi)
    zack = np.maximum(zack, np.clip(1 - d / (b * (1.6 - rr / l)).clip(1e-3), 0, 1) * smooth(l, l * .45, rr))
save('zacken', np.ones((N, N)), np.clip(zack + np.clip(1 - rr * 2.4, 0, 1) ** 1.2, 0, 1))

# ---------------- .efkproj ----------------
def tag(n, v): return f'<{n}>{v}</{n}>'
def rnd(v):   # Zahl oder (min, max)
    a, b = v if isinstance(v, tuple) else (v, v)
    return tag('Center', (a + b) / 2) + tag('Max', b) + tag('Min', a)
def vec(v): return ''.join(tag(k, rnd(c)) for k, c in zip('XYZ', v))
def farbe(c): return ''.join(tag(k, rnd(v)) for k, v in zip('RGBA', c))

def node(name, tex, n, life, size, start=(255,) * 4, end=None, every=1, offset=0, pos=None, sphere=None, vel=None, acc=None,
         rot=(0, 360), spin=0, add=False, fadein=0, fadeout=0, bill=0, stretch=None, ease=(-20, 0), kinder=''):
    cv = tag('MaxGeneration', tag('Value', n) + tag('Infinite', 'False')) + tag('Life', rnd(life)) + tag('GenerationTime', rnd(every)) + tag('GenerationTimeOffset', rnd(offset))
    x = tag('CommonValues', cv)
    if pos or vel or acc:
        x += tag('LocationValues', tag('Type', 1) + tag('PVA', tag('Location', vec(pos or (0, 0, 0))) + tag('Velocity', vec(vel or (0, 0, 0))) + tag('Acceleration', vec(acc or (0, 0, 0)))))
    if sphere is not None:
        x += tag('GenerationLocationValues', tag('EffectsRotation', 'True') + tag('Type', 1) + tag('Sphere', tag('Radius', rnd(sphere)) + tag('RotationX', rnd((-180, 180))) + tag('RotationY', rnd((-180, 180)))))
    x += tag('RotationValues', tag('Type', 1) + tag('PVA', tag('Rotation', vec((0, 0, rot))) + tag('Velocity', vec((0, 0, spin)))))
    s0, s1 = size; sx = stretch or 1
    mul = lambda v, k: tuple(q * k for q in v) if isinstance(v, tuple) else v * k
    if stretch: x += tag('ScalingValues', tag('Type', 2) + tag('Easing', tag('Start', vec((mul(s0, sx), s0, 1))) + tag('End', vec((mul(s1, sx), s1, 1))) + tag('StartSpeed', ease[0]) + tag('EndSpeed', ease[1])))
    else: x += tag('ScalingValues', tag('Type', 4) + tag('SingleEasing', tag('Start', rnd(s0)) + tag('End', rnd(s1)) + tag('StartSpeed', ease[0]) + tag('EndSpeed', ease[1])))
    x += tag('RendererCommonValues', tag('ColorTexture', f'T/{tex}.png') + tag('AlphaBlend', 2 if add else 1) +
             (tag('FadeInType', 1) + tag('FadeIn', tag('Frame', fadein)) if fadein else '') + (tag('FadeOutType', 1) + tag('FadeOut', tag('Frame', fadeout)) if fadeout else ''))
    col = tag('ColorAll', 2) + tag('ColorAll_Easing', tag('Start', farbe(start)) + tag('End', farbe(end))) if end else tag('ColorAll', 0) + tag('ColorAll_Fixed', ''.join(tag(k, v) for k, v in zip('RGBA', start)))
    x += tag('DrawingValues', tag('Type', 2) + tag('Sprite', tag('Billboard', bill) + col))
    return tag('Node', x + tag('Name', name) + tag('Children', kinder))

def projekt(name, *nodes):
    xml = f'<?xml version="1.0" encoding="utf-8"?><EffekseerProject><Root><Name>Root</Name><Children>{"".join(nodes)}</Children></Root><ToolVersion>1.62e</ToolVersion><Version>3</Version><StartFrame>0</StartFrame><EndFrame>120</EndFrame><IsLoop>False</IsLoop></EffekseerProject>'
    open(f'{out}/{name}.efkproj', 'w', encoding='utf-8').write(xml)

R = lambda v: (-v, v)
projekt('explosion',
    node('Rauch', 'rauch1', 14, (44, 60), ((.5, .7), (1.15, 1.5)), (138, 114, 96, 235), (92, 84, 80, 60), every=.6, offset=4, pos=(R(.5), (-.35, .5), R(.2)), vel=(R(.009), (-.002, .011), 0), spin=R(.7), fadein=8, fadeout=26),
    node('Rauch hell', 'rauch2', 10, (38, 54), ((.35, .5), (.9, 1.2)), (206, 178, 150, 200), (146, 134, 126, 40), every=.9, offset=6, pos=(R(.6), (-.3, .6), R(.3)), vel=(R(.007), (.006, .013), 0), spin=R(.9), fadein=8, fadeout=20),
    node('Glutball', 'rauch2', 12, (20, 32), ((.4, .55), (1.0, 1.35)), (255, 128, 34, 255), (120, 30, 12, 0), every=.3, pos=(R(.42), R(.42), R(.2)), vel=(R(.012), (-.004, .014), 0), spin=R(1.4), fadeout=12),
    node('Feuer', 'feuer1', 12, (14, 26), ((.4, .6), (1.0, 1.4)), (255, 176, 62, 255), (214, 48, 10, 0), every=.4, pos=(R(.42), R(.42), .3), vel=(R(.013), (-.004, .016), 0), spin=R(2), add=True, fadeout=9),
    node('Feuer hell', 'feuer2', 5, (10, 17), ((.35, .5), (.8, 1.05)), (255, 226, 150, 255), (255, 110, 20, 0), every=.7, pos=(R(.16), R(.16), .4), spin=R(2), add=True, fadeout=6),
    node('Kern', 'glut', 1, 9, (1.0, 2.1), (255, 240, 200, 255), (255, 140, 40, 0), pos=(0, 0, .5), add=True),
    node('Schein', 'glut', 1, 26, (1.8, 2.3), (255, 110, 30, 130), (180, 30, 0, 0), pos=(0, 0, .5), add=True),
    node('Zacken', 'zacken', 2, (6, 9), (.8, 2.0), (255, 236, 180, 255), (255, 150, 50, 0), every=1, pos=(0, 0, .5), add=True),
    node('Funken', 'punkt', 34, (20, 44), ((.05, .085), .015), (255, 214, 120, 255), (255, 80, 10, 0), every=.12, pos=(R(.1), R(.1), .5), vel=(R(.038), (-.018, .046), 0), acc=(0, -.0011, 0), add=True),
)
projekt('muendung',
    node('Zacken', 'zacken', 1, 5, (1.1, 1.7), (255, 214, 130, 255), (255, 130, 40, 0), add=True, ease=(0, 0)),
    node('Feuer', 'feuer2', 2, 5, ((.6, .8), (1.0, 1.2)), (255, 190, 90, 255), (255, 90, 20, 0), every=.5, add=True),
    node('Kern', 'glut', 1, 4, (.9, .7), (255, 250, 230, 255), (255, 200, 120, 0), add=True))
projekt('treffer',
    node('Staub', 'staub', 9, (14, 20), ((.25, .4), (.7, 1.0)), (225, 208, 184, 150), (200, 186, 168, 0), every=.25, pos=(R(.3), R(.3), 0), vel=(R(.016), R(.016), 0), spin=R(2), fadeout=8),
    node('Zacken', 'zacken', 2, (5, 8), (.6, 1.7), (255, 244, 210, 255), (255, 190, 90, 0), every=1, add=True),
    node('Ring', 'ring', 1, 11, (.3, 1.8), (255, 236, 190, 110), (255, 200, 120, 0), add=True, ease=(-30, 10)),
    node('Funken', 'punkt', 20, (9, 18), ((.07, .12), .02), (255, 232, 160, 255), (255, 130, 40, 0), every=.1, vel=(R(.06), R(.06), 0), acc=(0, -.002, 0), add=True))
projekt('staub',
    node('Wolken', 'staub', 14, (24, 34), ((.3, .45), (.8, 1.15)), (232, 216, 194, 175), (214, 200, 182, 0), every=.4, pos=(R(.45), R(.25), 0), vel=(R(.018), (-.006, .012), 0), spin=R(1.2), fadein=2, fadeout=16),
    node('Fasern', 'punkt', 16, (18, 30), ((.04, .07), .03), (240, 226, 206, 220), (240, 226, 206, 0), every=.3, vel=(R(.03), (-.006, .03), 0), acc=(0, -.0008, 0)))
projekt('funkeln',
    node('Schein', 'glut', 1, 34, (.7, 2.0), (255, 208, 110, 190), (255, 150, 40, 0), add=True, fadein=3),
    node('Ring', 'ring', 1, 24, (.2, 1.9), (255, 232, 170, 120), (255, 180, 80, 0), add=True, ease=(-30, 10)),
    node('Sterne', 'stern', 15, (18, 34), ((.24, .5), .03), (255, 246, 214, 255), (255, 190, 90, 0), every=.7, pos=(R(.35), R(.35), 0), vel=(R(.016), (-.004, .022), 0), spin=R(3), rot=0, add=True, fadein=3),
    node('Punkte', 'punkt', 22, (20, 38), ((.05, .09), .015), (255, 224, 140, 255), (255, 160, 60, 0), every=.4, vel=(R(.022), (-.006, .03), 0), acc=(0, -.0004, 0), add=True))
print('Projekte und Texturen in', out)
