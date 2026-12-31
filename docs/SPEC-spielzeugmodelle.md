# Winzling – Spec „Schönere Spielzeugmodelle“ (Nachtrag zu SPEC-spielsachen.md §2)

Ziel: Die sechs Spielsachen sehen aus 2 cm Augenhöhe wie echte, gebrauchte Spielsachen aus (Blech, Holz, Plüsch, Gummi) statt wie Klötzchenfiguren. Alles per Code, eigene Entwürfe. Maße in Metern, vorn ist −Z, Füße bei y = 0, x ist rechts.

## 0 Rahmen (Muss)
- Geändert wird nur `makeToyMesh(id)` (index.html, ab Z. 6954), dazu die Helfer aus §1 direkt davor und die Pose-Zeilen aus §9 in `updateToys`. `TOYS`, `toySpheres`, Sitzpositionen, Physik bleiben unberührt. Rückgabe weiter `{ group, mats, parts }`.
- Jede Farbe läuft über `mat(color, glow, opts)` (ein Eintrag in `mats` je Farbton). Vertexfarben und Texturen sind **farblos** (r = g = b) und hell, sie schattieren nur. So ergraut alles über `toyTint`.
- Nur `MeshStandardMaterial`, kein `onBeforeCompile`, kein `detailMat`, kein `MATK`. Erlaubt sind `map`, `normalMap`, `roughnessMap`, `alphaMap` + `alphaTest`, `vertexColors`.
- Budget je Spielzeug: ≤ 25 Meshes, ≤ 25 Draw-Calls (Material-Gruppen zählen einzeln), ≤ 6.000 Dreiecke. Statische Teile gleicher Farbe werden mit `mergeGeometries` zu einem Mesh.
- Kein `flatShading`. Schatten: `castShadow = receiveShadow = true` wie bisher.
- Feste Teile (Name, Drehpunkt, Achse): siehe Tabelle in §9.

## 1 Helfer (vor `makeToyMesh`, zusammen höchstens etwa 150 Zeilen)
| Signatur | Aufgabe |
|---|---|
| `toyTex(kind)` | Lazy-Cache der geteilten Texturen aus §2, gibt `{ map?, normalMap?, roughnessMap?, alphaMap? }` zurück. |
| `heightToNormal(canvas, k)` | Graustufen-Höhe → Normalmap (Sobel, an den Rändern umlaufend), neue `CanvasTexture`, `NoColorSpace`, `RepeatWrapping`. |
| `loft(path, { seg = 16, nTop = 2, nBot = 2, sub = 1, belly = 0 })` | Körper aus Ringen entlang einer Mittellinie in der YZ-Ebene. Details unten. |
| `loftTop(path, u, off = 0)` | Punkt `p` und Normale `n` auf der Rückenlinie bei u ∈ [0, 1] (linear zwischen den Zeilen), `off` hebt entlang `n` an. Mit `off < 0` und `hd` statt `hu` auch für die Bauchlinie (`loftTop(path, u, off, true)`). |
| `lathe(prof, seg = 16, phiLen = 2π)` | `LatheGeometry` aus `[[r, y], …]`. |
| `tube(pts, r0, r1 = r0, seg = 12, rad = 6)` | Röhre über CatmullRom durch `pts`, Radius läuft linear von `r0` nach `r1` (TubeGeometry bauen, Ringe nachskalieren). |
| `ribbon(pts, w, up = [0, 1, 0], t = 0.0004)` | Flaches Band (Breite `w`, Dicke `t`) entlang `pts`: Streifen, Riemen, Zügel, Lackstreifen. |
| `leaf(len, w, t = 0.0006)` | Extrudiertes Blatt (Spitzoval aus zwei `quadraticCurveTo`), Ursprung am Stiel, zeigt nach +Z: Filzfedern. |
| `at(geo, x, y, z, rx = 0, ry = 0, rz = 0, s = 1)` | Geometrie drehen, skalieren (`s` Zahl oder `[sx, sy, sz]`), verschieben, zurückgeben. |
| `shadeY(geo, y0, y1, k)` | Graue Vertexfarbe: unter `y0` um `k` dunkler, linear bis `y1` (wie `tint(geo, 0xffffff, …)`). |
| `uvProj(geo, s)` | Kisten-Projektion: je Dreieck die Achse der Flächennormalen wählen, uv = die zwei anderen Koordinaten × `s` (Wiederholungen je Meter). |
| `furShells(geo, n = 3, step = 0.0008)` | Fellschalen, siehe unten. |
| `stitches(pts, n, len = 0.0018, r = 0.00035)` | `n` kurze Fadenstiche (4-seitige Zylinder) entlang `pts`, je 0,3 mm über der Linie, abwechselnd ±0,25 rad schräg. |
| `screw(r = 0.0014)` | Schlitzschraube: `lathe([[0, 0.0006], [r * 0.7, 0.0005], [r, 0.0002], [r, 0]], 8)`, Schlitz als dunkle Vertexfarbe (0,35) auf einem 0,25·r breiten Streifen. Kopf zeigt nach +Y. |
| `bake(parent, m, geos, cs = 3)` | Alle `geos` auf nicht indiziert bringen, fehlende `uv` (0) und `color` (weiß, `cs` Komponenten) ergänzen, `mergeGeometries`, Mesh an `parent` hängen, zurückgeben. `m` darf ein Material-Array sein, dann `geos` als Array von Listen und `mergeGeometries(…, true)` für Gruppen. |

