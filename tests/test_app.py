"""Automatischer Test der Ruder-Trainer-App (eine Datei: index.html).

Start lokal:   pip install playwright && playwright install chromium && python tests/test_app.py
Der Test öffnet index.html im Browser (ohne Netzwerk) und prüft:
  1. Die App lädt ohne JavaScript-Fehler.
  2. Der eingebaute Selbsttest des Plan-Generators besteht vollständig.
  3. Die Annahmen-Tabellen sind da, die Prüffunktion ist entfernt.
  4. Die Warnungen in der Phasentabelle erscheinen und verschwinden wieder.
  5. manifest.webmanifest ist gültiges JSON, sw.js ist vorhanden.
Bei einem Fehler endet das Skript mit Exit-Code 1.
"""
import json
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
fails = []


def check(name, ok, info=""):
    print(("OK    " if ok else "FEHLER"), name, info)
    if not ok:
        fails.append(name)


def set_value(page, selector, value):
    page.fill(selector, str(value))
    page.dispatch_event(selector, "change")
    page.wait_for_timeout(150)


def phase_warning(page):
    return page.evaluate(
        "()=>{var w=document.querySelector('#aTab_ph [data-phwarn]');return w&&!w.hidden?w.textContent:''}"
    )


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 400, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        # Externe Anfragen (Schriften, Excel-Bibliothek) sperren: der Test läuft offline.
        page.route(re.compile(r"^https?://"), lambda r: r.abort())
        # Einführung überspringen
        page.add_init_script("try{localStorage.setItem('rt_ob',JSON.stringify({done:true}))}catch(e){}")

        # 1. Laden
        page.goto(URL + "#heute", wait_until="domcontentloaded")
        page.wait_for_timeout(800)
        check("App lädt ohne JavaScript-Fehler", not errors, "; ".join(errors[:3]))
        for h in ["#einheiten", "#plan", "#log", "#profil", "#optionen", "#optionen/plan", "#optionen/annahmen", "#optionen/check", "#optionen/daten"]:
            page.evaluate("(h)=>{location.hash=h}", h)
            page.wait_for_timeout(250)
        check("Hauptseiten öffnen ohne JavaScript-Fehler", not errors, "; ".join(errors[:3]))

        # 2. Selbsttest über die Oberfläche
        page.evaluate("()=>{location.hash='#optionen/ui'}")
        page.wait_for_selector("#stRun")
        page.click("#stRun")
        page.wait_for_function("()=>/Testfällen bestanden/.test(document.getElementById('stOut').textContent)", timeout=60000)
        txt = page.inner_text("#stOut")
        m = re.search(r"(\d+) von (\d+) Testfällen bestanden", txt)
        ok_n, all_n = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        check("Selbsttest des Plan-Generators", bool(m) and ok_n == all_n and all_n >= 16, f"{ok_n} von {all_n}")

        # 3. Annahmen im Trainer-Modus
        page.evaluate("()=>{location.hash='#optionen/trainer'}")
        page.wait_for_selector("#devOn")
        page.evaluate("()=>{var c=document.getElementById('devOn');if(!c.checked)c.click()}")
        page.wait_for_selector("#aTab_ph", state="attached")
        page.evaluate("()=>document.querySelectorAll('#devA details').forEach(d=>d.open=true)")
        tabs = page.evaluate("()=>[...document.querySelectorAll('#devA .aTab')].map(t=>t.dataset.tab)")
        check("Sechs Annahmen-Tabellen", sorted(tabs) == sorted(["ph", "ma", "wu", "du", "ju", "hf"]), str(tabs))
        n_rev = page.evaluate("()=>document.querySelectorAll('[data-rev],[data-revnote],[data-grprev],[data-anr]').length")
        check("Prüffunktion ist entfernt", n_rev == 0, f"{n_rev} Elemente")

        # 4. Warnungen der Phasentabelle
        check("Phasentabelle: Standardwerte ohne Warnung", phase_warning(page) == "")
        set_value(page, "#aTab_ph input[data-assume=wsP1]", 20)
        w = phase_warning(page)
        check("Phasentabelle: Summe ungleich 100 warnt", "Sprint" in w and "100" in w, w[:60])
        n_red = page.evaluate("()=>document.querySelectorAll('#aTab_ph td.phbad').length")
        check("Phasentabelle: falsche Summe wird markiert", n_red == 1, f"{n_red} Zellen")
        set_value(page, "#aTab_ph input[data-assume=wsP1]", 17.5)
        check("Phasentabelle: Warnung verschwindet bei 100 %", phase_warning(page) == "")
        set_value(page, "#aTab_ph input[data-assume=phSprintMax]", 2000)
        set_value(page, "#aTab_ph input[data-assume=phNormMax]", 1000)
        check("Streckengrenzen nicht aufsteigend warnt", "aufsteigen" in phase_warning(page))
        set_value(page, "#aTab_ph input[data-assume=phSprintMax]", 999)
        set_value(page, "#aTab_ph input[data-assume=phNormMax]", 4999)
        check("Streckengrenzen wieder in Ordnung", phase_warning(page) == "")
        browser.close()

    # 5. Dateien der App
    try:
        mf = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        check("manifest.webmanifest ist gültiges JSON", "name" in mf)
    except Exception as e:  # noqa: BLE001
        check("manifest.webmanifest ist gültiges JSON", False, str(e))
    check("sw.js vorhanden", (ROOT / "sw.js").is_file())

    print()
    if fails:
        print(f"{len(fails)} Prüfung(en) fehlgeschlagen: " + ", ".join(fails))
        sys.exit(1)
    print("Alle Prüfungen bestanden.")


if __name__ == "__main__":
    main()
