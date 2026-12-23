# Winzling – Grafik-Spec „Spätnachmittag im Makro“

Basis: `index.html`, Three 0.169. Zeilennummern = Stand vor dem Umbau. Zwei Teile, parallel baubar: **A Welt** (Z. 903–1380, 4284–4450, 6468–6522, je 1 Zeile in den Importen und in `setWorld`), **B Figuren/Effekte/UI** (CSS/HTML 1–760, 1597–1676, 1727–1745, Puff-Update ~2564, 2959–3030, 3583–3900, 4143–4250, 4480–4595). Keiner fasst die Bereiche des anderen an.

## 0 Bildidee
Kinderzimmer um 17 Uhr, wie mit dem Makro-Objektiv fotografiert. **Die Sonne kommt nur durchs Fenster**: warmer Lichtfleck auf Teppich und Schreibtisch, sonst weiches Raumlicht, in der Ferne warmer Dunst. Aus 2 cm Höhe hat jede Fläche Struktur (Schlingen, Poren, Gewebe), Kanten sind gefast. Farben gedeckt, das Licht bringt die Wärme.

**Reihenfolge nach Wirkung pro Aufwand**: A4 Licht/Tonemapping/Dunst → A2 Mikrodetail → A1 + Fasen/Verschmelzen → Verdeckungs-Decals → B1 HUD → Fenster, Bücher, Bett → B4/B5 → Rest; „Kann“ erst, wenn die Abnahme steht.

**Palette (sRGB-Albedo)**: Wand `#e4d9c6` · Decke `#f5f0e6` · Lack (Leisten, Regal, Fensterrahmen) `#f2ede3` · Eichenboden `#b98a5c`, Fuge `#4a3220` · Teppich Grund `#9c4a3c`, Bordüre `#2c5466`, Creme `#e3d3ae`, Senf `#c9983e` · Bettgestell Nussbaum `#5e4030`, Matratze `#ece6da`, Kissen `#f6f1e8`, Decke `#56789a` mit Streifen `#dfe6ea` · Tischplatte Birke `#d6bb92`, Stahl `#2b2a28` · Stuhl Buche `#c49a6c`, Polster `#3f6b5c` · Regalrückwand `#e2dacb` · Bücher `#a8463c #2f5d73 #d49a35 #5c8450 #6f5596 #d8cfba #343b4a #c9735a`, Schnitt `#efe6cf` · Tür `#ece6da`, Messing `#b8975a` · Vorhang `#efe2c8` · Lampenschirme `#f5b82e` (Tisch), `#f3e6c8` (Decke) · Ball `#d9604f` · Himmel oben `#a9c8e2`, Horizont `#ffd9a0` · Dunst `#e9d3b0`.

## 1 Schnittstelle „Grafik-Kit“ (A: erster Commit, direkt nach `M`, Z. 1066; B beginnt mit B1/B2)
Import (A): `import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';`
```js
roundBox(w, h, d, r = 0.004, seg = 2)   // → Geometrie, zentriert, Außenmaße wie BoxGeometry(w,h,d), nicht indiziert; r ≤ 0.25*min(w,h,d)
tint(geo, hex, shade = null)            // → geo, nicht indiziert, mit Attribut color (linear). shade = { y0, y1, k }: unterhalb y0 Farbe*(1-k), linear bis y1 (gebackene Verdeckung)
softNormals(geo, rim = 0.04)            // → geo; Normalen im Randstreifen zur Kante biegen (gepolstert, Silhouette bleibt)
MATK = { matt, holz, stoff, metall, leucht }  // alle vertexColors: matt (rough .8), holz (.55 + Detail), stoff (1 + Detail), metall (metal .85, rough .35), leucht (MeshBasicMaterial, map = DEKO_ATLAS)
detailMat(mat, kind, o = {})            // kind 'holz'|'teppich'|'putz'|'stoff'; o = { scale, amp:[hell, normal, rau], fade:[a,b], knot:[u,v] }; → mat
getRoomEnv()                            // → PMREM-Textur oder null (Stufe Schnell)
softDot                                 // CanvasTexture 64², weicher runder Punkt (Partikel)
GFXU = { uDetail: { value: 1 } }        // globale Uniforms
```
B nutzt nur `roundBox`, `tint`, `MATK.matt/holz/metall`, `getRoomEnv`, `softDot`; Farbe nur über `tint`. Eigene ShaderMaterials brauchen die vier `logdepthbuf_*`-Chunks plus `<common>`. `polygonOffset` wirkt mit Log-Tiefe nicht: Decals liegen real 0,3 mm über der Fläche.

