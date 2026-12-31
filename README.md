# Winzling

Ein Browser-Shooter aus der Ich-Perspektive, bei dem du 2 cm klein bist, mitten in deinem eigenen Zimmer. Das Zimmer kommt aus deinen Handyfotos: als schneller Foto-Raum (flache Wände aus 5 bis 6 Fotos) oder als echter 3D-Scan mit eigenen Möbeln.

## Spielen

Winzling ist ein Erkundungsspiel: Du startest im „Lager“ (dem Startpunkt), sammelst Glitzersplitter, zerstörst Fusselnester und kletterst Kapitel für Kapitel bis zum Leuchtfeuer am höchsten Punkt des Zimmers. Sterben kostet nur Zeit: Du startest nach 1,5 Sekunden wieder im Lager, der Fortschritt bleibt.

| Taste / Eingabe | Aktion |
| --- | --- |
| W A S D | Laufen (Shift: Rennen) |
| Maus | Umschauen, Linksklick schießt |
| Leertaste | Springen (kurz tippen: niedrig, halten: hoch). An einer Kante gedrückt halten: hochziehen. In der Luft noch einmal: Doppelsprung. Danach halten: Löwenzahnschirm. Am Seil: loslassen. Mit Gleiter: nach dem Doppelsprung tippen klappt ihn auf und zu |
| E oder rechte Maustaste | Enterhaken werfen (ab Kapitel 2), am Seil erneut drücken: lösen |
| W / S am Seil | Einholen / Nachlassen, A D schwingen |
| V | Ego-Sicht oder Außenansicht (Mausrad zoomt) |
| Tab | Zielpfeil auf das nächste Ziel wechseln |
| R | Nachladen (leere Magazine laden von selbst) |
| 1 bis 6 / Q | Waffe wählen / zur letzten Waffe (Mausrad wechselt in der Ego-Sicht) |
| F | Spielzeug wecken oder einschlafen lassen (am Spielzeug, oder wenn du reitest: absteigen). Auf dem Handy der Knopf „Wecken“ |
| Esc | Pause (dort: Fortsetzen, Zurück zum Lager, Einstellungen, Hauptmenü) |

Auf dem Handy (die Knöpfe zeigen Symbole, nur die gerade nutzbaren sind sichtbar):

| Touch | Aktion |
| --- | --- |
| Links unten ziehen | Laufen (Stick). Ganz außen halten: Rennen, der Ring wird gelb |
| Sonst auf dem Bild wischen | Umsehen, schnelles Wischen dreht weiter |
| Feuer | Schießen; Finger dabei ziehen dreht die Sicht |
| Sprung | Kurz tippen: niedrig, halten: hoch. An Kanten hochziehen, am Seil loslassen. In der Luft noch einmal: Doppelsprung. Danach halten: Schirm; mit Gleiter tippen: auf und zu |
| Haken | Enterhaken (erscheint, sobald du ihn hast) |
| Laden / Waffe | Nachladen (bei angebrochenem Magazin) / Waffe wechseln (ab zwei Waffen) |
| Wecken | Neben einem Spielzeug: wecken, aufsteigen, absteigen |
| Sicht / Pause | Oben in der Mitte |

**Zielhilfe** (bremst das Fadenkreuz am Gegner und zieht sanft mit), **Auto-Feuer**, **Knopfgröße** und **Linkshänder** stehen in den Einstellungen unter „Steuerung“.

### Waffen und Explosionen

Du startest mit der Nadelschleuder. Die anderen fünf liegen leuchtend im Zimmer (Spezifikation: `docs/SPEC-waffen.md`).

| Taste | Waffe | Verhalten | Magazin / Reserve (max) | Fundort |
| --- | --- | --- | --- | --- |
| 1 | Nadelschleuder | genau, Sofort-Treffer | 16 / 48 (96) | von Anfang an |
| 2 | Gummiband-Schrot | 6 Gummis, halber Meter weit, schubst | 4 / 16 (32) | auf dem Teppich vor dem Start |
| 3 | Büroklammer-Feuer | Dauerfeuer | 40 / 120 (200) | unter dem Bett |
| 4 | Murmelwerfer | Murmeln im Bogen, prallen ab und rollen | 6 / 18 (36) | auf dem Bücherstapel |
| 5 | Knallerbsen | Wurf, platzt beim Aufprall | 3 / 6 (12) | auf dem Stuhl |
| 6 | Brause-Rakete | große Explosion | 1 / 4 (8) | auf dem Schreibtisch |