**`loft`**: `path` = Zeilen `[z, yc, hw, hu, hd]` (Mitte, halbe Breite, Höhe nach oben, Höhe nach unten). Tangente t = Differenz der Nachbarzeilen (normiert), Ringnormale N = (N.y, N.z) = (−t.z, t.y); läuft der Pfad nach −Z, zeigt N nach oben. Ringpunkt k: φ = 2πk/seg, cx = sgn(cos φ)·|cos φ|^(2/n), sy = sgn(sin φ)·|sin φ|^(2/n), n = `nTop` für sin φ ≥ 0, sonst `nBot`; h = `hu` oder `hd`. P = (hw·cx, yc + h·sy·N.y, z + h·sy·N.z). Beide Enden mit Fächer-Deckel schließen. `sub = 2` fügt je Abschnitt eine CatmullRom-Zwischenzeile ein. Normalen per `computeVertexNormals` (vor dem Entindizieren). `belly = a > 0`: Dreiecke, deren Ringwinkel innerhalb ±a um −π/2 liegt, kommen in eine zweite Geometrie; Rückgabe dann `{ main, belly }`.

**`furShells`**: gibt eine Geometrie aus Grundfläche plus `n` Kopien zurück, Kopie i (1…n) entlang der Normalen um i·`step` nach außen und um i·0,0003 nach unten (Fell hängt). Vertexfarbe mit 4 Komponenten: Grau `[0.62, 0.78, 0.90, 1.0][i]`, Alpha `[2.0, 1.0, 0.8, 0.62][i]`. Das Material hat `vertexColors: true, alphaMap: toyTex('pluesch').alphaMap, alphaTest: 0.5`, nicht `transparent`. Die Alpha-Textur liegt zwischen 0,3 und 1,0, darum bleibt die Grundfläche (×2,0) immer dicht, die Schalen decken rund 70 %, 55 % und 25 %. UV für alle Schalen gleich aus `uvProj(geo, 55)`.

## 2 Geteilte Texturen (lazy, je einmal, alle farblos)
| kind | Größe | Zeichnung | Verwendung |
|---|---|---|---|
| `holz` | 256×256 | Grund Grau 232; 90 Faserlinien längs U mit ±3 px Welle, Grau 150, Alpha 0,05–0,18; 6 breite Jahresbänder (Alpha 0,06); 2 Astaugen (Ringe r 6–10 px). `map` (sRGB) und `normalMap` = `heightToNormal(…, 2.0)` | `uvProj(geo, 28)`, `normalScale` 0,6 |
| `kratzer` | 256×256 | Grund Grau 97; 60 Striche 10–60 px, 1 px breit, Richtung U ± 0,3 rad, Grau 190; 300 Punkte Grau 150 | `roughnessMap` (Material-`roughness` = 1), `uvProj(geo, 30)` |
| `filz` | 128×128 | Grund 128; 1.500 Striche 3–8 px, beliebige Richtung, Grau 90–200 → `normalMap` (k 1,2) | `uvProj(geo, 60)`, `normalScale` 0,5 |
| `gummi` | 128×128 | Grund 110; 90 weiche Rundbuckel r 3–6 px (Radialverlauf bis 220), über den Rand umlaufend gezeichnet → `normalMap` (k 1,5) | `uvProj(geo, 45)`, `normalScale` 0,5 |
| `pluesch` | 128×128 | je 2×2-px-Block ein Zufallsgrau 77–255 (`seeded(11)`) | `alphaMap` für `furShells` |

Alle: `RepeatWrapping`, `anisotropy` 4, Mipmaps an; alles außer `holz.map` mit `NoColorSpace`. Zusammen 7 Canvases, höchstens 256 px.

## 3 Flitz – Blech-Rennwagen „Nr. 7“
Charakter: gedrungener Aufzieh-Rennwagen der 50er, runde Nase mit Kühlermaul, dicke Stollenräder, Lack mit Kratzern. Maße 0,10 × 0,050 × 0,034, Schlüssel ragt hinten bis z 0,062.
- **Karosserie** (`red` 0xd8392b, `roughnessMap` kratzer, `metalness` 0,25): `loft(…, { seg: 20, nTop: 4, nBot: 4 })` mit

  `[-0.050, 0.0120, 0.0080, 0.0030, 0.0030]`, `[-0.046, 0.0115, 0.0135, 0.0065, 0.0045]`, `[-0.036, 0.0115, 0.0168, 0.0095, 0.0055]`, `[-0.020, 0.0115, 0.0172, 0.0115, 0.0055]`, `[-0.006, 0.0115, 0.0172, 0.0145, 0.0055]`, `[0.000, 0.0115, 0.0160, 0.0225, 0.0055]`, `[0.036, 0.0115, 0.0160, 0.0225, 0.0055]`, `[0.046, 0.0115, 0.0150, 0.0185, 0.0045]`, `[0.050, 0.0120, 0.0110, 0.0120, 0.0020]`

  Das Dach liegt bei y = 0,034 von z 0 bis 0,036 (Sitz `[0, 0.034, 0.008]`). `shadeY(geo, 0.006, 0.014, 0.3)`.
