# Winzling – Spec „Klang“ (echte Geräusche, Musik, Erzählstimme, 4 Bilder)

Stand: Commit 7b626ee, Zeilennummern aus `index.html`. Heute: nur Oszillator-Piepser (`blip` 2568, `sfx` 2583 und 7423, `boomSound` 2609, Motor-Oszillator `engineSet` 7408), keine Musik, kein Raumklang, ein Regler (`settings.volume`, `masterGain`). Ziel: Der Winzling hört das Zimmer aus 2 cm Höhe. Alles nah mikrofoniert, klein und trocken; der Raum selbst klingt riesig und weit weg.

Feste Regeln:
- Erzeugt wird mit ElevenLabs: Effekte `eleven_text_to_sound_v3`, Musik `eleven_music_v2_5` (instrumental), Sprache `eleven_v4`, Bilder mit dem Bildwerkzeug. Kein Meshy, keine 3D-Modelle.
- Fehlt `klang.js` oder ist ein Klang noch nicht dekodiert, spielt genau der heutige Synthesizer-Klang. Kein Aufruf darf werfen.
- Kollider und Wege des Demo-Zimmers bleiben bitgleich. Bilder ersetzen nur Pixel in vorhandenen Atlas-Zellen.
- Das Spiel bleibt ohne Server, ohne `fetch` und ohne Upload lauffähig.

## 1. Assets

Prompts sind englisch und beschreiben nur Quelle, Textur und Raum. Jede Datei kommt als MP3 und wird vom Bauskript geschnitten (Stille weg, 5 ms Ein- und Ausblende). „Dauer“ ist die bestellte `duration_seconds` (Mindestwert 0,5), in Klammern die Länge nach dem Schnitt. „Var.“ ist die Zahl getrennter Generierungen mit demselben Prompt. „Lautst.“ ist der Gain vor dem Effekt-Bus. R = räumlich über Panner.

### 1.1 Effekte (32 Schlüssel, 47 Dateien, alle `loop: false` außer den zwei Schleifen)

