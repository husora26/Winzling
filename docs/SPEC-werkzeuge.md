# Grafik aus Effekseer, Material Maker und Godot

Das Spiel bleibt eine Three.js-Seite. Die drei Werkzeuge laufen nur beim Bauen und liefern fertige Bilder und Daten. `tools/grafik_bauen.py` packt sie als Base64 in `grafik.js` neben `index.html`. Fehlt `grafik.js` oder ein Teil davon, nimmt das Spiel seine eingebauten Texturen, Effekte und Lichter.

| Werkzeug | liefert | Quelle | Ergebnis |
|---|---|---|---|
| Effekseer 1.62 | Explosion, Treffer, Staub, Funkeln, Mündungsfeuer | `tools/effekte` | `assets/grafik/fx/*.webp` |
| Material Maker 1.8 | Eichendielen, Nahstruktur für Holz, Teppich, Putz, Stoff | `tools/materialien` | `assets/grafik/detail/*.webp` |
| Godot 4.8 | indirektes Licht im Demo-Zimmer | `tools/licht` | `assets/grafik/licht` |

## Effekte (Effekseer)

`tools/effekte/bauen.py` schreibt die Effekseer-Projekte (`.efkproj`) und ihre Texturen. Der Effekseer-Exporter macht daraus `.efk`, `tools/effekte/backen.js` spielt sie im Browser ab und legt die Bilder nebeneinander. Im Spiel laufen sie als Bildstreifen auf Flächen, die zur Kamera schauen. Effekseer selbst ist im Spiel nicht enthalten, weil seine WebAssembly-Laufzeit auf der veröffentlichten Seite nicht sicher lädt. Die WebGL-Laufzeit liest nur Dateien aus Effekseer 1.62, nicht aus 1.8.

## Oberflächen (Material Maker)

Die Muster stehen als GLSL in `tools/materialien/*.glsl`, `bauen.py graphen` erzeugt daraus die Material-Maker-Dateien in `graphen/`. Diese lassen sich in Material Maker öffnen und ändern.

```
python3 tools/materialien/bauen.py graphen tools/materialien/graphen
godot --path <material-maker-quelltext> --export-material -o <export> --size 2048 tools/materialien/graphen/*.ptex
python3 tools/materialien/bauen.py packen <export> assets/grafik/detail
```

Vor dem ersten Export einmal `godot --path <material-maker-quelltext> --import` ausführen. Die ersten Dateien eines Laufs können ausfallen, weil das Grafikgerät noch nicht bereit ist (`shader_compile_spirv_from_source on a null value`). Dann die fehlenden Dateien weiter hinten in der Liste noch einmal angeben.

## Raumlicht (Godot)

Godot berechnet für ein Gitter von Punkten im Zimmer, wie viel Himmelslicht und von Wänden, Boden und Möbeln zurückgeworfenes Licht aus welcher Richtung ankommt. Das Spiel liest das Gitter in seinen Materialien. Sonne, Schatten und bewegliche Lichter rechnet es weiter selbst. Die Deckenlampe wird dort abgedunkelt, wo sie verdeckt ist.

```
node tools/licht/zimmer_export.js <zimmer>
godot --path tools/licht/godot -s backen.gd -- <zimmer> <licht.bin> 0.05 1
node tools/licht/packen.js <zimmer> <licht.bin> assets/grafik/licht
python3 tools/grafik_bauen.py
```

- Godot braucht dafür die kleine Erweiterung `tools/licht/godot/lightmap_gi.patch` und muss selbst gebaut werden, weil `LightmapGI` sich sonst nur aus dem Editor starten lässt.
- Werden Möbel im Demo-Zimmer verschoben oder neu gefärbt, muss das Licht neu berechnet werden.
- Das Gitter gilt nur im Demo-Zimmer. Foto-Räume und eigene Scans behalten das bisherige Licht. Die neuen Dielen erscheinen auch in Foto-Räumen, für die es kein Bodenfoto gibt.
- `packen.js` glättet das Rauschen, nimmt einen Teil des Farbstichs zurück (`WEISS`) und hellt die dunkelsten Ecken auf (`GRUND`). Punkte in dünnen Platten übernehmen den dunkelsten Nachbarn, damit kein Licht durch die Tischplatte scheint. Eine Berechnung in voller Auflösung hat hier ohne Grafikkarte rund sieben Minuten gedauert.
- Regler im Spiel: Objekt `LV` in `index.html` (`ziel` Helligkeit, `staerke` 0 bis 1, `ao`, `spiegel`).

## Lizenzen

Effekseer, Material Maker und Godot stehen unter der MIT-Lizenz. Ihr Code ist nicht Teil des Spiels. Muster, Effekte und Texturen sind für Winzling selbst erstellt.