- **Falz**: geschlossene `tube` (r 0,0005, rad 5) um den Rumpf auf y = 0,0115, Punkte = (±(hw + 0,0003), 0,0115, z) aller Zeilen; darauf je Seite 3 umgebogene Laschen `roundBox(0.0030, 0.0007, 0.0014)` bei z −0,012, 0,010, 0,024. Gleiche Farbe wie der Rumpf.
- **Kotflügel** (rot): je Rad `lathe([[0.0124, -0.0040], [0.0134, -0.0040], [0.0134, 0.0040], [0.0124, 0.0040]], 10, 2.8)`, Achse nach X gedreht, Bogen oben, Mitte = Radmitte.
- **Weiß** (0xf4f1ea): Rennstreifen `ribbon` 0,008 breit über die Rückenlinie (`loftTop`, off 0,0003, u 0,08…0,95); Startnummernkreise `CylinderGeometry(0.0065, 0.0065, 0.0004, 16)` bei (±0,0163, 0,022, 0,018), Achse X.
- **Dunkel** (0x26262c): Ziffer 7 je Kreis aus zwei Quadern (0,0045 × 0,0009 und 0,0009 × 0,0055, um 0,3 rad geneigt); Bodenblech `roundBox(0.030, 0.002, 0.090)` bei y 0,0055; 2 Achsen `CylinderGeometry(0.0012, 0.0012, 0.046, 6)` durch die Radmitten; 4 Lüftungsschlitze je Haubenseite `roundBox(0.0060, 0.0004, 0.0012)` bei (±0,008, Haubenhöhe + 0,0002, z −0,030…−0,015 im Abstand 0,005).
- **Chrom** (`blech` 0xd8d8de, `metalness` 0,9, `roughnessMap` kratzer): Kühlerrahmen `TorusGeometry(0.0055, 0.0006, 5, 16)`, y × 0,6, bei (0, 0,0125, −0,0492); 3 Querstäbe 0,009 × 0,0006 × 0,0006 darin; Lampentöpfe `lathe([[0, 0.003], [0.0036, 0.003], [0.0042, 0], [0.0030, -0.003]], 12)` nach −Z bei (±0,0105, 0,0170, −0,0455); Scheibenrahmen `ribbon` 0,001 breit entlang der Kante z 0…−0,006 auf Dachhöhe.
- **Lampen** (`lamp` 0xfff0a0, Glühen 0xffe27a): Linsen `SphereGeometry(0.0034, 10, 6)` bei (±0,0105, 0,0170, −0,0478), z × 0,5.
- **Räder** `parts.wheels` (4 Meshes, eine geteilte Geometrie, Material-Array `[gummi, weiß]`, Position (±0,0215, 0,011, ±0,032), `rotation.z = π/2`, Achse lokal Y, größter Radius genau 0,011):
  Reifen `lathe([[0.0062, -0.0035], [0.0095, -0.0035], [0.0107, -0.0028], [0.0110, -0.0012], [0.0103, -0.0009], [0.0103, 0.0009], [0.0110, 0.0012], [0.0107, 0.0028], [0.0095, 0.0035], [0.0062, 0.0035]], 20)`; 16 Stollen `roundBox(0.0022, 0.0008, 0.0022, 0.0002, 1)` auf r 0,0105, abwechselnd y = ±0,0021; Gussnaht `TorusGeometry(0.0110, 0.00025, 4, 20)` in der Reifenmitte. Felge beidseitig gleich: `lathe([[0, 0.0040], [0.0016, 0.0040], [0.0018, 0.0036], [0.0050, 0.0034], [0.0062, 0.0030], [0.0062, -0.0030], [0.0050, -0.0034], [0.0018, -0.0036], [0.0016, -0.0040], [0, -0.0040]], 12)`, Mutter als 6-seitiger Zylinder r 0,0016.
  Gummi: 0x26262c, `roughness` 0,9, `normalMap` gummi.
- **Schlüssel** `parts.key` (Gruppe bei (0, 0,026, 0,056), dreht um Z; `brass` 0xf2c230, `metalness` 0,8, `roughness` 0,35): Schaft `CylinderGeometry(0.0012, 0.0012, 0.010, 8)` längs Z bei z −0,003; zwei Ösen `TorusGeometry(0.0040, 0.0009, 6, 14)` in der XY-Ebene bei (±0,0046, 0, 0,002); Steg `roundBox(0.0030, 0.0022, 0.0018)`; Messingtülle `TorusGeometry(0.0020, 0.0006, 5, 10)` am Heckblech (im Chrom-Mesh).
- Meshes: rot, weiß, dunkel, Chrom, Lampen, 4 Räder, Schlüssel = 10 (14 Draw-Calls), etwa 4.600 Dreiecke.

## 4 Schnurr – Aufziehmaus aus Filz und Blech
Charakter: Blechmaus im grauen Veloursmantel, große schiefe Filzohren, lange Nylon-Schnurrhaare, Lederschwanz mit Knoten. Maße 0,060 × 0,030 (+ Schlüssel) × 0,031.
- **Rumpf** (`grey` 0x9a9aa2, `roughness` 1, Fell): `loft(…, { seg: 16, nTop: 2, nBot: 5, sub: 2 })` mit

  `[-0.0300, 0.0080, 0.0025, 0.0020, 0.0020]`, `[-0.0240, 0.0080, 0.0075, 0.0065, 0.0040]`, `[-0.0140, 0.0085, 0.0120, 0.0105, 0.0045]`, `[0.0000, 0.0090, 0.0148, 0.0135, 0.0050]`, `[0.0120, 0.0090, 0.0150, 0.0145, 0.0050]`, `[0.0220, 0.0085, 0.0125, 0.0105, 0.0045]`, `[0.0280, 0.0080, 0.0070, 0.0050, 0.0035]`, `[0.0300, 0.0075, 0.0030, 0.0020, 0.0020]`

  danach `furShells(geo, 2, 0.00035)` (Velours). Ohr-Rückseiten `CylinderGeometry(0.0080, 0.0080, 0.0012, 14)` bei (±0,0105, 0,0225, −0,011), Drehung (0,3, 0, ±1,15), linkes Ohr zusätzlich 0,15 rad nach vorn geknickt; sie gehören ins selbe Mesh (Alpha 2,0, ohne Schalen).