## 2 Teil A – Welt
### A1 Kollision bleibt bitgenau (Muss)
Statt `userData.colGeo` (verträgt sich nicht mit dem Verschmelzen je Material) werden **Kollisions- und Sichtkörper getrennt**. `buildCollider` bleibt unverändert; es liest auch unsichtbare Meshes in `solid`.
- `makeBuilders`: `box()` und `ramp()` erzeugen das Kollisions-Mesh exakt wie heute, setzen es `visible = false` und legen ein Sicht-Mesh (`roundBox`, gleiche Außenmaße und Transformation) in die Liste `vis`. Neue `opts`: `r`, `tint` (hex), `mat` (MATK-Schlüssel), `vis: false` (kein Sichtkörper), `geo` (eigene Sichtgeometrie).
- `add()` (Zylinder, Kugeln, Kabel, Tasse) bleibt sichtbarer Kollider, nur neue Materialien. In `buildShell` bleiben Boden, Wände, Decke sichtbare Kollider (Foto-Materialien); Fußleisten bekommen Sichtkörper mit Fase r 3 mm.
- Ende von `buildFurniture`: `vis` je Material per `mergeInto(decoRoot, …)` verschmelzen, `receiveShadow = true`; alle Kisten-Möbel ≤ 8 Draw-Calls.
- Regeln: Kantenradius ≤ 5 mm (Abweichung r·0,41 ≤ 2 mm), dünne Platten r = 0,25·Dicke. Weichheit nur über `softNormals` und Falten ≤ ±1,5 mm, nie über die Silhouette. Zierde in `deco` steht höchstens 2 mm vor, wo man hinkommt (Boden, Bett, Tisch, Regalbretter, Rampen); mehr nur ab 0,9 m über einer Lauffläche. Ziele, `DEMO_UPDRAFTS`, `DEMO_STRAYS`, Spielzeugplätze und alle Kollider-Zahlen bleiben.

### A2 Mikrodetail (Muss)
`makeDetailTex(kind)`: 256² RGBA als `DataTexture` (linear, Repeat, Mipmaps, anisotropy 4), kachelbar; `rg` = Höhengradient (0,5 = flach), `b` = Helligkeit, `a` = Rauheit. Höhenfelder:
- `teppich` (Kachel = 8×8 Schlingen): je Zelle, jede zweite Reihe um ½ versetzt, Kuppel `sqrt(max(0, 1 − 1.6·|d|²))` plus Faserstreifen ±0,15; `b` je Zelle zufällig ±0,12.
- `holz` (40 mm): 400 Poren-Ellipsen 14×1,5 px längs u plus Maserung `0.2·sin(2π·9·v + Rauschen)`. `putz` (30 mm): Wertrauschen, 3 Oktaven.
- `stoff` (8 mm = 16×16 Fäden): Leinwandbindung `over = (⌊16u⌋+⌊16v⌋)%2; h = over ? cu·(.6+.4·cv) : cv·(.6+.4·cu)` mit `cu = |sin(16πu)|`.

