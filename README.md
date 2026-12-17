# Rowing Coach

Trainings-App für Rudern, gebaut als **eine einzige Datei** (`index.html`). Sie läuft im Browser, auch offline, und lässt sich auf dem Handy als App installieren. Pläne, Annahmen und Einträge liegen im Browser des Geräts.

## Dateien

| Datei | Zweck |
| --- | --- |
| `index.html` | Die ganze App (Oberfläche, Plan-Generator, Annahmen) |
| `sw.js` | Offline-Betrieb. Der Cache-Name muss zur App-Version passen |
| `manifest.webmanifest`, `icon-*.png` | Installation auf dem Startbildschirm |
| `tests/test_app.py` | Automatischer Test |

## Lokal öffnen

`index.html` im Browser öffnen. Für Offline-Betrieb und Installation muss die App über `https` oder `localhost` laufen, zum Beispiel mit `python -m http.server`.

## Test

```
pip install playwright
playwright install chromium
python tests/test_app.py
```

Der Test prüft JavaScript-Fehler, den eingebauten Selbsttest des Plan-Generators, die Annahmen-Tabellen samt Warnungen sowie `manifest.webmanifest` und `sw.js`. GitHub startet ihn bei jedem Pull Request und Push auf `main`.

## Arbeitsweise

- Änderungen entstehen auf einem eigenen Branch, nie direkt auf `main`.
- Danach ein Pull Request. Gemerged wird erst, wenn der Test grün ist.
- Bei jeder neuen Version `APP_VER` in `index.html` und `CACHE` in `sw.js` gemeinsam erhöhen (der Test prüft das). Ändert sich der Plan-Generator, auch `GEN_V` erhöhen.

## Wo liegt was in `index.html`

- `ASSUME`: alle Annahmen (Gruppe, Schlüssel, Name, Einheit, Standard, Minimum, Maximum, Schritt, Quelle).
- `A_TABS`: Annahmen, die als Tabelle bearbeitet werden (Phasenlängen, Masters, Pflichtumfang, Einheitendauer, Jugend, Zonengrenzen).
- `genPlan` und `allocPhases`: Plan-Generator und Verteilung der Wochen auf die Phasen nach Streckenklasse.
- `selfTest`: Testpläne mit festen Regeln, auch im Browser unter Einstellungen, Darstellung und App.