| Schlüssel | Prompt (englisch) | Dauer | Var. | Verwendung | Lautst. |
|---|---|---|---|---|---|
| `shoot` | Tiny steel sewing needle fired from a small spring slingshot, thin sharp twang with a short airy whip, very close microphone, dry | 0,5 (0,25) | 2 | `tryFire` 4712, Waffe `nadel` | 0,50 |
| `gummi` | Several rubber bands snapping forward at once, fat elastic thwack with a short rubbery flutter, close microphone, dry | 0,5 (0,35) | 2 | `tryFire` 4712 | 0,70 |
| `klammer` | One small metal paperclip flicked off a spring, bright thin metallic tick with a tiny ping, extremely short, close, dry | 0,5 (0,10) | 3 | `tryFire` 4712 (Dauerfeuer) | 0,35 |
| `murmel` | Glass marble launched out of a cardboard tube by a spring, hollow low thoonk with a soft tube resonance, close, dry | 0,5 (0,30) | 2 | `tryFire` 4712 | 0,65 |
| `knall` | Small paper pellet thrown by hand, short soft cloth whoosh with a faint paper rustle, close, dry | 0,5 (0,25) | 1 | `tryFire` 4712 | 0,45 |
| `brause` | Fizzy effervescent tablet rocket taking off, rising hiss of bubbling fizz and a short pressurised whoosh, close, dry | 1,0 (0,8) | 1 | `tryFire` 4712 | 0,70 |
| `reload` | Small plastic toy magazine pushed in, light click then a tiny spring clack, close microphone, dry | 0,5 (0,40) | 1 | `reload` 4659 | 0,45 |
| `hit` | Small object thudding into a ball of felt and lint, soft muffled thump with a faint dusty tick, close, dry | 0,5 (0,15) | 3 | `hurtEnemy` 7009, `hitBoom` 4366, `damageTarget` 4575, `damageBoss` 7034; R | 0,55 |
| `bounce` | Glass marble bouncing once on a wooden floor, bright hard glassy tick with a short woody ring, small room | 0,5 (0,15) | 3 | `stepShots` 4636; R | 0,45 |
| `pop` | Ball of dust and lint bursting apart, soft fluffy puff with a light airy pop and settling dust, close, dry | 0,6 (0,5) | 2 | `killEnemy` 6999, `destroyNest` 3661; R | 0,70 |
| `hurt` | Dull thump of something soft hitting a small cloth body, short fabric rustle, close, muffled | 0,5 (0,30) | 2 | `stepEnemies` 3776/3780, `damagePlayer` 7052 | 0,60 |
| `boom_klein` | Party cracker snapping, sharp paper bang with a crackle of confetti paper, medium room, short tail | 0,8 (0,7) | 2 | `boomVisual` 4211, `size` < 1; R | 0,85 |
| `boom_gross` | Large fizzy explosion, deep chest thump followed by sizzling bubbling fizz and scattering grit, big reverberant bedroom, long tail | 1,8 (1,6) | 1 | `boomVisual` 4211, `size` ≥ 1; R | 1,00 |
| `schritt_teppich` | One tiny footstep pressing into thick wool carpet loops, soft muffled fibre crunch, extremely close microphone, dry | 0,5 (0,18) | 4 | neu `schritt()` in `stepPlayer` bei 3497 | 0,30 |
| `schritt_holz` | One tiny hard-soled footstep on a varnished wooden floorboard, light dry tap with a faint hollow knock, extremely close, dry | 0,5 (0,15) | 4 | wie oben, sonst überall | 0,32 |
| `sprung` | Quick small cloth whoosh of a tiny figure pushing off, light fabric swish, close, dry | 0,5 (0,20) | 1 | `stepPlayer` 3454 | 0,30 |
| `landung` | Two small feet landing together on a soft surface, low padded thud with a little cloth rustle, close, dry | 0,5 (0,25) | 2 | `stepPlayer` 3482 (ersetzt den `blip`) | 0,50 |
| `mantle` | Small hands gripping a wooden edge and pulling up, short fabric scrape and a soft effortful shuffle, close, dry | 0,6 (0,5) | 1 | `startMantle` 3186 | 0,40 |
| `hookThrow` | Thin thread unreeling fast from a spool with a light metal hook whistling through the air, short rising whirr, close, dry | 0,5 (0,35) | 1 | `fireHook` 3259 | 0,45 |
| `hookHit` | Bent paperclip hook biting into wood, sharp small metallic clink with a tight thread twang, medium distance, small room | 0,5 (0,25) | 2 | Zeile 3269; R am Ankerpunkt | 0,60 |
| `gleiter_auf` | Small sheet of paper and thin fabric snapping open in the air, crisp unfold flap, close, dry | 0,5 (0,30) | 1 | `openGlide` 3355 (statt `sfx.pick`) | 0,50 |
| `gleiter_wind` | Steady wind rushing past a small taut paper wing, soft airy hiss with gentle fabric flutter, constant, no gusts | 4,0, `loop: true` | 1 | neu in `stepGlide`, Gain und Tonhöhe nach `glide.v` | 0,35 |
| `pick` | Tiny glass shard picked up, bright delicate crystalline chime with a short sparkle, close, dry | 0,6 (0,5) | 2 | `stepCrumbs` 3707, `takeSupply` 4381, `giveWeapon` 4388, `stepObjectives` 5102 | 0,50 |
| `goal` | Short rising three-note flourish on a toy music box and glockenspiel, warm and bright, small room, clean ending | 1,5 (1,3) | 1 | `completeObjective` 4966, `winGame` 5124 | 0,60 |
| `wake` | Wind-up toy key being cranked four fast ratchet clicks, then a small bright bell ding, close, dry | 1,2 (1,0) | 1 | `wakeToy` 6855 | 0,55 |
| `fussel_laut` | Small fuzzy creature murmuring, soft dry chittering and a low papery purr, close, dry | 0,8 (0,6) | 3 | neu in `stepEnemies` 3721, Zufallstakt; R | 0,35 |
| `fussel_alarm` | Small fuzzy creature startled, short rising squeaky chirp with a dry rattle, close, dry | 0,5 (0,35) | 2 | `stepEnemies` 3744, Flanke von `alert`; R | 0,50 |
| `roar` | Rubber toy dinosaur roaring, squeaky squeezed-rubber growl with a low throaty rumble, medium room | 1,5 (1,2) | 1 | `sfx.roar(k)` 7030, 7340, 7355; Tonhöhe 1,15 − 0,3·k; R | 0,90 |
| `bite` | Rubber toy jaws snapping shut, hollow rubbery clap with a short squeak, close, dry | 0,5 (0,25) | 1 | `stepBoss` 7334; R | 0,70 |
| `boss_schritt` | Heavy rubber toy foot stomping on a wooden desk, deep dull thud with a slight rubbery squelch, medium room | 0,5 (0,35) | 2 | neu in `stepBoss`, über `toy.stepT` (6685); R | 0,70 |
| `motor` | Clockwork motor of a wind-up toy car running, steady fast mechanical whirr with fine gear ticking, constant speed, close, dry | 3,0, `loop: true` | 1 | `engineSet` 7408 (ersetzt den Oszillator) | 0,40 |
| `ui_klick` | Pencil tip tapping once on a paper desk pad, soft short woody tick, close, dry | 0,5 (0,08) | 1 | neu: ein `click`-Lauscher auf `#menu`, `#pause`, `#win` für `.btn`, `.tab`, `.card` | 0,30 |

**Stand 31.12.2026:** Die Schritte stammen jetzt aus je zwei langen Geh-Aufnahmen und werden mit `tools/schritte_schneiden.py` geschnitten (je 6 gleich laute Varianten, weicher Anfang, langes Ausklingen). Schrittlänge 23 mm beim Gehen und 34 mm beim Rennen, gekoppelt an das Kopfwippen; links und rechts leicht versetzt; Bett und Decke klingen wie der Teppich. Neu ist `doppelsprung`.

