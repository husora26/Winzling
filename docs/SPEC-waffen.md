# SPEC: Handy-Steuerung, Sprung, Waffen, Explosionen

Einheiten Meter. Bestand: Fussel 3 HP, Milbe 1, Nest 8, Knirsch 30 N3 weckt Knirsch bei `0 < hp ≤ 4`. Nadel 1 Schaden, 0,15 s, Magazin 16, Reserve 48 (max 96). Sprung 0,85 m/s = 3,7 cm. Kantengriff greift bis 30 mm über den Füßen.

## 0. Aufteilung und Schnittstelle

**Teil A:** Touch (HTML, CSS, Handler, `look`), Sprungblock in `stepPlayer`, `P`, Einstellungen, Knöpfe in `updateTools`.
**Teil B:** Waffen, Geschosse, `explode`, Fundorte, `damageNest`, `gun`, Drehzeile in `updateView`, `#hud-br`, Speichern, `keydown`, `wheel`, `sfx`.
Fremde Namen mit `typeof` absichern, damit jeder Zweig allein läuft.

| Name | von | Vertrag |
|---|---|---|
| `switchWeapon(dir)` | B | +1/−1 (nächste/vorige vorhandene), `'last'` oder ID. `true` bei Wechsel. |
| `state.weapon` | B | aktive ID, Vorgabe `'nadel'` |
| `WEAPONS[id].auto`, `.icon` | B | `auto` = Auto-Feuer und Trefferkegel erlaubt (nadel, gummi, klammer). `icon` = SVG-Pfad (viewBox 24). |
| `aimTargets()` | B | Array `{pos, r}`: Gegner, offene Nester (y + 0,0115, r 0,0138), Bosskugeln (`toySpheres`) |
| `aimAssist.cone(origin, dir)` | A | dreht `dir` aufs nächste Ziel bei Winkel ≤ 1,6° und freier Sicht. B ruft es in `tryFire` bei `isTouch && settings.aimAssist && auto`. |
| `#t-weapon` | A | A: Knopf, Handler `switchWeapon(1)`. B: Symbol und `hidden` (nur eine Waffe) in `updateHud`. |
| `state.jumpCut` | A | Raketensprung (B) setzt nur `state.vel` und `onGround = false`. |

## 1. Teil A: Handy-Steuerung

- **Umsehen beim Feuern/Springen:** `lookBtn(id, on, off)` für `#t-fire`, `#t-jump`. Finger in `touchState.btnLook` (Map nach ID) merken, `touchmove` ruft `touchLook(dx, dy, dtMs)`. Rutscht der Finger vom Knopf, dreht und feuert er weiter bis `touchend`/`touchcancel`.
- **Blick:** Faktor 1,6 mal `1 + 0,9 · clamp((v − 0,4) / 1,6, 0, 1)` (v in px/ms).
- **Stick:** Radius R 52 px (Tablet 60), Totzone 0,12, Kurve `((l − 0,12) / 0,88)^1,4`, Ursprung folgt ab 1,25 R. Rennen: Auslenkung ≥ 0,92 über 0,15 s setzt `touchState.run`, Ring bekommt `.run` (Rand 3 px `var(--pencil)`). Zone x < 45 %, y > 30 %.
- **Zielhilfe** (`settings.aimAssist`, an, nur Touch, nicht beim Reiten): Ziel mit kleinstem Winkel (≤ 0,6 m), Sichtprüfung nur dafür alle 0,1 s. Winkel < 2,5 × Zielwinkelradius: Blickfaktor × 0,55. Sog nur bei aktivem Stick oder Blickfinger und Winkel < 6°: höchstens 0,35 rad/s · (1 − Winkel/6°). Trefferkegel 1,6°.
- **Auto-Feuer** (`settings.autoFire`, Vorgabe **an** auf Touch; Zielen und Abdrücken mit einem Daumen ist die größte Hürde): nur `auto`-Waffen, Ziel 0,15 s im Kegel, in Reichweite, Sicht frei. Sprengwaffen nie.
- **Knöpfe:** Inline-SVG (viewBox 24, Strich 2, `currentColor`), Text als `aria-label`. `#t-glide` entfällt: `#t-jump` zeigt in der Luft das Schirm- oder Gleitersymbol. `#t-hook` nur bei `state.tools.hook`, `#t-reload` nur bei `ammo < mag`, `#t-toy` wie bisher. Sichtbar 3 bis 6 statt 8.