**Vorratsdosen** füllen alle gefundenen Waffen auf und sind nach 40 Sekunden wieder da. **Sprengkörper** (Knallbonbons, Brause-Röhrchen, Ballons) platzen, wenn man sie trifft, zünden sich gegenseitig und kommen nach 45 Sekunden zurück. Wände schützen vor Explosionen. Eine Explosion zu deinen Füßen kostet etwas Lebenskraft und wirft dich bis zu 7 cm hoch. Waffen und Reserven werden gespeichert. In eigenen Scans liegen die Fundstücke entlang der Ziele.

### Lebendige Spielsachen

Sechs Spielzeuge liegen im Zimmer und schlafen grau. Mit **F** weckst du eins (Kosten: Funkenstaub, das erste Auto ist gratis). Pro Wecken hält es etwa 20 Sekunden Schlaf-Pause (Abklingzeit), und es kann immer nur ein von dir geweckter Helfer laufen.

| Spielzeug | Rolle |
| --- | --- |
| Flitz (Auto) | Reiten, W/S Gas, A/D lenken, Shift Boost. Feder wird verbraucht, überfährt Kabel, rammt Fussel |
| Schnurr (Aufzieh-Maus) | Lockt Fussel-Wächter von dir weg |
| Hoppel (Schaukelpferd) | Reiten, Leertaste springt hoch (Sprunghöhe nach Haltedauer) |
| Watte (Plüschbär) | Läuft mit, boxt Fussel in deiner Nähe |
| Flatter (Holzvogel) | Reiten und fliegen, ab Kapitel 3 |
| Knirsch (Gummi-Dino) | Boss: wacht auf, wenn das letzte Nest fast zerstört ist. Besiegen zähmt ihn |

Beim Reiten ist die Außenansicht fest, Haken und Gleiter sind gesperrt. **Funkenstaub** (Anzeige oben links, bis 9) gibt es von Splittern (+2), Nestern (+3), besiegten Fusseln (+1), Bonusaufgaben (+2) und für Knirsch (+3). Bonusaufgaben (T1 bis T6, etwa das Ringrennen mit dem Auto in 20 Sekunden) stehen unter dem Ziel in der Liste und sind nie Pflicht. Im Foto-Raum sitzen die Spielsachen auf den passenden Möbeln, in eigenen Scans werden sie deterministisch auf begehbaren Flächen platziert.

### Menü, Winzling-Editor und Einstellungen

Das Menü sieht aus wie eine Schreibtischunterlage: Start mit **Spielen**, dann **Zimmer wählen** (Demo-Zimmer, Foto-Zimmer, Kamera-Zimmer, Scan laden), **Winzling gestalten**, **Einstellungen** und **Anleitung**. Esc geht eine Ebene zurück, alles ist mit der Tastatur erreichbar (Tab, Pfeiltasten in Tabs und Farbfeldern).

**Winzling gestalten:** Körper (Statur, Kopf, Hautton), Gesicht (Augen, Brauen, Mund, Sommersprossen, Brille, Wangenrot), Haare, Kleidung (Oberteil, Hose, Schuhe, je mit Farbfeldern und eigener Farbe) und Ausrüstung (Rucksack, Schirm, Gleitermuster, Enterhaken). Die Vorschau dreht sich per Ziehen oder Pfeiltasten; Stehen, Laufen und Gleiten zeigen Animationen. **Zufall** würfelt, **Zurücksetzen** stellt den Standard her. Der Name hat höchstens 16 Zeichen. Gespeichert wird automatisch in `winzling.avatar`; der Winzling sieht in Außenansicht, Ego-Händen, Menü und Siegerbild gleich aus.

**Einstellungen** (auch im Pausenmenü): Grafikstufe; unter „Ton“ Gesamtlautstärke (null ist still, auch der Motor), Musik (Standard 70; null hält die Musik an), Effekte (Standard 100, mit Hörprobe beim Ziehen), Erzählstimme an/aus und Stumm; Mausempfindlichkeit, Y-Achse umkehren und Empfindlichkeit für Umsehen per Touch; auf Touch-Geräten zusätzlich Zielhilfe, Auto-Feuer, Linkshänder und Knopfgröße. Alles wird in `winzling.settings` gemerkt; ist der Speicher kaputt oder gesperrt, gelten die Standardwerte.

### Ablauf

1. **Bodenland:** 3 Glitzersplitter und das erste Fusselnest. Belohnung: der Enterhaken.
2. **Möbelgebirge:** Splitter auf Karton, Stuhl und Kissen, dazu das Nest auf der Matratze. Belohnung: der Gleiter.
3. **Gipfel:** Splitter auf Laptop und Fensterbrett, das Nest auf dem Tisch, der verlorene Ohrstecker im Regal (zurück ins Lager bringen) und das Leuchtfeuer auf dem obersten Regalbrett. Dorthin hilft der Aufwind der Schreibtischlampe.