Synthesizer bleiben (kurze Signaltöne, passen so): `empty`, `swap`, `kill`, `stall`, `sleep`, `nope`, `tick`, `hop`, `land`, `ring`, `flap`.

### 1.2 Raumklang (Schleifen, `loop: true`, nicht räumlich)

| Schlüssel | Prompt | Dauer | Verwendung | Lautst. |
|---|---|---|---|---|
| `raum` | Quiet children's bedroom in late afternoon, very soft room tone, faint birds and distant street through a closed window, a slow clock ticking far away, calm and steady | 12 | läuft in `play`, `paused`, `dead`, `won` | 0,22 |
| `hoehe` | High open air far above the ground, soft steady wind with a low hollow whistle, wide and empty, constant | 12 | Gain = `clamp((y − floorY − 0,35) / 0,9, 0, 1)`; `raum` sinkt dabei auf 60 % | 0,30 |

### 1.3 Musik (instrumental, ohne Intro und ohne Ausklang, gleichmäßige Dichte, damit die Überblendung Ende auf Anfang trägt)

| Schlüssel | Prompt | Dauer | Schleife | Zustand | Lautst. |
|---|---|---|---|---|---|
| `menu` | Cozy playful instrumental, music box, toy piano and soft upright bass, slow waltz feel, warm bedroom at dusk, steady texture from first to last second, no intro, no ending | 32 | ja | `menu`, `foto`, `calib` | 0,55 |
| `erkunden` | Light curious instrumental for exploring a giant room as a tiny person, pizzicato strings, kalimba, soft clarinet, sparse brushed percussion, sense of wonder and scale, steady texture, no intro, no ending | 64 | ja | `play` ohne Kampf | 0,45 |
| `kampf` | Playful tense action instrumental, toy drums, snappy staccato strings, muted brass stabs, fast ticking clockwork rhythm, mischievous not dark, steady intensity, no intro, no ending | 40 | ja | `play` mit Kampf, Boss | 0,55 |
| `sieg` | Short triumphant fanfare, glockenspiel, toy trumpet and warm strings, joyful, clear final chord | 10 | nein | `won`, danach `menu` auf 60 % | 0,65 |

### 1.4 Erzählstimme (deutsch, `eleven_v4`, je Zeile höchstens 3 s)

Stimme: warme Hörspiel-Erzählerin, etwa 40, ruhig, leicht verschmitzt, nah am Mikrofon, trockener Raum, klares Hochdeutsch, nicht kindlich überdreht. Stimme über `creative_list_voices` wählen oder mit `creative_design_voice` anlegen; dieselbe `voice_id` für alle Zeilen. Jede Zeile läuft höchstens einmal pro Sitzung. Abschaltbar mit `settings.voice`. Der Toast bleibt, die Stimme kommt dazu.

| Schlüssel | Text | Auslöser |
|---|---|---|
| `v_start` | „Du bist zwei Zentimeter groß. Na dann, los.“ | `startGame(true)` 2715 |
| `v_haken` | „Der Enterhaken gehört dir.“ | dort, wo `state.tools.hook` wahr wird (in `completeObjective` 4959 ff.) |
| `v_kap2` | „Kapitel zwei. Das Möbelgebirge.“ | `recomputeChapter` 4944, c = 2 |
| `v_gleiter` | „Der Gleiter trägt dich.“ | dort, wo `state.tools.glider` wahr wird |
| `v_kap3` | „Kapitel drei. Der Gipfel.“ | `recomputeChapter` 4944, c = 3 |
| `v_fund` | „Der Ohrstecker! Bring ihn ins Lager.“ | `stepObjectives` 5102 |
| `v_boss` | „Oh je. Knirsch ist wach.“ | `startBossWake` 7026 |
| `v_zahm` | „Knirsch ist gezähmt.“ | `defeatBoss` 7037 |
| `v_tod` | „Halb so wild. Zurück ins Lager.“ | `die` 3795, nur beim ersten Tod |
| `v_sieg` | „Geschafft. Das Leuchtfeuer brennt.“ | `winGame` 5120, 0,8 s nach dem Stempel |

Passt eine Zeile in einem Scan nicht (kein Ohrstecker, kein Knirsch), entfällt sie von selbst, weil der Auslöser nie läuft.

### 1.5 Bilder (höchstens 4, JPEG Qualität 80, ohne Schrift im Bild)

Sie werden nach dem Laden mit `drawImage` in die bestehenden Zellen von `DEKO_ATLAS` (1473) gemalt, danach `needsUpdate = true`. UV, Geometrie und Kollider bleiben unverändert. Fehlt ein Bild, bleibt die Canvas-Zeichnung.