`right / bottom / Durchmesser` in px plus Safe-Area, mal `--tb` (`settings.btnScale`):

| Knopf | 390×844 | 320×568 | 844×390 (`max-height: 500px`) | Tablet (≥ 768 × 600) |
|---|---|---|---|---|
| Feuer | 20 / 150 / 92 | 12 / 140 / 78 | 28 / 64 / 84 | 40 / 180 / 104 |
| Sprung | 122 / 96 / 76 | 98 / 92 / 64 | 124 / 20 / 72 | 156 / 120 / 88 |
| Laden | 124 / 184 / 52 | 100 / 164 / 46 | 126 / 104 / 48 | 160 / 222 / 60 |
| Waffe | 28 / 252 / 60 | 16 / 228 / 52 | 36 / 160 / 56 | 52 / 298 / 68 |
| Haken | 190 / 184 / 64 | 152 / 168 / 54 | 208 / 40 / 60 | 232 / 222 / 72 |
| Wecken | 204 / 104 / 64 | 170 / 96 / 54 | 208 / 112 / 60 | 256 / 128 / 72 |

Pause und Sicht oben Mitte, 44 px. `#hud-br` im Querformat `right: 290px; bottom: 8px`.

- **Einstellungen** (`v` bleibt 1, `sanitizeSettings` ergänzt): `aimAssist: true`, `autoFire: true`, `btnScale: 1` (0,85 bis 1,3), `lefty: false` (`#touch.lefty { transform: scaleX(-1) }`, SVGs zurückspiegeln, Stickzone x > 55 %). Nur bei `pointer: coarse` zeigen.
- **Fehlerfälle:** `touchcancel` = `touchend`, auch für `btnLook`. `resetTouchInput()` auch bei `pause()`, `visibilitychange`, `orientationchange`/`resize`, Tod: löscht `firing`, `run`, `btnLook`, Stick, `Space`. IDs, die in `e.touches` fehlen, aufräumen.

## 2. Teil A: Sprung

**Variable Höhe, kein Doppelsprung.** Der Schuhkarton (0,12 m) ist der niedrigste Ort, der den Haken braucht. Erreichbar ist Sprunghöhe + 3 cm Kantengriff, ein Doppelsprung käme über 13 cm.

> **Stand 31.12.2026, ersetzt die Zahlen unten:** Der Winzling hat eine eigene Schwerkraft (`P.rise` 6,0 beim Steigen, `P.fall` 3,2 beim Fallen, höchstens `P.fallTerminal` 0,45 m/s). Gehaltener Sprung rund 10 cm, Doppelsprung (`P.jump2`, einmal je Flug, `state.air2`) zusammen rund 17 cm. Reihenfolge in der Luft: Doppelsprung, dann Gleiter oder Schirm; im Aufwind öffnet der Gleiter sofort. Raketensprung höchstens 14 cm. Gegner, Spielsachen und Seil behalten `P.gravity`.

`P.jump` 0,85 → **1,13 m/s**. Höhe v²/2g (Steigen ohne Luftwiderstand): gehalten **6,5 cm** statt 3,7 cm (Steigzeit 0,115 s), getippt etwa 2 cm, mit Kantengriff 9,5 cm (< 12 cm).

- **Variabel:** Absprung setzt `state.jumpCut = true`. `Space` los und `vel.y > 0.45`: `vel.y = 0.45`, `jumpCut = false`. Auch `false` bei `vel.y ≤ 0`.
- **Coyote 0,07 s:** Absprung auch bei `airT < 0.07`, wenn der Boden ohne Sprung verlassen wurde. Prüfung **vor** dem Gleiterblock (greift ab 0,06 s).
- **Puffer:** `jumpBuf` bleibt 0,12 s (Fallzeit aus 6,5 cm: 0,115 s).
- **Schirm:** Gehaltene Leertaste öffnet ihn erst unter der Absprunghöhe (`state.jumpY`) oder nach neuem Druck in der Luft. Gleiter und `tryMantle` (steht vor dem Sprung) unverändert.
- **Luft:** `airControl` 0,75 → 0,9.
- **Landung** bei `vyBefore < -0.6`: `addPuff(state.pos, 0xd8cfba, 8, 0.0008, 0.03)`, Kamera sackt 1,2 mm ein und federt in 0,15 s zurück.
- **Tunneln:** 4,7 mm je 240-Hz-Schritt, `moveBody` teilt in 1,75 mm, sicher bis 10 m/s.
- **Scan:** `generateScanObjectives` nutzt `P.jump` nicht.

