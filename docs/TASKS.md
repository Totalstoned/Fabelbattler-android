# TASKS – Mechanik-Pivot (ab 2026-11-26)

Frühere Grafik-Ziele sind zurückgestellt. Neue Reihenfolge: Fähigkeiten, dann UI-Rückmeldung, dann optional Grafik.

## Erledigt in 1.22.9 / 1.23.0 / 1.23.1 / 1.23.2 / 1.23.3 / 1.23.4 / 1.23.5 / 1.23.6 / 1.23.7 / 1.23.8 / 1.23.9 / 1.24.0
- [x] **82. Orientierung neu schreiben**: `/root/projects/FABELBATTLER/AGENTS.md`, `FRAGEN.md` und diese `TASKS.md` auf Mechanik zuerst umgestellt; Fragekatalog für 10-Minuten-Intervalle.
- [x] **83. Godzilla-Atomstrahl**: `SPELLS.atomstrahl/multi_atom/schmelzstrahl` sind `charge=true`; `tickMechanics()` lädt, `castMechanic()` nutzt `sp.range + 2*charge` und `dmg*(1+0.6*charge)` plus Burn/Splash. Ladegrenze steigt mit Level/Boss/Elite (1–3 s). Check-Token `atomladung`.
- [x] **84. King-Kong-Sturm**: `+50 %` Tempo für 4 s (`speedSurge`), Sturm auf das Ziel mit höchstem ATK, Spott 3 s und Kurz-Betäubung. Check-Token `koenig-kong-sturm`.
- [x] **85. Feen/Wald**: im 4-Schritt-Zyklus `Ruf der Natur` (6 s HoT, 50 % ATK), `Feenkraft` (+10 % Max-HP solange beide leben, `breakBond()` bei Tod), `Feenstaub` (Betörung aller Gegner), `Waldgeflüster` (Teamheilung nur wenn alle verletzt). Check-Token `feen-wald`.
- [x] **86. Rumpelstilzchen**: 3-Schritt-Zyklus `Kessel-Sprung` (Aufladung + Splash), `Lied` (Betörung), `Kindraub` (Dauer-Spott + Ziel wird in die Ecke gelockt). Check-Token `rumpel-zauber`.
- [x] **88. CC0-Universal-Animation integriert**: `models/universal_animation.glb` (7,6 MB, Quaternius CC0, 43 Clips) wird über lokal gepatchte `vendor/GLTFLoader.js` + `vendor/SkeletonUtils.js` geladen. Menschliche Einheiten nutzen das skelettbasierte Modell statt der prozeduralen Puppe; Clips folgen Idle/Walk/Sprint/Punch/Hit/Dance/Death. Pause friert den Mixer (`dt=0`). Check-Token `universal-animation`.
- [x] **89. Sechs menschliche CC0-Atlanten**: `missionar`, `sanitaeter`, `rebelle`, `armee`, `bundeswehr`, `soeldner` sind jetzt registriert (82/123), mit `CC0_SOURCE.md`; Token `24-neue-atlanten`.