| Schlüssel | Zelle | Größe | Prompt |
|---|---|---|---|
| `poster0` | `ATLAS.poster(0)` | 472 × 632, skaliert auf 236 × 316 | Children's room wall poster, flat retro illustration of a red toy rocket flying past a yellow moon, deep blue sky, bold simple shapes, paper texture, no text |
| `poster1` | `ATLAS.poster(1)` | wie oben | Wall poster, flat illustrated mountain panorama at sunset, layered orange and teal ridges, tiny cabin, paper texture, no text |
| `poster2` | `ATLAS.poster(2)` | wie oben | Child's crayon drawing on white paper, a house, a sun and a green dinosaur, wobbly wax crayon lines, no text |
| `fenster` | `ATLAS.fenster` | 1016 × 848, skaliert auf 508 × 424 | View out of a bedroom window in late afternoon, soft blurred garden with a tree and neighbouring roofs, warm low sun from the right, slight haze, no window frame, no text |

Nur einbauen, wenn das Poster im Spiel sichtbar besser aussieht als die Zeichnung; sonst die Bilder weglassen (Schritt B8 ist frei).

## 2. Tonsystem

Alles kommt in den Abschnitt „Ton“ ab Zeile 2548, als ein Objekt `klang`. Der Graph:

```
Quelle → [Panner] → sfxBus ──────────────┐
Schleifen (raum, hoehe, motor, wind) → loopBus → sfxBus
Sprache → sprachBus ─────────────────────┼→ masterGain (vorhanden) → destination
Musik-Kanal 1..3 → kanalGain → duckGain → musikBus ┘
```

- `masterGain` bleibt, wie er ist (Gesamtlautstärke, Stumm, `applyMaster`). `blip`, `boomSound` und der Motor-Oszillator hängen neu an `sfxBus` statt an `masterGain`.
- Reglerkurve wie heute: Gain = (Wert / 100)².

### 2.1 Laden und Rückfall
- `klang.js` setzt `window.WINZLING_KLANG` und ruft am Ende `window.__klangDa?.()`. Das Spiel prüft beim Start und in diesem Rückruf. Reihenfolge und Ladezeit sind damit egal.
- Dekodiert wird erst nach der ersten Geste (vorher gibt es keinen `AudioContext`): Base64 mit `atob` in ein `Uint8Array`, dann `decodeAudioData`, ein Klang nach dem anderen, in dieser Reihenfolge: `ui_klick`, Waffen, Schritte, Treffer, Rest. Fehler je Klang abfangen und den Schlüssel als fehlend merken.
- `sfx.x()` bleibt die einzige Schnittstelle. Neu: `const synth = { ...sfx }` sichert die heutigen Funktionen; jedes `sfx.x` wird zu `(…a) => klang.spiel('x', …a) || synth.x(…a)`. `klang.spiel` gibt `false` zurück, wenn der Puffer fehlt. So gilt der Rückfall je Klang, nicht nur für das ganze Paket.
- Aufrufe mit Ort: `sfx.hit(pos)`, `sfx.pop(pos)`, `sfx.boom(size, pos)`, `sfx.bounce(pos)`, `sfx.hookHit(pos)`, `sfx.roar(k, pos)`, `sfx.bite(pos)`. Ohne `pos` spielt der Klang ungerichtet. Die Synthesizer-Funktionen ignorieren `pos`.

### 2.2 Bänke, Stimmen, Tonhöhe
- Bank je Schlüssel: `{ puffer: [AudioBuffer…], vol, max, abstand, pitch, letzte }`. Wahl der Variante zufällig, nie zweimal dieselbe hintereinander.
- Tonhöhe: `playbackRate = 1 + (rand − 0,5) · 2 · pitch`. Standard `pitch` 0,06; Schritte 0,10; `klammer` 0,08; `goal`, `wake`, `ui_klick`, Sprache 0.
- Stimmen: je Schlüssel `max` (Standard 3; `klammer` 4; Schritte 2; `boom_*` 3; `fussel_laut` 2) und Mindestabstand `abstand` (Standard 40 ms; `klammer` 30; `hit` 50; `fussel_laut` 400). Global höchstens 24 Stimmen, auf Touch-Geräten 16. Ist die Grenze erreicht, wird die älteste Stimme desselben Schlüssels in 15 ms ausgeblendet und gestoppt, global die älteste nicht geschleifte.
- Lautheit nach Wucht: `landung` mit `clamp(−vyBefore / 2,5, 0,4, 1)`, `boom_*` mit `min(1,4, 0,6 + 0,35·size)` und `playbackRate` 1,15 − 0,1·size.
- Schritte: Wegzähler in `stepPlayer`. Am Boden und `state.moving`: `weg += |Δxz|`; ab 0,011 m (Rennen 0,014 m) ein Schritt, Zähler auf 0. Belag: `teppich`, wenn `world.rugRect` gesetzt ist, der Punkt darin liegt und `pos.y − floorY < 0,008`; sonst `holz`. `world.rugRect = { x0, x1, z0, z1 }` wird beim Bau des Teppichs (1993) nur gemerkt, nichts an der Geometrie ändert sich. Foto-Räume ohne Spielmöbel und Scans: immer `holz`.
- Schleifen (`motor`, `gleiter_wind`, `raum`, `hoehe`): je eine `AudioBufferSourceNode` mit `loop = true`, Start bei Bedarf, Stopp 0,3 s nach Gain 0. Motor: `playbackRate = 0,7 + 0,9·|speed|`, Gain wie heute aus `engineSet`. Wind: Gain `clamp(glide.v / 0,6, 0, 1)`, Rate 0,85 bis 1,2.
- Nahtlose Puffer-Schleife trotz MP3-Encoder-Pause: Das Bauskript schreibt die Datei als [letzte 0,1 s] + Schleife + [erste 0,1 s] und merkt die genaue Länge `L`. Zur Laufzeit: `loopStart = 0,1`, `loopEnd = 0,1 + L`. Weil der Inhalt an beiden Rändern zyklisch fortgesetzt ist, bleibt die Schleife nahtlos, auch wenn der Decoder bis zu 0,1 s Vorlauf stehen lässt oder abschneidet.