- **Rosa Filz** (`felt` 0xe8a0a8, `normalMap` filz): Ohr-Innenseiten r 0,0064, 0,0005 vor der Rückseite; Nase `SphereGeometry(0.0028, 10, 8)` bei (0, 0,0082, −0,0305); Schwanz in `parts.tail` (Gruppe bei (0, 0,008, 0,028)): `tube` durch (0, 0, 0), (0, 0,003, 0,010), (0,006, −0,001, 0,018), (0,003, −0,005, 0,026), (−0,003, −0,006, 0,031), r 0,0009 → 0,0004, 16 Segmente, Knoten `SphereGeometry(0.0013, 6, 5)` am Ende.
- **Blech** (`blech` wie Flitz): Bodenwanne `loft` aus den Rumpfzeilen mit hw − 0,001, yc 0,0035, hu 0,001, hd 0,0015; 2 Hinterräder `lathe([[0, 0.0020], [0.0045, 0.0020], [0.0060, 0.0012], [0.0060, -0.0012], [0.0045, -0.0020], [0, -0.0020]], 12)` bei (±0,012, 0,006, 0,012), Achse X; Schlüsseltülle `TorusGeometry(0.0018, 0.0005, 5, 10)` bei (0,0132, 0,016, 0,004).
- **Dunkel**: Gummiringe `TorusGeometry(0.0058, 0.0008, 5, 14)` um die Räder; Augenfassungen `TorusGeometry(0.0022, 0.0005, 5, 10)`.
- **Augen** (`eye` 0xfff0a0, Glühen 0xffe27a, `roughness` 0,15): Perlen `SphereGeometry(0.0021, 10, 8)` bei (±0,0060, 0,0128, −0,0246).
- **Faden** (`thread` 0xf4f1ea, `roughness` 0,4): Schnurrhaare je Seite 3 × `tube` (r 0,00022, 4-seitig, 4 Segmente) von (±0,0030, 0,0080, −0,0285) 0,011 lang, Fächer −0,25/0/+0,25 rad, Spitzen 0,002 nach unten; Rückennaht `stitches(loftTop(u 0,12…0,88), 14)`.
- **Schlüssel** `parts.key` (Gruppe bei (0,0155, 0,016, 0,004), dreht um X; Messing): Schaft `CylinderGeometry(0.0010, 0.0010, 0.008, 8)` längs X bei x 0,001; Griff `TorusGeometry(0.0040, 0.0009, 6, 14)` in der YZ-Ebene bei x 0,0052, y × 1,3.
- Meshes: 8 (Rumpf, rosa, Schwanz, Blech, dunkel, Augen, Faden, Schlüssel), etwa 2.400 Dreiecke.

## 5 Hoppel – geschnitztes Schaukelpferd
Charakter: stolzes kleines Holzpferd mit gebogenem Hals, Wollmähne, rotem Sattel und Zaumzeug; die Kufen sind auf Augenhöhe des Spielers und tragen deshalb die meisten Details. Maße 0,150 × 0,050 × 0,132 (Ohrspitzen), Rückenhöhe 0,094.
- **Holz** (`wood` 0xb87a45, `roughness` 0,6, `map` + `normalMap` holz): 
  Rumpf `loft(…, { seg: 16, sub: 2 })`: `[0.046, 0.080, 0.008, 0.010, 0.010]`, `[0.038, 0.080, 0.017, 0.016, 0.016]`, `[0.020, 0.0785, 0.020, 0.0165, 0.0165]`, `[0.000, 0.078, 0.019, 0.015, 0.015]`, `[-0.020, 0.079, 0.0195, 0.017, 0.017]`, `[-0.034, 0.082, 0.016, 0.016, 0.016]`, `[-0.040, 0.084, 0.010, 0.012, 0.012]`.
  Hals: `[-0.026, 0.080, 0.013, 0.012, 0.012]`, `[-0.036, 0.096, 0.011, 0.010, 0.010]`, `[-0.045, 0.110, 0.009, 0.009, 0.008]`, `[-0.049, 0.117, 0.008, 0.007, 0.007]`.
  Kopf (`nBot: 3`): `[-0.044, 0.116, 0.0105, 0.008, 0.009]`, `[-0.054, 0.113, 0.0115, 0.009, 0.010]`, `[-0.066, 0.104, 0.0095, 0.0075, 0.008]`, `[-0.076, 0.096, 0.008, 0.0065, 0.0065]`, `[-0.081, 0.092, 0.0065, 0.005, 0.005]`.
  Ohren `ConeGeometry(0.0045, 0.012, 6)`, z × 0,5, bei (±0,0075, 0,126, −0,046), 0,2 rad nach außen. Beine: 4 × `tube` (r 0,0055 → 0,0035, rad 8) von (±0,014, 0,068, ±0,024) über (±0,018, 0,045, ±0,033) nach (±0,021, 0,024, ±0,040).