## Aktiv / nächster Block
- [x] **87. Fragen und UI (Feedback 1)**: User-Antworten: Atomladung sofort **1/2/3 s** (nicht levelabhängig), HUD/Pause/Startbild **unverändert**, als Design-Alternative **Ladeleiste** gewählt.
- [x] **90. Ladeleiste**: `makeChargeBar()` über dem Wesen; zeigt Atomladung (0–3 s) und Rumpels Kessel (0–2 s), voll = gelb. Evolutionsstufe wirkt jetzt über `mechanicEvolution()` auf den Schaden statt auf die Ladedauer. Token `ladeleiste-3s`.
- [x] **91. Feedback-Block 2**: Fähigkeiten bleiben; Ladeleiste nun violett→pink; Status-Icons im Feld umgesetzt (gecachte Emoji-Texturen, gültig auch für `regrow`/`taunt`). Token `status-icons`.
- [x] **92. Feedback-Block 3 / Fähigkeits-Log**: Antwort „5“ aus `FRAGEN.md` = Fähigkeits-Log. `logAbility()` schreibt maximal drei Zeilen (je 3 s) über die Kampfleiste, nur für Heldenzauber; Token `faehigkeits-log`. Mechanik und Icons bleiben unverändert.
- [x] **93. Feedback-Block 4 / Fokus-Pfeil**: Mechanik und Log bleiben; Design-Option 1 umgesetzt. `makeFocusArrow()` markiert verspottete Gegner gelb und kindgeraubte/eckgelockte Gegner pink. Token `fokus-pfeil`.
- [x] **94. Feedback-Block 5 / CC0-Modelle**: Mechanik und UI bleiben; Design-Option 4 umgesetzt. `adventurer.glb` und elf GLBs aus `Ultimate Modular Men Pack` liegen unter `models/` bzw. `models/modular/`; `loadCc0ModelLibrary()` laedt sie lokal, `cc0ClipMap()` bildet ihre 24 Clips auf die generischen Kampf-Clips ab. Token `cc0-modelle`.
- [x] **95. Direktanweisung: Startbild entfernt**: User-Wunsch „entferne das startbild“ umgesetzt. Overlay, CSS, 5-s-Timer und `splash/start.png` sind raus; Checks pruefen jetzt aktiv, dass keine Reste existieren. Token `startbild-entfernt`. Die aus Block 6 gewaehlte „Neue Mechanik-Idee“ ist damit zurueckgestellt.
- [x] **96. Feedback-Block 7**: Boss-Brecher (aufgeladener Atomstrahl schwaecht Boss/Elite 4 s um 25 %; `weaken` wirkt jetzt auch auf Mob-Angriffe), Menue vereinfacht (Start + zwei Icon-Buttons, kein Beschreibungstext) und Laternen-Lichtkegel als Stadtkulisse. Tokens `boss-brecher+menue-einfacher+lampenlicht`.
- [x] **97. Feedback-Block 8**: Boss-Brecher unveraendert. Teamgroesse direkt im Menue (`menuTeamSize`, `setMenuTeamSize()`), Auswahl gilt auch nach `beginRun()`; der Info-Dialog hat kein Select mehr. Grafik: nasse Strassen mit Laternen-Spiegelung (`puddleGlowMat`, `userData.puddle`). Tokens `teamgroesse-direkt+pfuetzen`.
- [x] **98. Direktentscheidung: CC0-Assets entfernt**: User-Wunsch „APK verkleinern“ nach dem Logo-Nachfragen. `universal_animation.glb`, `adventurer.glb`, 12 Modular-GLBs (~26 MB) und alle CC0-PNGs (~5,5 MB) sowie `GLTFLoader.js`/`SkeletonUtils.js` sind aus der APK raus. `makeUniversalRig()`/`setUniversalClip()` sind no-op-Stubs, `cc0Texture()` liefert nur noch prozedurale Fallbacks. Checks prüfen aktiv die Abwesenheit. Token `cc0-entfernt+prozedurale-texturen`. Die Block-9-Wahlen (Kong-Kette, Teamgröße im HUD, Evolutionsstufen sichtbar) sind dadurch zurückgestellt und offen.
- [x] **99. Block 9 nachgeholt**: Kong-Kette umgesetzt (`stormTrail()` in `moveUnit()`, 22 % ATK × Evolutionsfaktor, `slow` 1,2 s / 20 %, ein Treffer pro Wesen pro Sturm; direkter Sturmgegner ist ausgenommen). Menü-Icons haben jetzt kleine Labels (`icon-item`). Grafik: fünf prozedurale Straßenbäume je Stadt (`cityTree`), keine Datei, keine Deckung/Reichweite. Tokens `kong-kette+icon-labels+stadtbaeume`. Sichtbare Evolutionsstufen bleiben offen.
- [x] **100. Feedback-Block 10**: Mechanik bleibt unverändert. Kong-Kette bekommt ein eigenes F/X (`⚡ Kong-Kette`, gelber Bodenring, Log-Eintrag), weil normale Menschen-Mobs sonst keine Schadenszahlen zeigen. Evolutionsstufen sichtbar: `evolutionStage()`/`evolutionColor()`, 1–3 Bodenringe und Punkte über dem Namensschild, Elite pink, Boss gold; `updateEvolutionVisual()` folgt Level/Tod. Tokens `kong-kette-fx+evolutionsstufen`.
- [x] **101. Direktanweisung: APKs nur auf GitHub**: User-Wunsch, nicht mehr jede Version im Fabelbattler-Ordner zu speichern und nicht mehr gleich jede APK zum Testen zu laden; GitHub genuegt. `scripts/download-apk.sh` gibt jetzt nur Lauf-URL und Artifact-Namen aus; ein Download passiert nur mit `--download`/`DOWNLOAD_APK=1`. `auto-integrate.sh` loggt nur noch die GitHub-Pruefung. Alle 44 lokalen Fabelbattler-APKs sind entfernt; die Referenz-APK bleibt. Keine Versionserhoehung noetig.
- [ ] **102. Nächster Frageblock**: echter Screenshot, weitere Grafik, UI-Detail oder Pause? erneut abfragen.

## Zurückgestellt (nicht verworfen)
- Übrige 41 Wesen-Atlanten, weitere Stadt-Dekoration, echtes Sprite-/Engine-Upgrade.
- Visuelle Bestätigung auf dem Gerät: frischer Screenshot direkt aus `de.fabelbattler.app` fehlt weiterhin (Startbild gibt es jetzt nicht mehr).

## Erledigt (historisch, kurz)
- 1.22.7: 5-s-Startbild, hellere Stadt, gestaffelte Labels.
- 1.22.8: Torii, Pagoden, Neon, Taxis als Kulisse.
- Pause, Menschenquote 938:62, Garnison/Höhenreichweite, Panzer und Shin-Godzilla sind grün.