### 2.3 Räumlicher Klang
- `PannerNode` mit `panningModel: 'equalpower'` (HRTF ist am Handy zu teuer), `distanceModel: 'inverse'`, `refDistance` 0,15, `rolloffFactor` 1,4, `maxDistance` 4. Für Explosionen `refDistance` 0,35.
- Hörer: einmal pro Bild in `frame` (7623) aus `activeCam`: Position, Blickrichtung, Hoch. Neue AudioParam-Schnittstelle, sonst `setPosition`/`setOrientation` (ältere Safari).
- Höchstens 8 Panner gleichzeitig; darüber ungerichtet mit Entfernungs-Gain `0,15 / max(0,15, d)`. Klänge weiter als 4 m werden gar nicht gestartet.
- Explosion hinter einem Hindernis: ein Strahl `hasClear(Ohr, Ort)`; wenn verdeckt, Tiefpass 900 Hz und Gain 0,5. Nur für `boom_*`.
- `fussel_laut`: die 3 nächsten Gegner innerhalb 0,7 m, je alle 2,5 bis 5 s. `fussel_alarm`: bei der Flanke von `alert` (3744), je Gegner höchstens alle 4 s.

### 2.4 Musik
- Wahl: Musik läuft über 3 `HTMLAudioElement`-Kanäle (`new Audio()`, Quelle `URL.createObjectURL(new Blob([bytes], { type: 'audio/mpeg' }))`), jeder einmalig über `createMediaElementSource` an einen eigenen `kanalGain` gehängt.
- Begründung: 146 s Musik als dekodiertes PCM wären bei 48 kHz und 32-Bit-Float 28 MB in Mono (56 MB, falls der Browser auf Stereo dekodiert), zusätzlich zur 3D-Szene. Ein Media-Element dekodiert im Strom und braucht fast nichts, und es spielt sofort. Der Preis sind die MP3-Pausen an der Schleifenstelle und die auf iOS nicht setzbare `audio.volume`; beides löst der Aufbau unten (Überblendung statt `loop`, Lautstärke über GainNodes). Effekte, Raumklang und Sprache bleiben Puffer: zusammen etwa 60 s Mono, rund 12 MB; Sprache wird erst beim Auslösen dekodiert und danach freigegeben.
- Schleife: nie `el.loop`. Sobald `el.currentTime ≥ dauer − 1,6` ist, startet dasselbe Stück auf einem freien Kanal bei `currentTime = 0,05` und beide Kanäle blenden 1,5 s lang gleich laut über (`cos`/`sin`-Kurve mit `setValueCurveAtTime`). Die Encoder-Pausen an Anfang und Ende liegen damit unter der Blende. Geprüft wird in `frame`; zusätzlich ein `setTimeout` auf den erwarteten Zeitpunkt, falls die Bildrate einbricht.
- Zustandswechsel benutzt denselben Weg: neues Stück auf freiem Kanal einblenden, altes ausblenden und pausieren. Blendzeiten: nach `kampf` 0,6 s, zurück nach `erkunden` 2,5 s, Menü 1,2 s. Sind alle 3 Kanäle belegt, wird der leiseste sofort frei gemacht.
- Zustand: `menu`/`foto`/`calib` → `menu`. `play` → `erkunden`. `kampf`, solange `kampfT > 0`: `kampfT = 6`, wenn ein Gegner mit `alarm > 0` näher als 0,8 m ist, wenn der Spieler Schaden nimmt oder Knirsch im Zustand `boss` ist. `kampf` läuft mindestens 8 s. `paused`: laufendes Stück auf 40 %. `dead`: 50 %. `won`: `sieg` einmal, bei `ended` weiter mit `menu` auf 60 %.
- Absenken (`duckGain`, Ruhewert 1): Explosion mit `size ≥ 1`: in 30 ms auf 0,45, 0,25 s halten, in 0,9 s zurück. Kleine Explosion: auf 0,7, in 0,5 s zurück. Sprache: auf 0,45 für die Dauer der Zeile plus 0,3 s; währenddessen auch `loopBus` auf 0,6. Mehrere Auslöser: es gilt der kleinste Wert, die Rückkehr startet neu.
- Schlägt `createMediaElementSource` fehl, regelt `el.volume` die Lautstärke (ohne Absenken); geht auch das nicht, bleibt die Musik aus. Stücke stehen in `klang.js` als Base64; der Blob wird je Stück beim ersten Gebrauch gebaut.

