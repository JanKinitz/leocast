# Blender-Figuren

- `figlib.py`: Baukasten (Fell, Augen mit Lidern, Mund, Strick, Bewegungskurven, Licht, Rendern)
- `stern.py`, `schneemann.py`, `wuschel.py`: je eine Figur mit Ruhe-Schleife (idle) und Antipp-Bewegung (tap)
- `kit.py`: Kürzel für neue Figuren (Gesicht, Arme, Mütze, Standard-Bewegungen); alle Figuren außer den ersten dreien nutzen es
- `schatten.py`: blendet den Bodenschatten am Bildrand aus

- `toene.py`: Tonspuren passend zu den Antipp-Bewegungen; `python toene.py` schreibt `public/figuren3d/<figur>.mp3`

Einrichten: `pip install bpy==5.3.1 scipy opencv-python-headless` (Python 3.13), dazu ffmpeg mit libvpx-vp9.

Testbild: `python stern.py still idle 0.4 tap 1.8` · Film rendern und verpacken: `./film.sh stern` (ca. 20 Minuten je Figur)

Neue Figur: Skript anlegen, `./film.sh <kennung>`, Kennung in `FILM_FIGURES` (`lib/figureFilms.ts`) eintragen.

Schneller geht es auf GitHub: Figuren in `auftrag.txt` eintragen und auf den Zweig `blender-render` pushen (`.github/workflows/blender.yml`).
Alle Figuren rendern gleichzeitig, die Filme liegen danach im Zweig `filme` (ca. 25 Minuten).
