#!/usr/bin/env python3
"""Schneidet aus längeren Geh-Aufnahmen einzelne Schritte und legt sie nach assets/audio/ (danach klang_bauen.py laufen lassen).

  schritte_schneiden.py NAME ANZAHL LÄNGE TIEFPASS AUFNAHME.mp3 [AUFNAHME.mp3 …]
  schritte_schneiden.py schritt_teppich 6 0.24 3500 t1.mp3 t2.mp3

Weicher Anfang und langes Ausklingen, damit nichts klickt; alle Varianten gleich laut."""
import math, statistics, subprocess, sys, tempfile
from pathlib import Path
import klang_bauen as k

RATE = 44100


def schritte(x, laenge):
    n = RATE // 200                                       # 5 ms
    e = [max(abs(v) for v in x[i:i + n]) for i in range(0, len(x) - n, n)]
    boden, gefunden, i = statistics.median(e), [], 2
    while i < len(e):
        if e[i] > max(boden * 5, 0.012) and e[i] > 2.5 * max(e[i - 2], boden):
            gefunden.append(max(0, i * n - int(0.012 * RATE)))
            i += int(max(laenge, 0.35) * 200)
        else:
            i += 1
    return gefunden


def rauheit(x):
    return sum(1 for a, b in zip(x, x[1:]) if a * b < 0) / len(x) * RATE / 2


def main():
    name, anzahl, laenge, tief, *quellen = sys.argv[1:]
    anzahl, laenge = int(anzahl), float(laenge)
    alle = []
    with tempfile.TemporaryDirectory() as tmp:
        for q in quellen:
            weich = f'{tmp}/w.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', q, '-ac', '1', '-af', f'highpass=f=70,lowpass=f={tief}:p=1,lowpass=f={int(tief) * 2}', weich], check=True)
            x = k.lesen(Path(weich), RATE)
            for a in schritte(x, laenge):
                y = x[a:a + int(laenge * RATE)]
                if len(y) < laenge * RATE * 0.95:
                    continue
                y = k.blenden(y, RATE, ein=0.008, aus=laenge * 0.55)
                s = k.spitze(y)
                anfang = next(i for i, v in enumerate(y) if abs(v) > 0.5 * s) / RATE
                alle.append((y, k.pegel(k.laut(y, 1 / s)), rauheit(y), anfang, s))
    print(f'{len(alle)} Schritte gefunden')
    for _, p, r, a, s in alle:
        print(f'  Spitze {s:.3f}  Pegel {p:6.1f} dB  Rauheit {r:5.0f} Hz  Anschlag nach {a * 1000:3.0f} ms')
    gut = [e for e in alle if e[3] < 0.07]                # der Anschlag muss am Anfang liegen
    m = statistics.median(math.log(max(50, e[2])) for e in gut)
    gut.sort(key=lambda e: abs(math.log(max(50, e[2])) - m))   # die einander ähnlichsten
    gut = gut[:anzahl]
    if len(gut) < anzahl:
        sys.exit(f'Nur {len(gut)} brauchbare Schritte')
    ziel = min(k.pegel(e[0]) + 20 * math.log10(k.SPITZE / e[4]) for e in gut)
    for i, e in enumerate(gut, 1):
        k.schreiben(k.laut(e[0], 10 ** ((ziel - k.pegel(e[0])) / 20)), RATE, 64, k.AUDIO / f'{name}_{i}.mp3')
    print(f'{anzahl} Varianten, Pegel {ziel:.1f} dB')


main()