### 2.5 Einstellungen, Pause, Tab, iOS
- `SETTINGS_DEFAULT` (2550) bekommt `music: 70, sfx: 100, voice: true`; `v` bleibt 1. `sanitizeSettings` (8024) ergänzt fehlende Felder mit diesen Werten und begrenzt auf 0 bis 100.
- Reiter „Ton“ (`#pan-set-snd`, 767): „Lautstärke“ heißt neu „Gesamtlautstärke“ (`#set-vol` bleibt), darunter „Musik“ (`#set-mus`, `#set-mus-out`), „Effekte“ (`#set-sfx`, `#set-sfx-out`), der Schalter „Erzählstimme“ (`#set-voice`) und „Stumm“. Gleiches Markup wie die vorhandenen Felder. Beim Ziehen an „Effekte“ spielt `ui_klick` höchstens alle 150 ms als Hörprobe. Musik auf 0 pausiert die Kanäle.
- Pause (`setMode`, 2751): außerhalb von `play` stoppen `motor`, `gleiter_wind`, Schritte und Gegnerlaute (`engineStop` bleibt). `raum` läuft weiter. Menüklänge funktionieren in der Pause.
- Tab-Wechsel: neuer `visibilitychange`-Lauscher. Verborgen: Musik-Kanäle pausieren, dann `actx.suspend()`. Sichtbar: `actx.resume()`, dann die Kanäle fortsetzen, die vorher liefen. Auch auf `pagehide`/`pageshow`. `applyMaster` behandelt den angehaltenen Kontext schon richtig.
- iOS-Freischaltung: ein Lauscher (einmalig, `capture`) auf `pointerdown`, `touchend` und `keydown` am `document`. Er ruft `audio()`, `actx.resume()`, spielt einen stillen Puffer von 1 Sample und ruft auf allen 3 Musik-Kanälen `play()` mit dem Menüstück; die zwei nicht gebrauchten werden sofort wieder pausiert. Danach dürfen die Elemente ohne Geste spielen. Vor der ersten Geste entsteht kein `AudioContext`. Kommt `actx.state` als `interrupted` oder `suspended` zurück (Anruf, Sperrbildschirm), versucht die nächste Geste erneut `resume()`.
- Debug: `window.__winzling.klang` mit `quelle` (`'synth'` | `'klang'`), `bereit`, `fehlend`, `stimmen()`, `zaehler` (Aufrufe je Schlüssel, getrennt nach echt und Synthesizer), `musik` (`stueck`, Kanäle mit Gain und Zeit), `duck`, `pcmBytes`, `pegel()` (RMS links/rechts über `ChannelSplitter` und zwei `AnalyserNode`, nur bei `?debug=1`).

## 3. Auslieferung

```
assets/audio/roh/        Rohdateien aus ElevenLabs (nicht im Repo, in .gitignore)
assets/audio/*.mp3       fertige Dateien: <schlüssel>.mp3 oder <schlüssel>_<n>.mp3
assets/audio/klang.json  Tabelle: Schlüssel, Art, vol, max, abstand, pitch, loop, Text
assets/bild/*.jpg        die 4 Bilder
tools/klang_bauen.py     baut assets/audio/*.mp3 und klang.js
klang.js                 im Repo, neben index.html
```

- `index.html`: `<script src="klang.js" async onerror="window.WINZLING_KLANG=null"></script>` vor der Importmap. Ein klassisches Skript lädt auch über `file://`; ein `fetch` würde dort scheitern.
- Format: `window.WINZLING_KLANG = { v: 1, sfx: { key: { d: ['<base64>', …], vol, max, abstand, pitch, loop, L } }, musik: { key: { d, dauer, vol, loop } }, sprache: { key: { d, text } }, bild: { key: '<base64>' } }; window.__klangDa && window.__klangDa();`
- `tools/klang_bauen.py` (Python 3, nur Standardbibliothek, ruft `ffmpeg`/`ffprobe` auf):
  - `--aufbereiten`: aus `roh/` schneiden (`silenceremove`, Blenden), Schleifen zyklisch verlängern (2.2), Lautheit angleichen, als MP3 schreiben.
  - ohne Schalter: `klang.json` und die MP3 lesen, Dauern mit `ffprobe` messen, `klang.js` schreiben. Schlüssel sortiert, kein Zeitstempel: zwei Läufe ergeben dieselbe Datei.
  - `--platzhalter`: erzeugt alle Dateien als kurze Sinus- und Rauschklänge mit `ffmpeg`, damit Code und Tests ohne ElevenLabs laufen.
  - `--einzeldatei`: schreibt `dist/winzling.html` mit eingebettetem `klang.js`.
  - Bricht mit Code 1 ab, wenn `klang.js` größer als 3 500 000 Byte ist, ein Schlüssel aus `klang.json` fehlt oder eine Datei länger ist als in Abschnitt 1 erlaubt (+20 %). Gibt eine Größentabelle je Art aus.