Den Fortschritt speichert der Browser (localStorage). Auf der Weltkarte „Demo-Zimmer“ steht dann „Kapitel 1 · 5/13 Ziele“ mit „Weiter“ und „Neu beginnen“ (mit Rückfrage). Eigene Raum-Scans bekommen automatisch Ziele, Nester und Aufwinde: Die Platzierung ist deterministisch (gleicher Scan, gleiche Ziele) und prüft Erreichbarkeit über Laufen, Enterhaken und Aufwind.

### Grafik

Spätnachmittag im Makro: Im Demo-Zimmer fällt die Sonne nur durchs Fenster, aus 2 cm Höhe sieht man Teppichschlingen, Holzporen und Stoffgewebe (Details in `docs/SPEC-grafik.md`). Im Menü und im Pausenmenü gibt es drei Stufen: **Schnell** (Standard am Handy: einfaches Detail, keine Spiegelungen), **Schön** (Standard am Rechner: Reliefdetail, Spiegelungen, echte Teppichschlingen um dich herum, Lichtschacht, Staub im Licht) und **Kino** (zusätzlich Umgebungsverdeckung, Bloom, Tiefenunschärfe, Vignette). Fällt die Bildrate drei Sekunden unter 25 fps, schaltet das Spiel eine Stufe zurück. Die Auswahl wird gemerkt.

Fotos im Foto-Raum bekommen weder Detailmuster noch Dunst oder Spiegelung. Sichtbare Möbel und Kollisionskörper sind getrennt: Das Aussehen darf sich ändern, ohne dass sich Wege ändern. `__gfx.ms` in der Konsole zeigt die Startzeit der Texturen.

## Größenverhältnisse

- Du bist 2 cm groß, deine Augen sind auf 1,75 cm.
- Für dich fühlt sich 1 cm wie etwa 87 cm für einen Menschen an.
- Ein 75 cm hoher Schreibtisch wirkt wie ein 66 m hoher Turm.

## Dein eigenes Zimmer ins Spiel holen

### Foto-Raum: schnell, direkt mit der Handykamera

„Zimmer mit der Kamera fotografieren“ im Menü baut aus 5 bis 6 Fotos ein spielbares Zimmer. Das ist **kein 3D-Scan**: Die Fotos werden als flache Tapeten auf Boden, vier Wände und (optional) Decke gelegt. Echte 3D-Möbel bekommst du nur mit einer Scan-App und „Eigenen Raum-Scan laden“ (Weg A unten).

1. Auf dem Handy öffnet „Kamera“ direkt die Kamera, ein Foto pro Platz. „aus Galerie“ nimmt ein vorhandenes Bild. Du kannst auch mehrere Bilder auf einmal wählen: Sie werden der Reihe nach auf die freien Plätze verteilt (Boden, vorne, rechts, hinten, links, Decke).
2. Boden: Handy waagrecht etwa 1 m über den Boden halten. Wände: mit dem Rücken an die gegenüberliegende Wand stellen und die ganze Wand fotografieren, Handy quer. „Vorne“ ist die Wand, zu der du beim Start schaust; rechts, hinten und links folgen im Uhrzeigersinn.
3. Trage Breite, Länge und Höhe in Metern ein (1,5 bis 15 m, Höhe 1,8 bis 5 m). Schritte zählen hilft: 1 Schritt ist etwa 0,7 m.
4. „Spielmöbel aufstellen“ stellt Bett, Schreibtisch, Regal, Rampen, Spielzeug und Aufwinde aus dem Demo-Zimmer in deinen Raum (für kleine Räume verkleinert). Ohne Möbel gibt es ein Spiel auf freiem Boden. Fehlende Fotos werden durch Putz- und Holztextur ersetzt.
5. Die Bilder werden im Browser verkleinert (höchstens 2048 px), leicht aufgehellt und auf die Wandform zugeschnitten. Der Boden wird aus dem mittleren Quadrat alle 0,8 m wiederholt (alternativ über den ganzen Boden gestreckt).
6. „Mein Foto-Zimmer“ im Menü spielt das zuletzt gebaute Zimmer ohne neue Fotos. Gespeichert wird in IndexedDB; sperrt der Browser das, läuft das Spiel trotzdem, nur ohne Speichern über das Neuladen hinaus. Der Spielstand hängt an Maßen, Möbel-Schalter und Fotos.

Deine Fotos bleiben auf diesem Gerät: Es gibt keinen Upload.