- **Dunkles Holz** (`woodD` 0x8a5a30, gleiche Texturen): Kufen je Seite als `ExtrudeGeometry` eines Kreisringstücks (Mitte (0, 0,0945), Radien 0,0865 und 0,0945, Winkel −π/2 ± 0,85, `curveSegments` 20, Tiefe 0,006, Fase 0,0006), nach `rotateY(π/2)` bei x = ±0,021 (tiefster Punkt y = 0, Bogen wie bisher R 0,09). Endknäufe `CylinderGeometry(0.0065, 0.0065, 0.0064, 12)` an beiden Bogenenden, Achse X. 2 Querstreben `lathe([[0, -0.021], [0.003, -0.021], [0.003, -0.006], [0.0042, 0], [0.003, 0.006], [0.003, 0.021], [0, 0.021]], 8)`, Achse X, bei (0, 0,016, ±0,045).
- **Dunkel**: Hufe `CylinderGeometry(0.0042, 0.0046, 0.005, 8)` an den Beinenden; Nüstern `SphereGeometry(0.0010, 6, 4)` bei (±0,0040, 0,094, −0,0835).
- **Rot** (`red` 0xc0473d, `normalMap` filz): Sattel als `ExtrudeGeometry` des Seitenprofils (z, y) (−0,014, 0,097), (−0,012, 0,103), (−0,004, 0,0995), (0,004, 0,0985), (0,014, 0,100), (0,020, 0,104), (0,023, 0,097), Breite 0,036 in X, Fase 0,001. Sitzmulde bei z 0,004 auf y 0,0985. Sattelgurt `ribbon` 0,003 breit rund um den Rumpf bei z 0,004; Nasenriemen `TorusGeometry(0.0082, 0.0007, 4, 14)` quer um den Kopf bei Kopfzeile 4; Backenriemen und Zügel als `tube` r 0,0006 von (±0,0085, 0,098, −0,074) über (±0,014, 0,100, −0,045) nach (±0,010, 0,101, −0,016); Schleife um den Schweifansatz `TorusGeometry(0.0035, 0.0010, 5, 10)`.
- **Blau** (`blanket` 0x3f6f8e, `normalMap` filz): Satteldecke `ribbon` 0,040 breit quer über den Rücken von z −0,016 bis 0,026, 0,0006 über dem Rumpf, an den Seiten bis y 0,072; Saum mit `stitches` (Faden cremefarben im Punkte-Mesh).
- **Wolle** (`wool` 0xe8c85a, `roughness` 1, `normalMap` filz, 2 Meshes): Mähne aus 14 Strähnen `tube` (r 0,0013, 6 Segmente, rad 5) von `loftTop(hals, u)` für u = 0,05…0,95, abwechselnd links und rechts 0,014–0,020 lang herabhängend (Endpunkt x ±0,010, y −0,016, z +0,004 vom Start); 3 Stirnsträhnen 0,010 lang nach vorn. Schweif in `parts.tail` (Gruppe bei (0, 0,088, 0,046)): 7 Strähnen (r 0,0015 → 0,0008) nach (±0…0,006, −0,043, 0,016), mittlerer Punkt um 0,010 nach hinten ausgebaucht.
- **Messing**: 2 Zaumringe `TorusGeometry(0.0022, 0.0005, 4, 10)` bei (±0,0088, 0,098, −0,074); 2 Steigbügel `TorusGeometry(0.0040, 0.0007, 5, 12)` bei (±0,0205, 0,068, 0,002) an 0,012 langen roten Riemen; je Sattelseite 5 Polsternägel `SphereGeometry(0.0009, 6, 4)`; je Kufe außen 2 `screw(0.0016)` an den Beinansätzen, Kopf nach ±X.
- **Punkte** (`cream` 0xf4ead0): je Kufe außen 5 aufgemalte Tupfen `CylinderGeometry(0.0016, 0.0016, 0.0003, 10)` im Bogenabstand 0,3 rad; Blesse auf der Stirn als `leaf(0.010, 0.004, 0.0003)`.
- **Augen** (`eye`): `SphereGeometry(0.0028, 10, 8)` bei (±0,0108, 0,112, −0,058).
- Meshes: 11, etwa 5.300 Dreiecke.

## 6 Watte – geflickter Plüschbär
Charakter: abgeliebter Sitzbär mit Birnenbauch, Flicken, Halsschleife und einem lose hängenden Knopfauge. Maße 0,093 × 0,085 × 0,114.
- **Fell** (`fur` 0xb98a5e, `roughness` 1, Fellmaterial aus §1; alles hier durch `furShells(geo, 3, 0.0008)`): 
  Bauch `lathe([[0, 0.004], [0.018, 0.005], [0.029, 0.014], [0.0325, 0.028], [0.030, 0.044], [0.024, 0.058], [0.016, 0.067], [0, 0.070]], 16)`, z × 0,95. Kopf `SphereGeometry(0.025, 14, 10)`, Skalierung (1,04, 0,94, 0,98), bei (0, 0,083, −0,004). Ohren `SphereGeometry(0.0095, 8, 5)`, z × 0,55, bei (±0,020, 0,104, −0,004). Beine `SphereGeometry(0.013, 10, 7)`, z × 1,5, bei (±0,021, 0,0135, −0,030), 0,2 rad nach außen gedreht.
- **Arme** `parts.arms` (2 Meshes bei (±0,037, 0,05, −0,006), Material-Array `[fur, cream]`): `lathe([[0, 0.010], [0.007, 0.007], [0.0095, 0], [0.0095, -0.012], [0.0105, -0.018], [0.007, -0.0225], [0, -0.024]], 10)` mit `furShells`, in der Geometrie um ±0,25 rad um Z geneigt (Schulter zum Rumpf). Der Drehpunkt bleibt, die Schulter sitzt 0,010 darüber, die Pfote 0,024 darunter. Pfotenballen `CylinderGeometry(0.0055, 0.0055, 0.0008, 10)` bei lokal (0, −0,019, −0,0125), Achse Z.
- **Creme** (`cream` 0xe8d4a8, `normalMap` filz): Schnauze `SphereGeometry(0.0125, 12, 8)`, Skalierung (1,1, 0,85, 1), bei (0, 0,077, −0,027); Ohr-Innenseiten r 0,006 bei z −0,010; Fußsohlen `CylinderGeometry(0.0105, 0.0105, 0.0010, 14)` bei (±0,0245, 0,0135, −0,0500), Achse Z.
- **Flicken** (`patch` 0x5f8f9e, `normalMap` filz): Kugelausschnitt `SphereGeometry(0.0352, 6, 6, 0, 0.66, 0, 0.62)`, so gedreht, dass seine Mitte in Richtung (0, −0,05, −1) vom Punkt (0, 0,036, 0) zeigt, leicht (0,15 rad) verdreht aufgenäht.
- **Dunkel** (0x2a211c): gestickte Nase `SphereGeometry(1, 10, 6)`, Skalierung (0,0045, 0,0030, 0,0030), bei (0, 0,081, −0,0385); Kreuzfäden auf den Knöpfen.
- **Faden** (`thread` 0xf4ead0): Mund `tube` r 0,0004 von (0, 0,0785, −0,0392) nach (0, 0,0745, −0,0388), dann zwei Äste nach (±0,0040, 0,0725, −0,0375); 12 Kreuzstiche um den Flickenrand (je 2 gekreuzte Stiche 0,003 lang); je Sohle 3 Zehenstiche; Bauchnaht `stitches` von (0, 0,060, −0,026) bis (0, 0,048, −0,033).
- **Augen** (`eye`, Knöpfe): `lathe([[0, 0.0005], [0.0024, 0.0005], [0.0030, 0.0010], [0.0036, 0.0006], [0.0036, 0]], 12)`, Achse zur Kopfnormalen; links bei (−0,0105, 0,089, −0,0278), rechts kleiner (× 0,86), 0,0012 tiefer und 0,25 rad gekippt an einem 0,002 langen Faden.
- **Schleife** (`bow` 0xc0473d, `normalMap` filz): Halsband `TorusGeometry(0.0190, 0.0018, 5, 20)` liegend bei y 0,066, y × 1,3; zwei Schlaufen `TorusGeometry(0.0050, 0.0013, 5, 10)` bei (±0,0060, 0,066, −0,0215), Knoten `SphereGeometry(0.0024, 8, 6)`, zwei Bandenden `ribbon` 0,003 breit, 0,010 lang nach unten.
- Meshes: 9 (11 Draw-Calls), etwa 5.600 Dreiecke (Fell allein 4.300).

