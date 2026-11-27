"""
Kleiner Python-Client fuer die ainea Betriebe-API.

    from betriebe_api import BetriebeAPI, OrtMehrdeutig, LimitErreicht
    api = BetriebeAPI()
    for b in api.suche("Dachdecker", "Regensburg", anzahl=5):
        print(b["name"], b["distance_km"], b.get("phone"))
    for b in api.finde("SPL Rechtsanwaelte"):          # Suche nach Firmenname
        print(b["name"], b.get("phone"), b.get("email"))

Die API-Antworten haben englische Feldnamen (businesses, distance_km, phone, address ...).
"""
import os
import time

import requests

STANDARD_URL = "https://api.ainea.org"


class BetriebeAPIFehler(Exception):
    pass


class OrtMehrdeutig(BetriebeAPIFehler):
    def __init__(self, meldung, kandidaten):
        super().__init__(meldung)
        self.kandidaten = kandidaten                 # Liste von dicts mit "location_query"

    @property
    def angaben(self):
        return [k["location_query"] for k in self.kandidaten]


class LimitErreicht(BetriebeAPIFehler):
    def __init__(self, meldung, sekunden):
        super().__init__(meldung)
        self.sekunden = sekunden


class BetriebeAPI:
    def __init__(self, basis_url=None, api_key=None, timeout=15):
        self.basis = (basis_url or os.environ.get("BETRIEBE_API_URL") or STANDARD_URL).rstrip("/")
        self.sitzung = requests.Session()
        self.sitzung.headers["User-Agent"] = "betriebe-api-beispiele/1.0"
        key = api_key or os.environ.get("BETRIEBE_API_KEY")
        if key:
            self.sitzung.headers["X-API-Key"] = key   # nur noetig fuer hoehere Limits
        self.timeout = timeout
        self.verbleibend = None                     # Abrufe in dieser Stunde (aus Header)

    def _get(self, pfad, params=None):
        r = self.sitzung.get(self.basis + pfad, params=params, timeout=self.timeout)
        if r.headers.get("X-RateLimit-Remaining") is not None:
            self.verbleibend = int(r.headers["X-RateLimit-Remaining"])
        daten = r.json()
        if r.status_code == 429:
            raise LimitErreicht(daten.get("error", "Rate limit reached"), int(r.headers.get("Retry-After", 60)))
        r.raise_for_status()
        if "candidates" in daten:
            raise OrtMehrdeutig(daten["error"], daten["candidates"])
        if "error" in daten:
            raise BetriebeAPIFehler(daten["error"])
        return daten

    def suche(self, taetigkeit, ort=None, *, anzahl=1, umkreis_km=30, land=None, lat=None, lon=None,
              ganze_antwort=False):
        params = {"activity": taetigkeit, "limit": anzahl, "radius_km": umkreis_km}
        if ort:
            params["location"] = ort
        if land:
            params["country"] = land
        if lat is not None and lon is not None:
            params.update(lat=lat, lon=lon)
        daten = self._get("/search", params)
        return daten if ganze_antwort else daten["businesses"]

    def finde(self, name, ort=None, *, anzahl=3, land=None, ganze_antwort=False):
        """Bestimmten Betrieb ueber Namen oder Website finden, z.B. finde("SPL Rechtsanwaelte", "Stuttgart")."""
        params = {"name": name, "limit": anzahl}
        if ort:
            params["location"] = ort
        if land:
            params["country"] = land
        daten = self._get("/company", params)
        return daten if ganze_antwort else daten["businesses"]

    def details(self, betrieb_id):
        return self._get(f"/business/{betrieb_id}")

    def kategorien(self):
        return [t["name"] for t in self._get("/categories")["activities"]]

    def suche_mit_warten(self, *args, max_warten_s=120, **kwargs):
        """Wie suche(), wartet aber bei kurzem Limit (z.B. 3/Minute) automatisch."""
        try:
            return self.suche(*args, **kwargs)
        except LimitErreicht as e:
            if e.sekunden > max_warten_s:
                raise
            time.sleep(e.sekunden)
            return self.suche(*args, **kwargs)
