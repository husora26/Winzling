#!/usr/bin/env python3
"""Baut die Klänge von Winzling (docs/SPEC-klang.md). Nur Standardbibliothek, braucht ffmpeg und ffprobe.

  klang_bauen.py --platzhalter          kurze Sinus- und Rauschklänge nach assets/audio/*.mp3 (statt echter Aufnahmen)
  klang_bauen.py --aufbereiten          assets/audio/roh/*.mp3 schneiden, angleichen, nach assets/audio/*.mp3
  klang_bauen.py                        assets/audio/klang.json + *.mp3 zu klang.js packen
  klang_bauen.py --einzeldatei [ZIEL]   zusätzlich alles in eine HTML-Datei (Standard: dist/winzling.html)
"""
import argparse, array, base64, json, math, re, subprocess, sys, tempfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
AUDIO = WURZEL / 'assets' / 'audio'
ROH = AUDIO / 'roh'
TABELLE = AUDIO / 'klang.json'
HOECHSTENS = 3_500_000                       # Byte für klang.js
FORMAT = {'sfx': (64, 44100), 'raum': (64, 44100), 'musik': (80, 44100), 'sprache': (48, 24000)}   # kbit/s, Hz; immer Mono
LUFS = {'raum': -30.0, 'musik': -18.0, 'sprache': -17.0}   # Effekte: Spitze −1 dBFS
SPITZE = 10 ** (-1 / 20)
RAND = 0.1                                   # zyklische Verlängerung der Schleifen (Sekunden je Seite)
MP3_SPIEL = 0.08                             # Vor- und Nachlauf des MP3-Encoders, zählt nicht zur Länge


class Fehler(Exception):
    pass


def lauf(befehl, eingabe=None):
    r = subprocess.run(befehl, input=eingabe, capture_output=True)
    if r.returncode:
        raise Fehler(f'{befehl[0]}: {r.stderr.decode(errors="replace").strip()[-400:]}')
    return r


def dateien(key, e):
    n = e.get('var', 1)
    return [key] if n == 1 else [f'{key}_{i}' for i in range(1, n + 1)]


def tabelle_lesen():
    return json.loads(TABELLE.read_text(encoding='utf-8'))


def tabelle_schreiben(t):
    zeilen = [f'  {json.dumps(k)}: {json.dumps(e, ensure_ascii=False)}' for k, e in t.items()]
    TABELLE.write_text('{\n' + ',\n'.join(zeilen) + '\n}\n', encoding='utf-8')