`detailMat` setzt `onBeforeCompile` und `customProgramCacheKey = () => 'wd' + WD_Q`. Es gibt genau zwei Programmvarianten: `WD_Q 0` (Schnell: 1 Abruf, nur Helligkeit) und `WD_Q 1`. Kernstück:
```glsl
// Vertex, nach <project_vertex>
vWdP = (modelMatrix * vec4(transformed, 1.0)).xyz;  vWdN = normalize(mat3(modelMatrix) * objectNormal);
// Fragment, ersetzt #include <map_fragment>
vec3 wdA = abs(vWdN);
vec3 wdT = wdA.y > .5 ? vec3(1,0,0) : vec3(0,1,0);                     // Maserung: liegend längs x, stehend senkrecht
vec3 wdB = wdA.y > .5 ? vec3(0,0,1) : (wdA.x > .5 ? vec3(0,0,1) : vec3(1,0,0));
vec2 wdUv = vec2(dot(vWdP, wdT), dot(vWdP, wdB)) / uWdScale;
float wdF = uDetail * (1. - smoothstep(uWdFade.x, uWdFade.y, length(vViewPosition)));
#ifdef USE_MAP
  vec2 mUv = vMapUv;
  if (uKnot.x > 0.) { mUv = mix(vMapUv, (floor(vMapUv / uKnot) + .5) * uKnot, step(.01, wdF)); wdUv = vMapUv / (uKnot * 8.); }
  diffuseColor *= textureGrad(map, mUv, dFdx(vMapUv), dFdy(vMapUv));
#endif
vec4 wd = texture2D(uWdTex, wdUv);
#if WD_Q > 0
  vec4 wd2 = texture2D(uWdTex, wdUv * .23 + .37);
#else
  vec4 wd2 = vec4(.5);
#endif
diffuseColor.rgb *= 1. + wdF * uWdAmp.x * ((wd.b - .5) * 2. + (wd2.b - .5));
// nach <normal_fragment_maps>, nur WD_Q 1
vec2 wdG = (wd.rg - .5) * 2. + (wd2.rg - .5);
normal = normalize(normal - wdF * uWdAmp.y * (wdG.x * (viewMatrix * vec4(wdT, 0.)).xyz + wdG.y * (viewMatrix * vec4(wdB, 0.)).xyz));
// nach <roughnessmap_fragment>, nur WD_Q 1
roughnessFactor = clamp(roughnessFactor + wdF * uWdAmp.z * (wd.a - .5), .04, 1.);
```
**Knoten-Trick Teppich**: `uKnot = (0.002/1.6, 0.002/1.1)`: nah wird die Teppichtextur je 2-mm-Schlinge einmal abgetastet, das Muster ist knüpfscharf statt matschig und deckungsgleich mit den Schlingen.

| Material | kind | scale (m) | amp hell/normal/rau | fade (m) |
|---|---|---|---|---|
| Boden | holz | 0.04 | .22 / .5 / .35 | .6 – 2.5 |
| Teppich | teppich | (knot) | .55 / 1.4 / .2 | .35 – 1.2 |
| Wand, Decke | putz | 0.03 | .10 / .6 / 0 | .35 – 1.2 |
| MATK.holz | holz | 0.04 | .25 / .5 / .35 | .6 – 2.5 |
| MATK.stoff | stoff | 0.008 | .30 / .9 / .1 | .25 – 0.9 |

Grundtexturen in Palettenfarben; in `woodTex` die 2500 Staubflecken, in `rugTex` die 40 000 Sprenkel streichen (spart Startzeit), Rauten abwechselnd Creme/Senf. Der alte Bump-Weg (`GFX.detail`, `detailMats`) entfällt.