## 3. Teil B: Waffen

```js
const WEAPONS = { nadel: { name, slot, kind: 'hit'|'proj', dmg, cd, mag, res, max, reload, spread, kick, auto, icon, … }, … };
state.weapon = 'nadel'; state.lastWeapon = null; state.wp = { nadel: { have: true, ammo: 16, res: 48 }, … };
```
`state.ammo`, `state.mag`, `state.ammoRes` werden per `Object.defineProperty` Zugriffe auf die aktive Waffe.

| Nr. ID Name | Verhalten | Schaden | Takt s | Mag. | Res./max | Laden s | Streuung rad | Rückstoß rad |
|---|---|---|---|---|---|---|---|---|
| 1 `nadel` Nadelschleuder | Sofort-Treffer | 1 | 0,14 | 16 | 48/96 | 1,0 | 0,002, +0,0015 je Schuss bis 0,008 | 0,006 |
| 2 `gummi` Gummiband-Schrot | 6 Kugeln, 0,5 m weit, Stoß 0,5 | 6 × 0,5 | 0,7 | 4 | 16/32 | 0,45 je Stück | 0,06 | 0,03 |
| 3 `klammer` Büroklammer-Feuer | Dauerfeuer | 0,5 | 0,06 | 40 | 120/200 | 1,6 | 0,012, +0,002 bis 0,03 | 0,003, bis 0,03 |
| 4 `murmel` Murmelwerfer | 1,2 m/s, Schwerkraft 3,4, 3 Abpraller (× 0,7), 2,5 s, r 3 mm | 3 je Treffer | 0,5 | 6 | 18/36 | 1,4 | 0,004 | 0,02 |
| 5 `knall` Knallerbsen | Wurfbogen 0,9 m/s, platzt beim Aufprall | 4, r 0,07 | 0,8 | 3 | 6/12 | 1,5 | 0,01 | 0,015 |
| 6 `brause` Brause-Rakete | gerade, 0,6 → 2,0 m/s in 0,4 s, Funkenschweif | 8, r 0,14 | 1,2 | 1 | 4/8 | 1,8 | 0 | 0,05 |

**Balance:** Nadel 7,1 Schaden/s (bisher 6,7), Klammer 8,3/s. Explosionen: Nest × 0,6, Boss × 0,5. **N3-Schutz** in `damageNest`: bei `N3`, Knirsch ungezähmt und `hp > 4` gilt `dmg = Math.min(dmg, nest.hp - 4)`.

**Modelle** (≤ 2 Meshes aus `roundBox`, `tint`, `MATK`, einmal in `gun` gebaut, nur `visible` schalten): Schleuder, Wäscheklammer mit Gummiring, Büroklammer auf Radiergummi, Strohhalm mit Murmel, Streichholzschachtel, Röhrchen mit Papierflossen.

**Gefühl:**
- `camKick = {p, y}`: Schuss addiert `kick` (Gier ± 30 %), Rückkehr `exp(-12 · dt)`, nur in `updateView` addiert, nie zu `state.pitch`.
- Streuung fällt mit 0,03 rad/s, Fadenkreuz weitet sich (`--spread`). Waffe wippt ± 0,3 mm.
- Treffer: vorhandene Klasse `.hit`. Tötung: `.kill` (rotes Kreuz, 150 ms), `sfx.kill`.
- Nachladen von selbst 0,25 s nach leerem Magazin. Wechsel 0,25 s (Waffe taucht 6 mm ab), bricht Nachladen ab.
- Töne je Waffe als `blip`-Folgen, `sfx.boom(size)` = Rauschen 0,3 s plus Sinus 90 → 40 Hz.

**Geschosse:** Pool `shots`, 24 Einträge `{on, kind, mesh, pos, vel, life, bounces}`, mit 240 Hz: Strahl alt → neu gegen die Welt (`raycastFirst`) und Kugeltest gegen `aimTargets()`, also kein Tunneln. Murmel trifft denselben Gegner höchstens alle 0,2 s. Start `muzzleWorld()`.

## 4. Teil B: Explosionen