## 7 Flatter – bemalter Holzvogel
Charakter: gedrechselter Ziehvogel mit kecker Filzhaube, gezackten Brettflügeln an Lederscharnieren und Fächerschwanz. Länge 0,099 (Schnabel −0,047 bis Schwanz 0,052), Spannweite 0,098, Höhe 0,042, Rücken bei z 0,002 auf y 0,030 (Sitz).
- **Holz** (`wood` 0xd9a566, `roughness` 0,5, `map` + `normalMap` holz): `loft(…, { seg: 16, sub: 2, belly: 0.9 })` mit `[0.032, 0.021, 0.004, 0.003, 0.003]`, `[0.022, 0.020, 0.009, 0.007, 0.006]`, `[0.008, 0.019, 0.0135, 0.011, 0.009]`, `[-0.006, 0.019, 0.0145, 0.0115, 0.010]`, `[-0.018, 0.022, 0.012, 0.010, 0.008]`, `[-0.027, 0.0255, 0.0105, 0.0105, 0.008]`, `[-0.034, 0.026, 0.008, 0.007, 0.006]`, `[-0.038, 0.0255, 0.004, 0.0035, 0.003]`. Der Bauchteil bekommt `breast` 0xf4ead0 (cremefarben lackiert, `roughnessMap` kratzer).
- **Flügel** `parts.wings` (2 Gruppen bei (±0,011, 0,027, −0,004), drehen um Z; je ein Mesh mit `[woodD 0xb97a3d, breast, cloth]`): Brett als `ExtrudeGeometry` (Dicke 0,002 in Y, Fase 0,0004) des Umrisses (x nach außen, z): (0, −0,011), (0,014, −0,013), (0,030, −0,009), (0,038, −0,001), (0,036, 0,005), (0,030, 0,004), (0,027, 0,010), (0,020, 0,008), (0,017, 0,013), (0,009, 0,011), (0,006, 0,013), (0, 0,012); für links gespiegelt. Darauf 3 aufgemalte Streifen `ribbon` 0,002 breit parallel zur Vorderkante; darunter an der Hinterkante 3 Filzfedern `leaf(0.012, 0.005)`.
- **Leder** (`leather` 0x5a3a26, `roughness` 0,8): je Flügel ein Scharnierband `roundBox(0.008, 0.0006, 0.012)` über dem Drehpunkt (halb auf dem Rumpf, fest am Rumpf).
- **Filz** (`cloth` 0xc04a4a, `normalMap` filz): Haube aus 3 `leaf(0.010, 0.004)` bei (0, 0,034, −0,024), Fächer −0,5/−0,9/−1,3 rad nach hinten oben; Schwanz in `parts.tail` (Gruppe bei (0, 0,021, 0,030)): 3 `leaf(0.022, 0.008)`, Fächer −0,35/0/+0,35 rad um Y, 0,15 rad angehoben.
- **Schnabel** (`beak` 0xf2a030, `roughness` 0,35): oben `ConeGeometry(0.0040, 0.011, 8)` nach −Z bei (0, 0,0252, −0,0415), unten dasselbe × 0,7 um 0,12 rad geöffnet.
- **Augen** (`eye`): `SphereGeometry(0.0024, 10, 8)` bei (±0,0078, 0,0295, −0,0310); weiße Augenringe r 0,0036 und rote Wangenpunkte r 0,0022 als 0,0003 dicke Scheiben (creme im `breast`-Mesh, rot im Filz-Mesh).
- **Messing**: Drahtbeine `tube` r 0,0008 von (±0,006, 0,010, 0,004) nach (±0,007, 0,0012, 0,002), je 3 Zehen 0,005 lang (2 vorn, 1 hinten); je Scharnier 2 `screw(0.0012)`; Zugöse `TorusGeometry(0.0020, 0.0005, 5, 10)` bei (0, 0,013, −0,028); daran rote Schnur `tube` r 0,0005 nach (0,004, 0,0022, −0,034) mit Holzperle `SphereGeometry(0.0022, 8, 6)`.
- Meshes: 9 (13 Draw-Calls), etwa 3.200 Dreiecke.

