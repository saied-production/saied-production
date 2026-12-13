---
name: tiktok-challenge-edit
description: Fertig geschnittene TikTok-Fußball-Challenge-Videos (z. B. „Fußballer erraten“ mit Bällen/Hütchen als Kategorien) mit Überschrift, Kategorie-Leiste, Ball-Beschriftungen, Bild-Einblendungen (Flagge, Wappen, Spielerfoto, Google-Karte, Meme-Gags) und Soundeffekten veredeln. Verwenden, wenn ein vertikales Video für TikTok/Reels/Shorts Overlays und SFX bekommen soll, besonders Challenge-, Quiz- oder Rate-Formate.
---

# TikTok-Challenge-Edit (Overlays + Soundeffekte)

Bewährter Ablauf aus dem Video „Errate den Fußballer“ (Cacau/VfB). Antworte dem Nutzer auf Deutsch.
Die Skripte in `scripts/` sind die **Referenz-Implementierung** dieses Videos: Für ein neues Video
werden Zeiten, Kategorien, Hütchen-Layout und Bilder angepasst, die Technik bleibt gleich.

## Grundregeln (vom Nutzer festgelegt)

1. **Nichts darf Personen verdecken.** Einblendungen kommen in den Himmel/freien Bereich über den
   Köpfen (Kopfoberkante pro Zeitpunkt aus Frames messen, auch in Zoom-Phasen) oder auf freie Flächen.
   Vor dem Rendern Raster-Frames (`drawgrid`) an jeder Einblendung prüfen.
2. **TikTok-Safe-Zones (1080×1920):** oben bis y≈180 (Für dich/Folge ich), rechts x>≈950 ab y≈700
   (Icons), unten ab y≈1550 (Caption/Kommentare). Kein Text dort.
3. **Überschrift nur am Anfang:** pop-in, nach **5 s** ausblenden; die Kategorie-Leiste rutscht dann nach oben.
4. **Obere Kategorie-Leiste ausblenden, solange etwas anderes eingeblendet ist** (Bilder, Gedankenblase,
   Fotos, Google-Karte) – danach wieder einblenden (`HIDE`-Fenster in render.py).
5. **Treffer sofort zeigen:** Wird ein Ball getroffen, erscheint der Inhalt (Flagge, Wappen …) direkt
   beim Treffer, nicht erst wenn die Antwort gesagt wird. Inhalte, die nur gesagt werden (z. B. „ST“
   für Stürmer), erscheinen beim Wort.
6. **Sound leise unter der Stimme:** Stimme wird mit `loudnorm` (I=-16) auf TikTok-Lautstärke gebracht,
   alle SFX laufen 12 dB unter Grundpegel über einen Sidechain-Kompressor (Stimme duckt SFX).
   Die Stimme muss immer komplett verständlich sein. Ausnahme: gewünschte Meme-Sounds (z. B. Among Us)
   laufen ungeduckt, aber leiser als die Stimme (~-11 dB).
7. Jedes Insert bekommt einen passenden Sound (Swoosh/Wind beim Erscheinen, Pop, Chime bei Treffer,
   Boom bei Reveal, Klick/Tippen bei Google, Kamerablitz bei Foto).

## Ablauf

1. **Vorbereiten** (Arbeitsordner = Scratchpad, `WORK=<ordner>` für die Skripte):
   - `ffmpeg -i in.mp4 -vf "fps=30,scale=1080:1920:flags=lanczos" -an -c:v libx264 -crf 14 cfr.mp4`
     (Quelle ist oft VFR → immer auf 30 fps CFR bringen).
   - Fonts laden (`references/font-urls.txt` → `fonts/f1..f6.ttf`: Anton, Montserrat 800/900,
     Roboto 400/500, Arimo).
   - Python: numpy, pillow, opencv-python-headless, scipy.
2. **Transkript mit Wort-Zeitstempeln:** AI Producer (OpusClip) – `sign_upload` + PUT,
   `start_transcribe_project`, `wait_task`, `get_transcript detail=words`. Alle Schlüsselwörter
   (Kategorien, Antworten, Gags) mit Sekunden notieren. Sprecher zuordnen (links/rechts).