```js
explode(at, { radius, dmg, kb = 0.6, self = 0.25, by = 'spieler', size = 1, confetti = false, normal })
```
1. Schaden `dmg · f`, `f = 1 − 0,75 · (d/radius)²`. Kein Schaden, wenn der Strahl von `at + normal · 0,002` zur Zielmitte die Welt trifft. Gegner `hurtEnemy(…, kb · f)` (Stoß höchstens 1,5 m/s), Nest `damageNest(o, dmg · f · 0.6)`, Boss `damageBoss(t, dmg · f · 0.5)` einmal je Explosion.
2. Spieler: Schaden `dmg · f · self · 3` (höchstens 6 von 100 HP). Stoß waagrecht bis 0,8 m/s, hoch `vel.y = Math.max(vel.y, 1.2 · f)`: Raketensprung höchstens 7,3 cm (mit Kantengriff 10,3 cm < 12 cm), stapelt nicht.
3. Kette: Sprengkörper im Radius zünden über `boomQueue` nach 0,08 bis 0,15 s, nie rekursiv.
4. Bild: Blitz (0,06 s), Feuerball aus 4 bis 6 `softDot`-Sprites (0,35 s), Rauch (0,8 s), Funken und Konfetti als Punkte, Druckwelle (`impactGeo`, 0,2 s), Rußfleck (20 s), Licht, Wackeln, Ton.

Pools, bei Spielstart angelegt, im Spiel wird nichts erzeugt:

| | schnell | schoen | kino |
|---|---|---|---|
| Punkte (eine Wolke, `drawRange`) | 500 | 1200 | 2000 |
| Sprites | 16 | 32 | 48 |
| Ringe / Rußflecke | 3 / 6 | 5 / 12 | 6 / 16 |
| volle Explosionen zugleich | 2 | 4 | 6 |

Darüber nur Blitz, Ton, Schaden.
**Licht:** ein `boomLight = new THREE.PointLight(0xffc070, 0, 0.6, 2)` dauerhaft in `scene`, vor dem ersten Rendern, ohne Schatten, nie entfernen. Explosion setzt Ort und Stärke `0.012 · size`, in 0,15 s auf 0.
**Wackeln:** `min(0.03, 0.02 · size · f)` rad, `exp(-9 · dt)`, bei `reducedMotion()` 0.

Sprengkörper `w.booms = [{kind, pos, hp, mesh, t}]`, treffbar per `hitscan` (r 0,012) und Geschoss, nach 45 s wieder da:

- `bonbon` (Papierrolle 30 × 9 mm): HP 1, radius 0,10, dmg 4, Konfetti.
- `roehrchen` (Zylinder 40 × 14 mm): HP 2, radius 0,14, dmg 6, size 1,5.
- `ballon` (Kugel r 0,03 am Faden, 7 cm hoch): HP 0,5, radius 0,12, dmg 0,5, `kb` 1,2, size 0,6.

## 5. Teil B: Fundorte

Start (0,10 / 0,003 / 0,60), Blick +z. y = Oberkante. Beim Anlegen `findWalkable(pos, 0, 0.06, [-0.01, 0.01])`, im Demo-Zimmer über 1 cm Versatz `console.warn`.

| Was | Anker | x / y / z |
|---|---|---|
| Gummiband-Schrot (Teppich, 0,25 m vor dem Start) | mitte | −0,02 / 0,003 / 0,82 |
| Büroklammer-Feuer (unterm Bett) | bett | −1,15 / 0 / −0,45 |
| Murmelwerfer (Bücherstapel) | tisch | 1,56 / 0,105 / −0,80 |
| Knallerbsen (Stuhlsitz) | tisch | 0,95 / 0,47 / −1,00 |
| Brause-Rakete (Tisch) | tisch | 0,93 / 0,75 / −1,60 |
| Vorratsdosen | mitte | 0,45 / 0,003 / 0,55 und −0,55 / 0 / −0,25 |
| | bett | −1,25 / 0,59 / −0,30 |
| | tisch | 0,98 / 0,75 / −1,10 und 1,40 / 0 / 0,35 |
| Bonbon | mitte | −0,25 / 0 / −0,47 |
| Röhrchen + Bonbon | mitte | 1,25 / 0 / 0,75 und 1,33 / 0 / 0,80 |
| 2 Ballons | mitte | −0,85 / 0 / 1,25 und −0,78 / 0 / 1,30 |
| Bonbon | bett | −1,45 / 0,59 / −0,83 |
| Röhrchen | tisch | 1,25 / 0,75 / −1,12 |