### A3 Möbel und Zierde (Muss, außer „Kann“)
`DEKO_ATLAS`: ein Canvas 1024², ein Material. Felder: 8 Buchrücken (Graustufen: Band, Titelzeilen, Prägelinien; Farbe aus der Vertexfarbe), 3 Poster (Rakete mit Maßstrich „2 cm“, Bergpanorama, Kinderzeichnung), Laptop-Bildschirm, Tastatur, Fensterblick, Türfüllung.
- **Bett**: Gestell, Beine `MATK.holz` r 5 mm, Kopfteil mit 2-mm-Füllung. Matratze, Kissen: `roundBox` r 5 mm + `softNormals` (rim .04 / .06). Decke und Decken-Rampe: Sichtgeometrie 24×1×24, Falten `±1,5 mm·sin` (Wellenlänge 8 cm), Normalen aus 4-fach überhöhter Höhe, Streifen per Vertexfarbe, `MATK.stoff`. Karton mit Deckelrand.
- **Tisch/Stuhl**: Platte Birke mit dunklerer Kante, Stahlbeine r 4 mm; Stuhl Buche, Sitz in Polsterfarbe + `softNormals`, Beine r 5 mm.
- **Tischdinge**: Laptop `MATK.metall`, Tastatur und leuchtender Bildschirm als Atlas-Flächen 0,5 mm davor (`MATK.leucht`). Tasse: eigene 256×128-Textur (roter Ring + „W“). Stiftspitzen als deco. Lampenschirm `LatheGeometry`, innen leuchtend.
- **Regal**: Bretter r 2 mm, Rückwand (deco, x 1,995) mit `shade`. Bücher: `bookGeo(d, h, t, hex, variante)` = Box mit Vertexfarbe, Oberseite Schnittfarbe, Rücken (−x) mit Atlas-UV; alle Bücher ein Mesh; Lage, Maße, Neigung aus `seeded(21)` unverändert.
- **Fenster**: Blick-Ebene mit Atlas-Feld (Himmel → Horizont, Sonnenschein, dunstige Dächer `#8d9a86`), Farbe ×1,6. Rahmen, Fensterbank Lack r 3 mm. Vorhänge (deco, x 0,12–0,34 und 1,46–1,68, y 0,98–2,15, 16 Falten à 2 cm, `emissive #3a2c18`), Messingstange.
- **Tür**: zwei Füllungen (Atlas + 2-mm-Leisten), Zarge 6 cm breit und 2 mm vor der Wand, Klinke Messing bei y 1,05. **Wand**: 3 gerahmte Poster (deco, y > 1,1). **Pendelleuchte**: Papierschirm Ø 0,4 m bei H − 0,35 statt der Scheibe (`lampMesh` bleibt).
- **Verdeckung**: `aoDecal(w, d, x, z, k)` = dunkle Ebene mit weichem Kastenverlauf, 0,3 mm über dem Boden, `depthWrite: false`: unter Bett (1,0×2,0, k .55), Tisch (.35), Regal, Stuhl, Ball, Karton, je Bein Ø 6 cm (.5). Dazu `aoShell`: 25 cm breite Streifen mit Vertex-Alpha an allen Boden-, Decken-, Wandkanten (k .30). Zusammen ≤ 2 Draw-Calls.
- **Kann**, in dieser Reihenfolge: K1 echte Teppichschlingen um die Kamera (`InstancedMesh`, 6-Dreieck-Bögen 1,5 mm hoch, Raster 1,5 mm am Weltgitter, Lage/Farbe im Vertex-Shader aus `rugTex`, zum Rand bei 6 cm auf 0; Schön 6000, Kino 14 000). K2 Lichtschacht (additives Prisma vom Fenster entlang der Sonne, Deckkraft .035). K3 Teppichfransen. K4 Farbkorrektur-Pass in Kino.

### A4 Licht, Dunst, Stufen (Muss)
- `renderer.toneMapping = THREE.NeutralToneMapping`, Belichtung 1,0 (prüfen, dass `OutputPass` 0.169 Neutral kennt, sonst AgX 1,1).
- `buildLights(…, o)`: neues `o.mood`. Ohne Angabe **exakt die heutigen Werte** (Foto- und Scan-Räume). `mood: 'abend'` (nur `buildDemoRoom`): Sonne `#ffd2a0`, Stärke 3,4, Ziel `(0.1, 0, 0.6)`, Position `(1.38, 2.48, −3.16)` (32°, trifft durchs Fenster den Teppich = Aufwind „Sonnenfleck“). Hemisphäre `#fff0dc` / `#a98562`, Deckenlicht `#ffd9a8`, Stärke 3, bei H − 0,35. Zusätzlich `sun.userData.hemi`.
- **Wandblende** (nur 'abend', in `deco`): vier Boxen bei z = −D/2 − 0,06, die die Wandfläche bis auf 1,2×1,0 um (0,9; 1,55) füllen, `colorWrite: false`, `castShadow: true`. Sonne fällt nur noch durchs Fenster.
- `makeRoomEnv()`: 6 `MeshBasicMaterial`-Flächen in Wand-, Decken-, Bodenfarbe, Fensterrechteck (5, 4.4, 3.6), einmal `PMREMGenerator.fromScene(…, 0.04)`. Ersetzt `RoomEnvironment`.
- `applyWorldLook()` (neu, Aufruf am Ende von `setGfx` und `setWorld`): Demo = `state.world.kind === 'demo'`.

| | Schnell | Schön | Kino |
|---|---|---|---|
| Environment | aus | Demo an (0,6) | an (Demo 0,75, sonst 0,3) |
| Hemisphäre Demo | 1,0 | 0,45 | 0,45 |
| Dunst `FogExp2('#e9d3b0', 0.05)`, nur Demo | an | an | an |
| `WD_Q` / Verdeckungs-Decals | 0 / an | 1 / an | 1 / an (k ×0,6, GTAO übernimmt) |
| Staub im Licht (`softDot`, nur im Sonnenkegel sichtbar) | aus | 120 | 260 |
| Schatten | wie heute | wie heute | wie heute |
| Post | – | – | GTAO radius .05, scale 1.1 · Bokeh maxblur .006 · Bloom .28 / .5 / .85 · Vignette wie heute |