# ---------- Signale ----------
def lesen(pfad, rate):
    roh = lauf(['ffmpeg', '-v', 'error', '-i', str(pfad), '-vn', '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-']).stdout
    x = array.array('f')
    x.frombytes(roh[:len(roh) // 4 * 4])
    if not x:
        raise Fehler(f'{pfad.name}: keine Tonspur')
    return x


def schreiben(x, rate, kbit, ziel):
    lauf(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(rate), '-ac', '1', '-i', '-', '-map_metadata', '-1',
          '-c:a', 'libmp3lame', '-b:a', f'{kbit}k', str(ziel)], x.tobytes())


def schreiben_spitze(x, rate, kbit, ziel):
    """Effekte: MP3 verschiebt die Spitze, deshalb nachmessen, nachziehen und den besten von vier Versuchen nehmen"""
    f = SPITZE / spitze(x)
    best = None
    for _ in range(4):
        schreiben(laut(x, f), rate, kbit, ziel)
        ist = spitze(lesen(ziel, rate))
        ab = abs(20 * math.log10(ist / SPITZE))
        if best is None or ab < best[0]:
            best = (ab, ziel.read_bytes())
        if ab <= 0.3:
            break
        f *= SPITZE / ist
    ziel.write_bytes(best[1])


def spitze(x):
    return max(max(x), -min(x))


def laut(x, faktor):
    return array.array('f', (v * faktor for v in x))


def grenzen(x, schwelle):
    """erstes und letztes Sample über der Schwelle"""
    a = next((i for i, v in enumerate(x) if abs(v) > schwelle), None)
    if a is None:
        return 0, len(x)
    b = next(i for i in range(len(x) - 1, -1, -1) if abs(x[i]) > schwelle)
    return a, b + 1


def blenden(x, rate, ein=0.005, aus=0.005):
    n, m = min(len(x), int(ein * rate)), min(len(x), int(aus * rate))
    for i in range(n):
        x[i] *= i / n
    for i in range(m):
        x[-1 - i] *= i / m
    return x


def lautheit(x, rate):
    """integrierte Lautheit in LUFS; kurze Klänge werden zum Messen wiederholt"""
    probe = x * max(1, math.ceil(3 * rate / len(x)))
    text = lauf(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(rate), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                probe.tobytes()).stderr.decode(errors='replace')
    werte = re.findall(r'I:\s*(-?[\d.]+) LUFS', text)
    return float(werte[-1]) if werte else -70.0


def angleichen(x, rate, ziel):
    ist = lautheit(x, rate)
    if ist <= -69:                            # nicht messbar: nach Spitze
        return laut(x, SPITZE / spitze(x))
    y = laut(x, 10 ** ((ziel - ist) / 20))
    if spitze(y) > SPITZE:                    # Spitzen weich begrenzen (Sample für Sample, die Schleifennaht bleibt)
        k = 0.6
        for i, v in enumerate(y):
            if abs(v) > k:
                y[i] = math.copysign(k + (SPITZE - k) * math.tanh((abs(v) - k) / (SPITZE - k)), v)
    return y


def schleife(x, rate, laenge):
    """Ende weich in den Anfang blenden (gleich laut), dann an beiden Rändern zyklisch um 0,1 s verlängern"""
    a, b = grenzen(x, 1e-4)                   # nur die digitale Stille des Encoders, nie mehr als 0,1 s je Seite
    r = int(RAND * rate)
    x = x[min(a, r):max(b, len(x) - r)][:int(laenge * rate)]
    f = min(r, len(x) // 4)
    y = x[:len(x) - f]
    for i in range(f):
        w = i / f * math.pi / 2
        y[i] = x[i] * math.sin(w) + x[len(x) - f + i] * math.cos(w)
    if len(y) < 2 * r:
        raise Fehler('Schleife ist kürzer als 0,2 s')
    return y


def pegel(x):
    """mittlerer Pegel (RMS) in dB"""
    return 10 * math.log10(sum(v * v for v in x) / max(1, len(x)) + 1e-12)


def musik_ebnen(x, rate):
    """Musikschleife: ausklingendes Ende abschneiden (die Überblendung braucht volle Lautstärke) und leise Teile anheben"""
    n = rate // 2
    p = [pegel(x[i:i + n]) for i in range(0, len(x) - n + 1, n)]
    mitte = sorted(p)[len(p) // 2]
    while len(p) > 20 and max(p[-2:]) < mitte - 4:   # höchstens bis 10 s herunter
        p.pop()
    while len(p) > 20 and p[-1] < mitte - 4:
        p.pop()
    x = x[:len(p) * n]
    voll = sorted(p)[int(len(p) * 0.75)]
    g = [min(6.0, max(-2.0, voll - v)) for v in (sum(p[max(0, i - 3):i + 4]) / len(p[max(0, i - 3):i + 4]) for i in range(len(p)))]
    for i in range(len(x)):                   # Verstärkung zwischen den Fenstermitten geradlinig
        k = i / n - 0.5
        a = min(len(g) - 1, max(0, math.floor(k)))
        b = min(len(g) - 1, a + 1)
        w = min(1.0, max(0.0, k - a))
        x[i] *= 10 ** ((g[a] * (1 - w) + g[b] * w) / 20)
    return x


def varianten_angleichen(key, e):
    """Varianten eines Effekts: zu laute auf 3 dB über der leisesten senken, damit Schritte und Treffer gleichmäßig klingen"""
    kbit, rate = FORMAT['sfx']
    alle = {name: lesen(AUDIO / f'{name}.mp3', rate) for name in dateien(key, e)}
    p = {name: pegel(x) for name, x in alle.items()}
    grenze = min(p.values()) + 3
    for name, x in alle.items():
        if p[name] > grenze:
            schreiben(laut(x, 10 ** ((grenze - p[name]) / 20)), rate, kbit, AUDIO / f'{name}.mp3')


def aufbereiten(roh):
    t = tabelle_lesen()
    fehlt = []
    for key, e in t.items():
        for name in dateien(key, e):
            if not quelle(roh, name, key, e).exists():
                fehlt.append(f'{name}.mp3')
    if fehlt:
        raise Fehler(f'{len(fehlt)} Rohdateien fehlen in {roh}: {", ".join(fehlt)}')
    AUDIO.mkdir(parents=True, exist_ok=True)
    for key, e in t.items():
        art, (kbit, rate) = e['art'], FORMAT[e['art']]
        for name in dateien(key, e):
            x = lesen(quelle(roh, name, key, e), rate)
            s = spitze(x)
            if not s > 1e-4:
                raise Fehler(f'{name}: die Aufnahme ist still')
            ziel = AUDIO / f'{name}.mp3'
            if e.get('loop') and art != 'musik':   # Effekt- und Raumschleifen: nicht beschneiden, nahtlos machen
                y = schleife(x, rate, e['laenge'])
                if art in LUFS:
                    y = angleichen(y, rate, LUFS[art])
                e['L'] = round(len(y) / rate, 6)
                r = int(RAND * rate)
                (schreiben if art in LUFS else schreiben_spitze)(y[-r:] + y + y[:r], rate, kbit, ziel)
                continue
            if art == 'sfx':                  # Stille vorn und hinten weg, auf die Länge aus der Spec
                a, b = grenzen(x, s * 0.01)
                a = max(0, a - int(0.003 * rate))
                ende = min(b + int(0.01 * rate), a + int(e['laenge'] * rate), len(x))
                y = x[a:ende]
                y = blenden(y, rate, aus=min(0.06, len(y) / rate / 4) if ende < b else 0.005)
                schreiben_spitze(y, rate, kbit, ziel)
                continue
            if art == 'musik':                # nur echte Stille an Anfang und Ende
                a, b = grenzen(x, s * 0.001)
                y = x[a:b][:int(e['laenge'] * rate)]
                if e.get('loop'):
                    y = musik_ebnen(y, rate)
            else:                             # Sprache: Stille weg, nichts abschneiden
                a, b = grenzen(x, s * 0.006)
                y = x[max(0, a - int(0.03 * rate)):b + int(0.08 * rate)]
            schreiben(angleichen(blenden(y, rate), rate, LUFS[art]), rate, kbit, ziel)
        if art == 'sfx' and e.get('var', 1) > 1:
            varianten_angleichen(key, e)
        print(f'  {key}')
    tabelle_schreiben(t)


def quelle(roh, name, key, e):
    p = roh / f'{name}.mp3'
    if not p.exists() and e.get('var', 1) == 1 and (roh / f'{key}_1.mp3').exists():
        return roh / f'{key}_1.mp3'
    return p


def platzhalter():
    """Sinus und Rauschen mit etwas Stille vorn, durch dieselbe Aufbereitung wie echte Aufnahmen"""
    with tempfile.TemporaryDirectory() as tmp:
        for key, e in tabelle_lesen().items():
            for i, name in enumerate(dateien(key, e)):
                seed = sum(map(ord, name))
                dauer = 2.0 if e['art'] == 'sprache' else e['laenge']
                if e['art'] == 'musik' or (e['art'] == 'sprache') or (seed % 2 and e['art'] == 'sfx'):
                    sig = f'sine=frequency={220 + seed % 880}:duration={dauer}:sample_rate=44100'
                else:
                    sig = f'anoisesrc=d={dauer}:c=pink:r=44100:a=0.5:seed={seed}'
                vor = [] if e.get('loop') else ['-af', 'adelay=120:all=1,apad=pad_dur=0.2']
                lauf(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', sig, *vor, '-ac', '2', '-b:a', '128k', f'{tmp}/{name}.mp3'])
        aufbereiten(Path(tmp))


# ---------- klang.js ----------
def dauer_von(pfad):
    return float(lauf(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(pfad)]).stdout)


def bauen():
    t = tabelle_lesen()
    daten = {'v': 1, 'sfx': {}, 'musik': {}, 'sprache': {}}
    summe = {a: [0, 0, 0.0] for a in FORMAT}  # Dateien, Byte, Sekunden
    fehler = []
    for key, e in t.items():
        art, teile, dauern = e['art'], [], []
        for name in dateien(key, e):
            p = AUDIO / f'{name}.mp3'
            if not p.exists():
                fehler.append(f'{name}.mp3 fehlt')
                continue
            d = dauer_von(p)
            rand = 2 * RAND if e.get('loop') and art != 'musik' else 0
            if d - rand > e['laenge'] * 1.2 + MP3_SPIEL:
                fehler.append(f'{name}.mp3 ist {d - rand:.2f} s lang, erlaubt sind {e["laenge"] * 1.2:.2f} s')
            roh = p.read_bytes()
            teile.append(base64.b64encode(roh).decode('ascii'))
            dauern.append(d)
            s = summe[art]
            s[0] += 1
            s[1] += len(roh)
            s[2] += d
        if not teile:
            continue
        if art == 'musik':
            daten['musik'][key] = {'d': teile[0], 'dauer': round(dauern[0], 3), 'vol': e['vol'], 'loop': e['loop']}
        elif art == 'sprache':
            daten['sprache'][key] = {'d': teile[0], 'text': e['text']}
        else:
            eintrag = {'d': teile, **{k: e[k] for k in ('vol', 'max', 'abstand', 'pitch', 'loop')}}
            if e['loop']:
                if 'L' not in e:
                    fehler.append(f'{key}: Schleifenlänge L fehlt in klang.json (erst --aufbereiten)')
                eintrag['L'] = e.get('L')
            daten['sfx'][key] = eintrag
    if fehler:
        raise Fehler('\n  '.join(['Bau abgebrochen:', *fehler]))
    js = ('window.WINZLING_KLANG=' + json.dumps(daten, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
          + ';window.__klangDa&&window.__klangDa();\n')
    print(f'{"Art":<9}{"Dateien":>8}{"Sekunden":>10}{"Byte":>11}{"Base64":>11}')
    for art, (n, b, s) in summe.items():
        print(f'{art:<9}{n:>8}{s:>10.1f}{b:>11}{(b + 2) // 3 * 4:>11}')
    groesse = len(js.encode('utf-8'))
    print(f'klang.js: {groesse} Byte (höchstens {HOECHSTENS})')
    if groesse > HOECHSTENS:
        raise Fehler(f'klang.js wäre {groesse - HOECHSTENS} Byte zu groß')
    (WURZEL / 'klang.js').write_text(js, encoding='utf-8')
    return js


def einzeldatei(js, ziel):
    html = (WURZEL / 'index.html').read_text(encoding='utf-8')
    marke = '<script src="klang.js" async onerror="window.WINZLING_KLANG=null"></script>'
    if html.count(marke) != 1:
        raise Fehler('index.html: die Skript-Zeile für klang.js fehlt')
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(html.replace(marke, '<script>' + js.replace('</', '<\\/') + '</script>'), encoding='utf-8')
    print(f'{ziel}: {ziel.stat().st_size} Byte')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group()
    g.add_argument('--platzhalter', action='store_true')
    g.add_argument('--aufbereiten', action='store_true')
    g.add_argument('--einzeldatei', nargs='?', const=str(WURZEL / 'dist' / 'winzling.html'), metavar='ZIEL')
    a = p.parse_args()
    try:
        if a.platzhalter:
            platzhalter()
        elif a.aufbereiten:
            aufbereiten(ROH)
        else:
            js = bauen()
            if a.einzeldatei:
                einzeldatei(js, Path(a.einzeldatei))
    except (Fehler, OSError, ValueError, KeyError) as e:
        print(f'Fehler: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