Bonbons 6 cm neben N1 und N2, Tisch-Röhrchen 13 cm vor N3.

- **Vorratsdose** (`roundBox` 14 × 6 × 10 mm): je vorhandener Waffe Nadel +16, Gummi +4, Klammer +40, Murmel +6, Knall +2, Brause +1 bis zum Höchstwert. Nach 40 s wieder da. Nadelkissen bleiben.
- **Waffenfund:** dreht sich 5 mm über dem Boden, darunter `glowSprite` in Waffenfarbe. Abstand < 0,014: `toast(name, 'Taste N · Kurztext', 3)`, Magazin voll plus Startreserve, Wechsel, `sfx.pick`, `saveProgress()`.
- **Foto-Zimmer** mit Möbeln: dieselben Punkte über `furniturePoint(anchor, p, W, D, s)`. **Scan:** wie `scatterPickups` mit `findWalkable` und Raum-`rng`: Gummi 0,15 bis 0,4 m um `w.spawn`, Klammer am ersten Splitter Kapitel 1, Murmel am Nest Kapitel 1, Knall am ersten Ziel Kapitel 2, Brause am Nest Kapitel 3, je Kapitel 2 Dosen und 2 Sprengkörper.
- **Speichern** in `v: 1`, neues Feld `weapons: { cur, have: [ids], res: { id: n } }`. `ammoReserve` bleibt die Nadelreserve. Fehlt `weapons`, gilt nur die Nadel.

## 6. Teil B: Rechner und HUD

- `Digit1` bis `Digit6` direkt, `KeyQ` letzte Waffe (bisher frei).
- **Mausrad:** Ich-Sicht = Waffe weiter/zurück (höchstens alle 120 ms). Außenansicht = Zoom wie bisher, Wechsel dort per Ziffern und Q.
- **Etikett** in `#hud-br`: Papierzettel (`var(--r-paper)`, 1° gedreht) mit Symbol 20 px, Name, `Magazin / Reserve`, darunter 6 Punkte (vorhanden hell, aktiv umrandet). Höchstens 150 × 54 px, schmal ohne Namen (110 × 44).

## 7. Rangfolge

**Muss:** alles außer dem Folgenden. **Kann:** Auto-Feuer, Linkshänder, Knopfgröße, Blickbeschleunigung, Rußflecke, Ballon, Platzierung im Scan (sonst alles am Startpunkt).

## 8. Abnahme

1. Feuerknopf halten und ziehen dreht die Sicht, es feuert weiter, auch 100 px neben dem Knopf.
2. `touchcancel`, Pause, Drehen, Tab-Wechsel: kein Dauerfeuer, kein hängender Stick.
3. In allen vier Größen überdeckt kein Knopf einen anderen oder ein HUD-Feld, jeder ≥ 44 px. Ohne Haken kein `#t-hook`.
4. Stick: unter 12 % keine Bewegung, am Rand nach 0,15 s Rennen mit Ring.
5. Zielhilfe aus: wie mit der Maus. An: Fadenkreuz bremst auf einem Fussel in 0,3 m.
6. Sprung gehalten 6,5 cm ± 0,3 (`state.pos.y`), getippt ≤ 2,5 cm. 0,05 s nach einer Kante: Sprung. Tippen in der Luft öffnet den Gleiter.
7. Schuhkarton (S4) ohne Haken unerreichbar, auch mit Raketensprung.
8. Aufheben zeigt den Namen und wechselt. 1 bis 6, Q, Rad (Ich-Sicht) wechseln, Rad in der Außenansicht zoomt.
9. Jede Waffe folgt der Tabelle. Explosionen treffen mehrere Gegner, hinter einer Wand keinen.
10. Eine Rakete auf N3 mit 8 HP: Nest > 0 HP, Knirsch erwacht.
11. Schuss aufs Boden-Röhrchen zündet das Bonbon daneben verzögert.
12. `renderer.info.programs.length` und `.memory.geometries` vor und nach 20 Explosionen gleich. Bei `prefers-reduced-motion` kein Wackeln, kein Einsacken.
13. Alter Speicherstand lädt mit Nadel und alter Reserve, neuer behält die Waffen.
14. 10 Explosionen in 2 s auf „schnell“: kein Bild über 50 ms.