### Weg A: echter 3D-Scan (Handy oder PC)

1. Installiere eine Scan-App mit Fotomodus, zum Beispiel Polycam, Scaniverse oder KIRI Engine.
2. Gehe langsam durch dein Zimmer und mache 60 bis 200 Fotos, die sich überlappen. Fotografiere auch tief, nah am Boden.
3. Exportiere das Ergebnis als GLB, OBJ oder PLY. Wichtig: Es muss ein Netz (Mesh) sein, keine Punktwolke. Draco-Komprimierung solltest du deaktivieren.
4. Lade die Datei im Spiel hoch.
5. Richte den Raum mit den Neigungs-Buttons aus, damit der Boden auf dem Raster liegt.
6. Trage die längste Raumseite in Metern ein. Bei LiDAR-Scans kannst du stattdessen „schon in echten Metern“ ankreuzen.
7. Tippe einen Startpunkt an und spiel los.

### Weg B: frei (PC mit Nvidia-GPU)

Das Skript `tools/fotos_zu_raum.sh` baut mit COLMAP aus deinen Fotos ein Raummodell.

```
./tools/fotos_zu_raum.sh <fotoordner> <arbeitsordner>
```

- Du brauchst COLMAP (CLI) im PATH und für den Dichte-Schritt eine Nvidia-GPU mit CUDA.
- Das Ergebnis liegt danach unter `<arbeitsordner>/dense/raum.ply` (oder `raum_vereinfacht.ply`, falls open3d installiert ist).
- Lade die PLY-Datei im Spiel über „Eigenen Raum-Scan laden“.
- Der Ablauf dauert je nach Fotozahl und GPU einige Stunden.

Hinweis: Das Skript kann auf dem Rechner, auf dem wir es geschrieben haben, nicht getestet werden. Beim ersten Lauf kann es also Anpassungen brauchen.

## Technik

- Das Spiel ist eine einzelne HTML-Datei: `index.html`. Die Spezifikation des Erkundungsmodus steht in `docs/SPEC-erkundung.md`.
- Grafik mit Three.js, Kollision der Spielfigur als Kapsel gegen das gescannte Netz mit three-mesh-bvh.
- Ton (Spezifikation: `docs/SPEC-klang.md`): Geräusche aus 2 cm Höhe, Raumklang, Musik, die zwischen Menü, Erkunden, Kampf und Sieg überblendet, und eine deutsche Erzählstimme, die jede Zeile einmal pro Sitzung sagt. Alles steckt als Base64 in `klang.js` neben `index.html`; so läuft es auch per Doppelklick (`file://`) ohne Server. Fehlt `klang.js` oder ein Klang darin, spielt der eingebaute Synthesizer. Der Ton beginnt mit der ersten Berührung oder dem ersten Klick.
- `klang.js` bauen (Python 3, `ffmpeg`, `ffprobe`): Rohaufnahmen als `assets/audio/roh/<schlüssel>.mp3` bzw. `<schlüssel>_<n>.mp3` ablegen (Schlüssel und Varianten stehen in `assets/audio/klang.json`), dann `python3 tools/klang_bauen.py --aufbereiten` und `python3 tools/klang_bauen.py`. Lautstärken, Stimmenzahl und Abstände ändert man in `klang.json` und baut neu. `--platzhalter` erzeugt Testtöne statt Aufnahmen, `--einzeldatei [Ziel]` schreibt zusätzlich alles in eine HTML-Datei (Standard: `dist/winzling.html`). `index.html` allein, ohne `klang.js`, klingt nach Synthesizer.
- Effekte, Oberflächen und Raumlicht (`docs/SPEC-werkzeuge.md`) sind mit Effekseer, Material Maker und Godot vorberechnet und stecken in `grafik.js` neben `index.html`. Fehlt die Datei, läuft das Spiel mit der eingebauten Grafik.
- Alles läuft lokal im Browser. Deine Fotos verlassen dein Gerät nie.
- Nur die Bibliotheken werden von einem CDN geladen.

- Debug: mit `?debug=1` in der Adresse gibt es `wz.tp(x, y, z)`, `wz.give('hook' | 'glider')`, `wz.arm()` (alle Waffen, volle Munition) und `wz.objectives` in der Konsole. Für automatische Tests gibt es zusätzlich `window.__winzling`.

## Lokal starten

Du brauchst einen einfachen statischen Webserver. Zum Beispiel:

```
cd winzling
python3 -m http.server 8000
```

Dann öffnest du http://localhost:8000 im Browser. Für die CDN-Bibliotheken brauchst du eine Internetverbindung.