- Foto-Raum: Foto-Materialien erhalten `envMapIntensity = 0`, `fog: false`, kein `detailMat`; Ersatzflächen (Putz, Holz) dürfen Detail tragen. Detail ist welt- bzw. UV-bezogen und verträgt `s`.
- Start: Zeit für alle Texturen plus Env messen, `console.info('[gfx] ms', …)`; `window.__gfx = { ms, calls: () => renderer.info.render.calls }`.

## 3 Teil B – Figuren, Effekte, UI
### B1 HUD (Muss)
- `.hud-box`: Papierzettel statt Glas: `background: rgba(251,243,220,.94)`, `color: var(--ink)`, kein Rand, `border-radius: var(--r-paper)`, `box-shadow: var(--sh-lie)`, `backdrop-filter` streichen, `::before` Klebestreifen 28×10 px; Drehung tl −.6°, tr .5°, br −.4°. `.hud-label` in `var(--ink-soft)`. `#hud-tl` höchstens `min(300px, 30vw)` (≤ 640 px wie heute).
- `#hp-bar`, `#toy-bar`, `#boss-track`: Maßband (Papierspur, 2-px-Tuscherand, Striche alle 10 %), Füllung `--eraser` → `--pencil`. `.tool`, `#toy-prompt`: Papier-Etikett mit Lochung, gesperrt gestrichelt.
- `#toast`: Haftnotiz `#ffe9a6`, Tusche-Schrift ohne Schatten, Bungee `clamp(15px, 2.2vw, 22px)`. Bei `(pointer: fine)`: `top: calc(12px + env(safe-area-inset-top))`, Breite `min(520px, 36vw)`, also oben statt in der Bildmitte. Die `pointer: coarse`-Positionen bleiben (auf Touch abgestimmt).
- `#crosshair`-Striche zusätzlich `box-shadow: 0 0 0 1px rgba(29,26,23,.55)`. IDs, Struktur, Skripte unverändert.

### B2 Menü (Muss)
- `#menu::before`: Schneidematte statt Verlauf: `#24443f`, 24-px-Raster in `rgba(251,243,220,.06)`, Breite `min(444px, 100%)`, rechts 14 px Maßband-Kante (Papier, Striche alle 8 px), Schatten `8px 0 24px rgba(0,0,0,.35)`. Bei ≤ 700 px und im Querformat vollflächig ohne Kante.
- `#menu::after`: Vignette `radial-gradient(120% 90% at 65% 55%, transparent 55%, rgba(15,13,11,.38))`, `pointer-events: none`.
- Navigationszeilen als Karteikarten: abwechselnd `rotate(−.4deg)` / `rotate(.3deg)`, links 6-px-Farbreiter (`--stamp`, `--pencil`, `--mint`, `--eraser`), Hover richtet gerade. `#menu-fig` Breite `min(38vw, 520px)`.

### B3 Figur und Bühne (Muss)
- `gCap` mit 4 Kappen- und 12 Umfangssegmenten, `gSph` 16×10. Gelenkkugeln an Ellbogen (r 0,09) und Knie (r 0,105) in der Gelenkgruppe, per vorhandenem `mergeInto` mit dem unteren Segment verschmolzen. Radien: Oberarm 0,09 → Unterarm 0,085; Oberschenkel 0,115 → Schienbein 0,10. Draw-Calls der Figur steigen nicht; Gelenknamen und `applyLook` bleiben.
- Bühne: `stage.scene.environment = getRoomEnv()` je Frame; Hauptlicht `#ffd2a0` 2,8, Gegenlicht `#bfd8ff` 1,2; Radiergummi-Sockel als `LatheGeometry` mit 1-mm-Fase.

