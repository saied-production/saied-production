# Stil & Timings des Referenzvideos („Errate den Fußballer“, 89 s)

## Layout (1080×1920)
- Überschrift „ERRATE DEN **FUSSBALLER**“: Anton 96 px, weiß + schwarze Kontur 6, „FUSSBALLER“ #FFD400,
  Mitte y≈236, pop-in 0–0,4 s, aus bei 4,75–5,05 s (+ leiser Swoosh).
- Kategorie-Karten: 5 × 156×196 px, Abstand 14, Reihenfolge wie die Bälle von links nach rechts
  (FUSS · LIGA · VEREIN · POSITION · NATION), dunkel halbtransparent, „?“ als Platzhalter,
  Treffer = grüner Rand #22C55E + grünes Label, Inhalt mit Back-Ease-Pop + weißem Flash.
  Start y=318, nach der Überschrift y=200. Gestaffeltes Pop-in 0,55–0,95 s mit Pops.
- Ball-Labels: Montserrat 900 22 px in Pillen direkt unter den Hütchen, abwechselnd zwei Reihen
  (2. und 4. Label tiefer mit Strich), skaliert mit Zoom, ausgeblendet wenn x außerhalb 60–1020.
- „TREFFER!“: Anton 64, grün, über dem getroffenen Hütchen, 1,1 s.
- Inserts im Himmel: Oberkante TOP=190, Unterkante immer über der Kopfoberkante
  (unzoomt ≈ y 780, gezoomt ≈ y 680 – pro Video messen).
  - Nationalmannschafts-Foto: 700 px breit, Verlauf + „DEUTSCHE NATIONALMANNSCHAFT“ mit Flagge.
  - Getränke-Karten 300×380 nebeneinander (x 205/540/875), vorheriger Tipp bekommt rotes ✗.
  - Gedankenblase 560×490, Schwanz endet über dem Kopf der rechten Person (Kopf aus Track, `HEAD_R`),
    skaliert kleiner, wenn der Platz bis TOP nicht reicht; zuerst Kakao-Tasse, dann Zahnräder + „?“.
  - Spieler-Karte quer 820 px (Foto links, Name Anton 120, Badge „VfB-LEGENDE“).
  - Google-Karte 900×330 kompakt: Logo + Suchleiste in einer Zeile, Tippanimation, Ergebnis mit Foto + 3 Fakten.

## Timings (Sekunden) im Referenzvideo
- Treffer Nation 8,63 → Flagge; Treffer Verein 13,2 → VfB-Wappen; „Stürmer“ 48,22 → ST.
- „Deutscher Nationalspieler“ 35,9–39,7 → Teamfoto.
- „Wasser?“ 53,7 · „Tee?“ 54,54 · „Eistee?“ 56,0 → Getränke bis 58,4.
- „Schwarz?“ 67,5 → Among-Us-Role-Reveal (Peak auf 68,05, ungeduckt, -11 dB, Fade ab 2,6 s).
- „Kakao“ 78,74 → Gedankenblase mit Kakao; Stille 79,3–82,7 → Rattern; 84,3 → Spielerfoto;
  86,82 „googeln“ → Google-Karte bis Ende.

## SFX (AI-Producer-Bibliothek, Name → peak_ms)
whoosh_clip „Whoosh Warm Snappy Clipped“ 97 · wind „Swoosh Deep Smooth Wind“ 272 ·
swoosh_deep 167 · swoosh_warm 252 · boom_short 76 · boom_punchy 12 · chime „Bright Correct“ 36 ·
pop „Warm Soft“ 98 · question „Comical Question Mark“ 49 · vine „Vine Boom“ 17 ·
gear_soft (Aufziehen, 1,47 s) · ratchet 0,45 s · flash „Camera Flash“ 169 · typing „Digital Tap“ ·
click „Airy Soft“ 192 · xylo „Descending Cartoon“ 255 · amongus „Meme - Among Us Role Reveal“ 951.

Zuordnung: Intro swoosh_deep + boom_short; Karten-Pops; Treffer chime + wind + boom_punchy;
Reveal wind + boom; Zoom-Schnitte leiser whoosh_clip (nur wenn >0,4 s von anderen SFX);
Gag: pop + question, xylo, gear_soft/ratchet; Foto flash + vine; Google click + typing + pop.

## Mix
- Stimme: highpass 70 Hz → loudnorm I=-16 TP=-1.5 LRA=11.
- SFX: Event-Gain minus 12 dB, Summe → sidechaincompress (threshold 0.05, ratio 10, attack 15, release 350)
  mit der Stimme als Sidechain → amix mit Stimme → alimiter 0.95.