## 8 Knirsch – Quietsch-Dino aus Gummi
Charakter: gedrungener Zweibeiner mit zu großem Kopf, grimmigen Brauenwülsten, Stummelarmen und Stützschwanz (steht auf zwei Füßen und Schwanzspitze). Glänzendes Hohlgummi mit Gussnaht und Quietschloch; der Spieler kann unter dem Bauch (y 0,022) stehen. Maße 0,157 × 0,042 × 0,082.
- **Gummi grün** (`green` 0x58b858, `roughness` 0,35, `normalMap` gummi): Rumpf mit Schwanz `loft(…, { seg: 20, sub: 2, belly: 0.8 })`:

  `[0.087, 0.004, 0.002, 0.002, 0.002]`, `[0.074, 0.007, 0.0045, 0.0045, 0.004]`, `[0.058, 0.016, 0.008, 0.008, 0.007]`, `[0.040, 0.028, 0.013, 0.012, 0.011]`, `[0.022, 0.036, 0.0185, 0.017, 0.015]`, `[0.004, 0.039, 0.020, 0.0185, 0.017]`, `[-0.012, 0.043, 0.0175, 0.016, 0.014]`, `[-0.022, 0.051, 0.0135, 0.012, 0.011]`, `[-0.028, 0.058, 0.0115, 0.010, 0.009]`

  Schädel `loft(…, { seg: 16, nBot: 4, sub: 2 })`: `[-0.026, 0.064, 0.012, 0.010, 0.008]`, `[-0.036, 0.066, 0.0145, 0.012, 0.009]`, `[-0.048, 0.064, 0.0135, 0.010, 0.007]`, `[-0.060, 0.061, 0.011, 0.007, 0.005]`, `[-0.068, 0.059, 0.008, 0.004, 0.004]`.
  Brauenwülste `SphereGeometry(0.005, 8, 6)`, Skalierung (1,2, 0,6, 1,4), bei (±0,0095, 0,0755, −0,047), 0,35 rad nach innen unten geneigt. Schenkel `SphereGeometry(0.011, 12, 8)`, Skalierung (0,8, 1,2, 1,1), bei (±0,016, 0,026, 0,012); Unterschenkel `CylinderGeometry(0.006, 0.0075, 0.014, 10)` bei (±0,017, 0,009, 0,010); Füße `SphereGeometry(1, 10, 6)`, Skalierung (0,008, 0,004, 0,012), bei (±0,017, 0,004, 0,002). Arme `tube` r 0,003 → 0,002 von (±0,013, 0,044, −0,018) nach (±0,015, 0,036, −0,028).
  Gussnaht: je eine `tube` (r 0,00035, 4-seitig, 24 Segmente) auf Rücken- und Bauchlinie von Rumpf und Schädel (`loftTop`, off −0,0001), Radius je Ring zufällig × 0,7…1,4 (`seeded(3)`).
  `shadeY` auf allem: unter y 0,012 um 0,25 dunkler.
- **Bauch** (`belly` 0xa8d070, sonst wie grün): der `belly`-Teil des Rumpfs.
- **Dunkelgrün** (`dark` 0x3c8a3c): 5 aufgemalte Rückenstreifen `ribbon` 0,004 breit quer über den Rücken (je ±0,9 rad um die Rückenlinie, 0,0003 über der Haut) bei u = 0,35…0,75.
- **Zacken** (`spike` 0xe0a63a, `roughness` 0,4): 7 Rückenplatten `ConeGeometry(r, h, 4)`, x × 0,35, entlang `loftTop` (Normale als Achse, 0,0005 versenkt): Schädel u 0,25 (h 0,006); Rumpf u = 0,92, 0,78, 0,64, 0,50, 0,36, 0,22 mit h 0,008, 0,010, 0,011, 0,009, 0,007, 0,005; r = 0,45·h. Krallen `ConeGeometry(0.0012, 0.004, 5)`: je Fuß 3 nach −Z, je Arm 2.
- **Schwarz** (0x1c1c20): Schlitzpupillen `SphereGeometry(1, 8, 6)`, Skalierung (0,0008, 0,0026, 0,0012), bei (±0,0128, 0,071, −0,0532); Nüstern `SphereGeometry(0.0011, 6, 4)` bei (±0,0038, 0,0625, −0,0672); Quietschloch-Scheibe r 0,0018 am Bauch bei z 0,006.
- **Blech**: Quietsch-Öse `TorusGeometry(0.0025, 0.0006, 5, 12)` um das Loch.
- **Maul** (`maul` 0x7a2a30, `roughness` 0,5): Gaumenplatte `roundBox(0.020, 0.001, 0.030)` bei (0, 0,0555, −0,050).
- **Zähne** (`tooth` 0xf4f1ea): oben fest 8 × `ConeGeometry(0.0014, 0.004, 5)` nach unten entlang des Schädelrands (x ±0,0085, z −0,040…−0,064), dazu 2 Fangzähne h 0,006 bei (±0,0060, 0,054, −0,066).
- **Augen** `parts.eyes` (2 Meshes, eigenes geteiltes Material `eye`): `SphereGeometry(0.0045, 12, 8)` bei (±0,010, 0,071, −0,050).
- **Kiefer** `parts.jaw` (Gruppe bei (0, 0,052, −0,038), dreht um X): Unterkiefer `loft(…, { seg: 12, nTop: 4 })` lokal `[0.002, 0, 0.012, 0.003, 0.005]`, `[-0.012, -0.001, 0.0125, 0.003, 0.005]`, `[-0.024, -0.001, 0.0095, 0.0025, 0.004]`, `[-0.031, 0, 0.006, 0.002, 0.0025]` (grün); 6 Zähne lokal (±(0,0095…0,0060), 0,004, −0,008/−0,017/−0,026); Zunge (`tongue` 0xd9707a, `roughness` 0,3) `SphereGeometry(1, 10, 6)`, Skalierung (0,007, 0,002, 0,012), lokal (0, 0,0030, −0,014).
- Meshes: 13, etwa 3.600 Dreiecke.

