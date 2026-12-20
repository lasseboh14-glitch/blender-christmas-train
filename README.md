# Weihnachtszug – Blender-Szene

Ein gemütliches Zimmer mit großem Weihnachtsbaum, einer Spielzeugeisenbahn
auf einer runden Schiene, Messing- und Glas-Materialien, warmen Lichtern und
Dampfwolken. Die Szene ist komplett mit Python in Blender gebaut.

Der Höhepunkt ist der Lichtwechsel: Zuerst scheint die Sonne herein. Dann
geht die Sonne aus, und nur noch die Baumlichter, die Zugfenster, die
Wandleuchten und der Scheinwerfer der Lok beleuchten den Raum.

## Dateien

| Datei | Inhalt |
| --- | --- |
| `build_scene.py` | Einstiegspunkt: Zug, Dampf, Licht, Kamera, Animation und Render-Einstellungen. |
| `scene_parts.py` | Bausteine: Materialien, Raum, Schiene, Baum, Geschenke, Hilfsfunktionen. Wird von `build_scene.py` geladen. |
| `scene.blend` | Fertige Blender-Datei (mit `build_scene.py` gebaut, Blender 4.5 LTS). |
| `christmas-train.mp4` | Fertiges Video: 1920×1080, 24 Bilder/s, 22 Sekunden, H.264. |
| `poster.jpg` | Vorschaubild aus dem Video (lokal beigelegt). |

Hinweis: `scene.blend`, `christmas-train.mp4` und `poster.jpg` sind große
Dateien und liegen im lokalen Projektordner. Der Quellcode hier baut die
Szene und rendert das Video damit neu.

## Video ansehen

`christmas-train.mp4` einfach doppelklicken.

## Selbst rendern

Getestet mit Blender 4.5.18 LTS (Windows, EEVEE Next). Blender ist kostenlos
und Open Source: https://www.blender.org/download/

```sh
# 1) Szene neu bauen (optional, scene.blend liegt schon fertig dabei)
blender -b --factory-startup --python build_scene.py -- --save scene.blend

# 2) Ein Testbild rendern (Bild 300 = Nachtaufnahme)
blender -b scene.blend -o //test_ -F PNG -f 300

# 3) Das ganze Video rendern (528 Einzelbilder)
blender -b scene.blend -o //frames/f_ -F PNG -a

# 4) Einzelbilder zu MP4 machen (ffmpeg muss installiert sein)
ffmpeg -framerate 24 -i frames/f_%04d.png -c:v libx264 -preset slow -crf 16 \
  -pix_fmt yuv420p -movflags +faststart christmas-train.mp4

# 5) Vorschaubild aus dem Video holen (Sekunde 12,25 = Nachtaufnahme)
ffmpeg -ss 12.25 -i christmas-train.mp4 -frames:v 1 -vf scale=1280:-1 poster.jpg
```

Auf einem Rechner ohne Grafikkarte kann man in `build_scene.py` mit
`--engine CYCLES` rendern (dauert länger). Die Szene braucht keine externen
Texturen oder Modelle – alles ist im Skript erzeugt.

## Aufbau der Szene

- **Raum:** Dielenboden (prozedural), Tapete, Holzvertäfelung, runder roter
  Teppich mit Goldrand, zwei Fenster, zwei Wandleuchten, zwei Bilder.
- **Baum:** Tannengrün aus Kegel-Etagen und vielen Zweigspitzen, 230 kleine
  Lämpchen als Leuchtkugeln, 54 Kugeln in sechs Farben, Stern oben.
- **Schiene:** Schotterring, 88 Schwellen, zwei Schienen.
- **Zug:** Lokomotive (Kessel, Rauchfang, Kuppeln, Führerhaus mit beleuchteten
  Fenstern, Scheinwerfer mit echtem Spotlicht, Räder mit Speichen, Treibstangen),
  Tender mit Kohle, zwei Waggons mit beleuchteten Fenstern.
- **Dampf:** 74 Wolken aus je fünf Kugeln, die aus dem Schornstein steigen,
  größer werden und sich am Ende zusammenziehen.
- **Animation:**
  - Der Zug fährt zwei Runden auf der Schiene (eine Runde = 11 s), Räder und
    Treibstangen drehen mit.
  - Die Kamera fährt von der Totale nah an den Zug heran und wieder zurück.
  - Ab Sekunde 10,6 geht die Sonne aus (1,7 s Übergang). Gleichzeitig gehen
    Baumlichter, Stern, Zugfenster, Wandleuchten und der Scheinwerfer an.
- **Bildlook:** AgX, leichte Tiefenschärfe, Bewegungsunschärfe und ein
  Bloom-Effekt für die Lichter.

## Zeiten ändern

- `DUR` – Länge des Videos in Sekunden.
- `T_OFF` und `FADE` – wann und wie schnell das Licht umschaltet.
- `LOOP_TIME` – Dauer einer Zugrunde.
- `CAM_KEYS` – Kamerapositionen, Blickziele und Brennweiten.