### B4 Nadelschleuder (Muss)
`makeSling()` neu, gleiche Hüllmaße, **Mündung bleibt (0, 0.0005, −0.0085)**, weiter 2 Meshes: (1) `MATK.holz`: Wäscheklammer aus zwei `roundBox`-Schenkeln (2,0×1,1×7,5 mm, r 0,3 mm, `#d9b98a`), Griff = Bleistiftstummel (Sechskant Ø 1,6 mm, `#f5b82e`, Radiergummi `#e86a6a`), rotes Gummiband `#c94f3f`. (2) `MATK.metall`: Nähnadel als Lauf (Ø 0,35 mm, 6 mm, Öhr hinten), Drahtfeder, Büroklammer-Kimme. Gilt für Ego-Waffe und Figur.

### B5 Gegner (Muss)
- Fussel: Körper glatt (kein `flatShading`), `#9a8fa6`. `hairGeo` wird ein Mesh aus 220 dreiseitigen Spitzbüscheln (Länge 0,45–0,8, Fuß 0,06), Vertexfarbe `#5b5365` → `#d9d2e2`, gemeinsames Standardmaterial rough 1.
- Milbe: Vertexverlauf `#b5473c` → unten `#6e2620`, rough .3; Beine als verschmolzene dreiseitige Röhren Ø 0,09 entlang der heutigen Punkte.
- Augen: beide Augäpfel ein Mesh (eigenes Material, blitzt); Pupillen, Glanzpunkt, Lider ein Mesh (Fussel Schlupflid, Milbe Zornlid). ≤ 4 Draw-Calls je Gegner (heute 6); `ownMaterials`/`flashMats` bleiben.

### B6 Effekte und Ziele
- Muss: `addTracer` = gepoolter (8) dreiseitiger Zylinder Ø 0,25 mm, additiv `#fff1b0`, 0,09 s, schrumpft vom Ende her; Mündungsblitz (`glowSprite`, 40 ms). `addPuff`: `map: softDot`, `depthWrite: false`, Farbstreuung ±12 %, Signatur gleich; in Schnell halbe Partikelzahl.
- Muss: Splitter = gestreckter Kristall (Oktaeder, y ×1,5), metalness .6, rough .12, `emissiveIntensity` .9, Lichtpfütze am Boden. Nest nutzt die neue Haargeometrie. `parts.core/glow/mat/hairs` bleiben.
- Kann: `addImpact(at, color)` (Ring 0,25 s + 6 Funken). Spielsachen: Kisten über `roundBox`, Kugeln 16×12; Maße, `parts`, `toyTint`, Physik unverändert.

## 4 Abnahme (prüfbar)
1. Kollider des Demo-Zimmers: Vertex-/Indexzahl und Prüfsumme über `attributes.position.array` vor und nach dem Umbau identisch.
2. Kapitel 1 samt Bett-Rampe, Stuhl → Tisch, Regalbrett ohne Schweben oder Einsinken über 2 mm; Aufwinde wie zuvor.
3. `__gfx.calls()` im Spiel, Demo, ohne Gegner: Schnell ≤ 110, Schön ≤ 140. `__gfx.ms` ≤ 1000 auf Mittelklasse-Handy (Desktop ≤ 250).
4. Schnell hält auf dem Testhandy die heutige Bildrate (± 3 fps).
5. Aus 2 cm Höhe (Schön): scharfe Teppichknoten, Schlingen und Holzporen erkennbar; kein Flimmern beim Laufen, kein Sprung an der Ausblendgrenze.
6. Sonnenfleck nur hinter dem Fenster; unter dem Bett erkennbar, nicht schwarz, mit weichem Rand; Decke hell; Teppichrot nicht neon.
7. Foto-Wand vor/nach bis auf Tonemapping gleich (kein Detail, Dunst, Spiegelung); Scan-Raum-Licht unverändert.
8. Stufenwechsel mehrfach ohne Fehler und Leck (`renderer.info.memory` stabil); höchstens 2 Detail-Programmvarianten.
9. Gegner blitzen bei Treffer; Figur ohne sichtbare Lücken in Lauf-, Gleit-, Kletterpose; Mündungslinie trifft das Fadenkreuz.
10. UI bei 320, 390 (hochkant), 844×390, 1440×900: nichts überlappt, Kontrast ≥ 4,5:1, Tastatur/Fokus wie zuvor, Einblendung am Desktop nicht in der Bildmitte, `prefers-reduced-motion` ohne Bewegung.
11. Keine neuen externen Dateien außer `RoundedBoxGeometry.js`; Konsole ohne Warnungen.