## 9 Feste Teile und Pose-Zusätze (in `updateToys`, nur wach)
| Teil | Art | Drehpunkt | Achse | bleibt |
|---|---|---|---|---|
| flitz `wheels` | 4 Meshes | (±0,0215, 0,011, ±0,032) | `rotation.x`, bei `rotation.z = π/2` | Radius 0,011 |
| flitz `key` | Gruppe | (0, 0,026, 0,056) | Z | ja |
| schnurr `key` | Gruppe | (0,0155, 0,016, 0,004) | X | ja |
| watte `arms` | 2 Meshes | (±0,037, 0,05, −0,006) | X | ja |
| flatter `wings` | 2 Gruppen, [0] links | (±0,011, 0,027, −0,004) | Z | ja |
| knirsch `jaw`, `eyes` | Gruppe, 2 Meshes | (0, 0,052, −0,038) | X | ja |

Neue, freiwillige Teile (immer mit `if (p.tail)` abfragen): `tail` bei schnurr, hoppel, flatter.
1. **Knirsch, Vorzeichen**: `p.jaw.rotation.x = -ja`. Heute dreht `+ja` die Kieferspitze nach oben in den Kopf (Punkt bei −Z wandert bei positiver X-Drehung nach +Y). Mit `-ja` klappt der Unterkiefer bis 0,58 rad nach unten auf. Zusätzlich `m.scale.y = 1 - 0.05 * toy.jaw` (Gummi staucht beim Biss).
2. **Watte, Vorzeichen**: `p.arms[i].rotation.x = sw` statt `-sw`. Der alte Arm war um den Drehpunkt symmetrisch; der neue hängt an der Schulter und muss mit der Pfote nach vorn oben (−Z) schlagen. Im Stand: `p.arms[i].rotation.z = (i ? -1 : 1) * Math.sin(t * 2) * 0.05`.
3. **Schnurr**: `p.tail.rotation.y = mov ? Math.sin(toy.dist * 160) * 0.35 : Math.sin(t * 1.5) * 0.08`.
4. **Hoppel**: `p.tail.rotation.x = -m.rotation.x * 1.5 + Math.sin(t * 2) * 0.03`.
5. **Flatter**: `p.tail.rotation.x = air ? -0.25 - m.rotation.x * 0.5 : Math.sin(t * 3) * 0.05`.
6. **Flitz**: beim Fahren `m.rotation.z = Math.sin(t * 40) * 0.006` (Blech klappert).

## 10 Abnahme (messbar, über `window.__winzling.makeToyMesh` und die Konsole)
1. Je Spielzeug: Meshes ≤ 25, Draw-Calls ≤ 25, Dreiecke ≤ 6.000 (Summe `position.count / 3` aller Meshes).
2. Alle sechs nacheinander bauen (kalter Start, mit Texturen): ≤ 60 ms auf einem Mittelklasse-Handy, ≤ 20 ms am Desktop; zweiter Durchlauf (Texturen im Cache) ≤ 25 ms am Handy. Es entstehen höchstens 7 Canvases, keiner größer als 256 px.
3. Jedes Material ist `MeshStandardMaterial`, steht genau einmal in `mats`, und `m.onBeforeCompile === THREE.Material.prototype.onBeforeCompile`.
4. Farblos-Prüfung: in jedem `color`-Attribut gilt |r − g| und |g − b| < 0,005; jede Textur ist grau. Nach `toyTint(toy, 0)` hat kein Material eine Sättigung über 0,3, und kein Teil leuchtet.
5. Teile-Prüfung: die Tabelle in §9 stimmt auf 0,0005 genau (`position` der Teile), `parts.wheels.length === 4`, `parts.arms.length === 2`, `parts.wings.length === 2`, `parts.eyes.length === 2`, und `parts.eyes[0].material === parts.eyes[1].material`.
6. Maße (Bounding-Box der Gruppe): tiefster Punkt y zwischen −0,0005 und 0,001; Höhe flitz ≤ 0,035, schnurr ≤ 0,032, hoppel ≤ 0,133, watte ≤ 0,118, flatter ≤ 0,043, knirsch ≤ 0,083; Breite und Länge höchstens 10 % über den Werten der Kapitel 3 bis 8.
7. Sitzflächen: Strahl von oben trifft bei flitz (0, 0,008) auf y 0,034 ± 0,001, bei hoppel (0, 0,004) auf y 0,0985 ± 0,0015, bei flatter (0, 0,002) auf y 0,030 ± 0,001 (jeweils x, z).
8. Flitz: der größte Radradius ist 0,011 ± 0,0001; die Räder berühren den Rumpf nicht (Abstand ≥ 0,0005).
9. Knirsch: bei `ja = 0,58` liegt die Kieferspitze unter y 0,040 und nichts vom Kiefer durchdringt den Schädel; bei `ja = 0,05` ist der Spalt zwischen den Zahnreihen kleiner als 0,003.
10. Sichtprüfung aus Spielerhöhe (Kamera 0,018 über dem Boden, 0,06 vor dem Spielzeug, Stufe „Schön“ und „Schnell“): Reifenstollen, Falz und Schlüssel (Flitz), Schnurrhaare und Naht (Schnurr), Maserung, Schrauben und Tupfen der Kufen (Hoppel), Fellkante im Gegenlicht und Kreuzstiche (Watte), gezackte Flügelkante und Scharnier (Flatter), Gussnaht und Zähne (Knirsch) sind klar zu erkennen. Schlafend wirkt jedes Spielzeug grau, wach farbig.
11. Bildrate: mit allen sechs im Bild fällt die Bildzeit gegenüber heute um höchstens 1 ms (Handy, Stufe „Schön“).