- Bitraten (MP3, konstante Bitrate):

| Art | Format | Zielpegel | Summe Dauer | Rohgröße |
|---|---|---|---|---|
| Effekte und Effekt-Schleifen | 64 kbit/s, Mono, 44,1 kHz | Spitze −1 dBFS | etwa 32 s | 0,26 MB |
| Raumklang | 64 kbit/s, Mono, 44,1 kHz | −30 LUFS | 24,4 s | 0,20 MB |
| Musik | 80 kbit/s, Mono, 44,1 kHz | −18 LUFS | 146 s | 1,46 MB |
| Sprache | 48 kbit/s, Mono, 24 kHz | −17 LUFS | etwa 22 s | 0,13 MB |
| Bilder | JPEG Q80 | | 4 Stück | 0,15 MB |

  Summe roh etwa 2,2 MB, als Base64 etwa 2,95 MB. Reserve bis 3,5 MB: 0,55 MB. Musik in Mono, weil sie am Handylautsprecher ohnehin Mono ist und Stereo bei gleicher Güte das Budget sprengt. Wird es eng, zuerst `erkunden` auf 48 s kürzen.
- Laufwege: `file://` (Doppelklick auf `index.html` neben `klang.js`), GitHub-Datei (relativer Pfad, gleiche Herkunft, keine CORS-Frage, weil nichts per `fetch` geladen wird), einzelne HTML-Datei (`index.html` allein: Synthesizer; `dist/winzling.html`: alles). README: Abschnitt „Technik“ und „Einstellungen“ anpassen.

## 4. Bauschritte (ein Entwickler, in dieser Reihenfolge)

Teil A, Assets (Hauptsitzung mit den ElevenLabs-Werkzeugen, unabhängig von Teil B): 47 Effekte, 2 Raumklänge, 4 Musikstücke, 10 Sprachzeilen, 4 Bilder erzeugen, je nach `assets/audio/roh/` und `assets/bild/` legen. Musik und Schleifen einmal anhören; ein Stück mit hörbarem Intro oder Ausklang neu bestellen.

Teil B, Code:
1. **B1 Skript und Platzhalter.** `tools/klang_bauen.py` mit allen Schaltern, `klang.json`, `.gitignore`. `--platzhalter` und Bau laufen durch. Vor Beginn: Prüfsumme des Demo-Kolliders notieren (Abnahme 14).
2. **B2 Busse und Rückfall.** `sfxBus`, `musikBus`, `sprachBus`, `loopBus`, `duckGain`; `blip`/`boomSound`/Motor umhängen; Lader, Dekodier-Schlange, `synth`-Sicherung, `klang.spiel`, Debug-Objekt.
3. **B3 Bänke.** Varianten, Tonhöhe, Stimmenbegrenzung; alle vorhandenen Aufrufstellen aus 1.1 anschließen; `boom_klein`/`boom_gross`, `gleiter_auf`, `landung`.
4. **B4 Neue Auslöser.** Schritte mit `world.rugRect`, `sprung`, `ui_klick`, `fussel_laut`, `fussel_alarm`, `boss_schritt`, Schleifen `motor`, `gleiter_wind`, `raum`, `hoehe`.
5. **B5 Raum.** Hörer, Panner, Ortsparameter an den Aufrufstellen, Verdeckung bei Explosionen.
6. **B6 Musik.** Kanäle, Überblend-Schleife, Zustandsautomat, Absenken, Sieg.
7. **B7 Einstellungen und Lebenszyklus.** Regler, Speichern, Pause, Tab-Wechsel, Freischaltung, Sprache mit Auslösern.
8. **B8 Bilder (frei).** Atlas-Zellen übermalen, Sichtprüfung per Bildschirmfoto.
9. **B9 Echte Assets und Abnahme.** `--aufbereiten`, Bau, Lautstärken aus 1.1 nach Gehör nachziehen (nur in `klang.json`), README, alle Abnahmepunkte.

## 5. Abnahme (Headless-Chromium über `window.__winzling`, Gesten über CDP `Input.dispatchMouseEvent`)