3. **Hütchen/Bälle tracken** (Zooms sind harte Schnitte, Labels sollen mitwandern):
   - `scripts/detect.py cfr.mp4 blobs.json` findet orange/blaue Hütchen (HSV) pro Frame (360×640).
   - `scripts/fit.py` fittet das Basis-Layout `B` (Positionen links→rechts in 360×640, Farben `C`)
     per Ähnlichkeitstransformation (s, tx, ty) → `track.json`. **B und C pro Video aus einem
     unzoomten Frame neu messen.** Gibt auch die Zoom-Schnittzeiten aus.
   - Treffer-Zeitpunkte: Anteil weißer Pixel über dem jeweiligen Hütchen fällt weg → Ball weg.
4. **Assets besorgen:**
   - Wappen: `raw.githubusercontent.com/luukhopman/football-logos` (PNG).
   - Fotos (Spieler, Nationalmannschaft): Wikimedia Commons API (`list=search&srnamespace=6`,
     dann `prop=imageinfo&iiurlwidth=960&iiprop=url|extmetadata` für Lizenz/Autor).
     Hosts `commons.wikimedia.org`/`upload.wikimedia.org` müssen in der Umgebung erlaubt sein.
     Bei HTTP 429 mit Pausen (15–20 s) erneut versuchen, nur Standard-Thumb-Breiten (z. B. 960px).
     **Lizenz + Autor notieren** und dem Nutzer die Namensnennung für die Beschreibung nennen.
   - Getränke/Gegenstände ohne passendes freies Foto: selbst als Illustration zeichnen
     (PIL, 4× Supersampling) – siehe `drink()`/`cocoa_img()` in render.py.
5. **SFX aus der AI-Producer-Bibliothek:** `list_sound_effects` (query z. B. „whoosh“, „sus“),
   dann `place_sound_effects` auf dem Projekt, `get_workspace_file render-engine/compositions/editing-script.json`
   bzw. direkt die neue Datei aus `changed_files` (`render-engine/public/audio/sfx/<hash>.m4a`) →
   `download_url` per curl in `sfx/<name>.m4a`. `peak_ms` jedes Sounds im `peak`-Dict von mix.py
   eintragen (Sounds werden auf ihren Peak ausgerichtet). Bewährte Auswahl: siehe `references/style.md`.
6. **Overlays rendern:** `render.py` anpassen (Zeiten oben, Kategorien `CATS`, Inhalte, Inserts in
   `draw()`), Vorschau: `python3 render.py 1.0,9.0,36.3,80.0` → `frames/prev_*.png` prüfen.
   Dann `python3 render.py` → `overlay.mov` (qtrle, RGBA).
7. **Ton mischen:** Event-Liste in `mix.py` anpassen → `mix.wav`.
8. **Zusammensetzen:**
   `ffmpeg -i cfr.mp4 -i overlay.mov -i mix.wav -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 17 -profile:v high -r 30 -c:a aac -b:a 192k -movflags +faststart -shortest final.mp4`
9. **Prüfen:** Frames an jedem Insert (Personen frei? Safe-Zones?), `volumedetect` in Sprech- und
   Effektfenstern (Stimme ≈ -1…-3 dB max, SFX in Pausen ≈ -12…-16 dB). Dann per SendUserFile liefern,
   Zusammenfassung auf Deutsch inkl. Bildnachweisen.

## Dateien

- `scripts/detect.py` – Hütchen-Erkennung pro Frame.
- `scripts/fit.py` – Layout-Fit/Tracking → `track.json` + Zoom-Schnitte.
- `scripts/render.py` – alle Overlays (Überschrift, Kategorie-Karten, Ball-Labels, TREFFER!,
  Nationalmannschafts-Karte, Getränke-Karten mit ✗, Gedankenblase mit Kakao + ratternden Zahnrädern
  über dem Kopf der rechten Person, Cacau-Karte, Google-Suchkarte). Die aktive Version ist der Block
  ab `# ======== v3 additions` (ältere Sprite-Funktionen davor sind Vorgänger, teils noch genutzt).
- `scripts/mix.py` – SFX-Zeitplan, Ducking, Lautheit.
- `references/style.md` – Design-Werte, Timings und SFX-Zuordnung des Referenzvideos.
- `references/font-urls.txt` – Font-Downloads (Google Fonts).
