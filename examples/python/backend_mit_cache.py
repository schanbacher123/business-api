"""
Beispiel-Backend fuer eine Plattform (z.B. findMyLawyer) mit eigenem Server.

Warum ein Backend?
  - Ihr Server buendelt die Anfragen aller Nutzer und speichert Ergebnisse zwischen (Cache).
    Gleiche Suchen ("Anwalt Mietrecht" in "Koeln") kosten dann nur einmal Kontingent.
  - Ein API-Schluessel (fuer hoehere Limits) bleibt geheim auf dem Server.
  - Sie koennen eigene Daten ergaenzen (Bewertungen, Termine, ...).

Hinweis: Ohne API-Schluessel teilen sich alle Nutzer das Limit Ihrer Server-IP
(10 Abrufe/Stunde). Fuer Plattformen: Schluessel anfragen oder die API direkt aus dem
Browser aufrufen (siehe ../find-my-lawyer).

Start:
    pip install -r requirements.txt
    set BETRIEBE_API_KEY=...        (Windows; Linux/Mac: export ...)   - optional
    uvicorn backend_mit_cache:app --port 8080
    -> http://127.0.0.1:8080/api/kanzleien?rechtsgebiet=Anwalt%20Mietrecht&ort=K%C3%B6ln
"""
import time
from threading import Lock

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from betriebe_api import BetriebeAPI, BetriebeAPIFehler, LimitErreicht, OrtMehrdeutig

CACHE_SEKUNDEN = 6 * 3600
RECHTSGEBIETE = ["Anwalt Arbeitsrecht", "Anwalt Familienrecht / Scheidung", "Anwalt Mietrecht",
                 "Anwalt Bau- & Energierecht", "Anwalt Erbrecht", "Anwalt Strafrecht", "Anwalt Verkehrsrecht", "Notar"]

app = FastAPI(title="findMyLawyer Backend (Beispiel)")
api = BetriebeAPI()
_cache, _lock = {}, Lock()


def aus_cache(schluessel, laden):
    jetzt = time.time()
    with _lock:
        eintrag = _cache.get(schluessel)
        if eintrag and jetzt - eintrag[0] < CACHE_SEKUNDEN:
            return eintrag[1]
    wert = laden()
    with _lock:
        _cache[schluessel] = (jetzt, wert)
        if len(_cache) > 10_000:                     # einfacher Speicherschutz
            for k in sorted(_cache, key=lambda k: _cache[k][0])[:1000]:
                _cache.pop(k, None)
    return wert


@app.get("/api/rechtsgebiete")
def rechtsgebiete():
    return RECHTSGEBIETE


@app.get("/api/kanzleien")
def kanzleien(rechtsgebiet: str = Query(...), ort: str = Query(..., max_length=100),
              umkreis_km: int = Query(30, ge=1, le=100)):
    if rechtsgebiet not in RECHTSGEBIETE:
        raise HTTPException(400, "Unbekanntes Rechtsgebiet")
    schluessel = (rechtsgebiet, ort.strip().lower(), umkreis_km)
    try:
        antwort = aus_cache(schluessel, lambda: api.suche(rechtsgebiet, ort, anzahl=10, umkreis_km=umkreis_km,
                                                           ganze_antwort=True))
    except OrtMehrdeutig as e:
        return {"auswahl": e.angaben}
    except LimitErreicht as e:
        return JSONResponse({"fehler": "Gerade zu viele Anfragen, bitte später erneut."}, status_code=503,
                            headers={"Retry-After": str(e.sekunden)})
    except BetriebeAPIFehler as e:
        raise HTTPException(404, str(e))
    return {"ort": antwort["location"], "kanzleien": antwort["businesses"]}