1. **Ohne `klang.js`** (Anfrage blockiert): keine Konsolenfehler; `klang.quelle === 'synth'`; nach `startDemo` und je einem Aufruf aller `sfx`-Schlüssel wirft nichts und `zaehler.synth` wächst.
2. **Mit `klang.js`:** spätestens 5 s nach der ersten Geste ist `klang.bereit` wahr und `klang.fehlend` leer; ein Aufruf jedes Schlüssels aus 1.1 erhöht `zaehler.echt`.
3. **Größe und Bau:** `klang.js` ≤ 3 500 000 Byte; zwei Läufe des Skripts liefern dieselbe SHA-256; eine künstlich zu große Datei ergibt Code 1.
4. **`file://`:** Seite über `file://` geöffnet, Punkt 2 gilt, keine Netzanfrage außer dem CDN. `dist/winzling.html` allein erfüllt Punkt 2 ebenfalls.
5. **Stimmen:** 100 Aufrufe von `sfx.klammer()` in einem Bild: höchstens 4 Stimmen dieses Schlüssels; 200 gemischte Aufrufe: `stimmen() ≤ 24`.
6. **Tonhöhe und Varianten:** 20 Aufrufe von `schritt_holz` mit je 60 ms Abstand: `playbackRate` immer in 0,90 bis 1,10, mindestens 8 verschiedene Werte, nie zweimal dieselbe Variante hintereinander.
7. **Schritte:** 2 s Laufen auf dem Teppich (`keys.add('KeyW')`, `simulate`): nur `schritt_teppich`, 5 bis 8 Stück; nach `wz.tp` auf den Holzboden nur `schritt_holz`; im Stand keine.
8. **Raum:** `sfx.boom(1.3, pos)` 0,3 m rechts der Kamera: `pegel()` rechts mindestens 3 dB über links; dieselbe Explosion in 3 m Abstand mindestens 12 dB leiser als in 0,3 m.
9. **Musik-Zustände:** Menü: `musik.stueck === 'menu'`. Nach `startDemo` binnen 2 s `'erkunden'`. `spawnEnemy` 0,3 m neben dem Spieler mit `alarm = 6`: binnen 1 s `'kampf'`, frühestens nach 8 s und spätestens 16 s nach Entfernen des Gegners wieder `'erkunden'`. `winGame`: `'sieg'`, nach `ended` `'menu'`.
10. **Schleifen:** Musik: `currentTime` auf `dauer − 2` gesetzt; binnen 1 s läuft ein zweiter Kanal mit demselben Stück, während der Blende ist die Summe der Gain-Quadrate an 5 Messpunkten in 0,85 bis 1,15, danach spielt genau ein Kanal. Puffer: `raum` in einem `OfflineAudioContext` 3 Durchläufe gerendert; im 20-ms-Fenster um jede Nahtstelle liegt der RMS bei mindestens 50 % des Mittels und kein Sprung zwischen Nachbar-Samples über 0,2.
11. **Absenken:** `sfx.boom(1.3)`: `klang.duck ≤ 0,5` nach 100 ms, `≥ 0,95` nach 1,6 s. Sprachzeile: `≤ 0,5` während der Zeile; dieselbe Zeile ein zweites Mal ausgelöst spielt nicht.
12. **Einstellungen:** `#set-mus`, `#set-sfx`, `#set-voice` vorhanden und per Tastatur bedienbar; Musik 0 setzt den Gain von `musikBus` auf 0 und pausiert die Kanäle, Effekte bleiben hörbar; Werte stehen nach dem Neuladen in `winzling.settings`; alte Einstellungen ohne die Felder ergeben 70 / 100 / an; Gesamtlautstärke 0 oder Stumm ergibt `masterGain.gain.value === 0`, auch mit laufendem Motor.
13. **Pause und Tab:** `pause()`: keine laufende Schleife außer `raum` und `hoehe`, Musik-Gain auf 40 %. `visibilitychange` mit `document.hidden === true`: `actx.state === 'suspended'`, alle Kanäle pausiert; sichtbar: `running`, das Stück läuft weiter.
14. **Freischaltung und Unverändertes:** vor der ersten Geste existiert kein `AudioContext` und die Konsole hat keine Autoplay-Warnung; danach `actx.state === 'running'`. Die Prüfsumme über alle Positionen der Kollider-Geometrie des Demo-Zimmers ist gleich der aus Commit 7b626ee; `klang.pcmBytes ≤ 16 MB` und kein Musikstück liegt als `AudioBuffer` vor. Mit Bildern: die Pixel der vier Atlas-Zellen sind geändert, alle übrigen gleich.

Von Hand am echten Gerät (nicht automatisch prüfbar): iPhone-Safari und Android-Chrome je einmal: Ton nach der ersten Berührung, Musikregler wirkt, keine Lücke in der Musikschleife, Stummschalter und Sperrbildschirm, Bildrate im Kampf wie vorher.
