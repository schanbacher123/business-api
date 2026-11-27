"""
Kommandozeilen-Suche.

    python suche.py "Dachdecker" "Regensburg"
    python suche.py "Anwalt Mietrecht" "Köln" --anzahl 5
    python suche.py "plumber" "Springfield"          # zeigt Auswahl bei mehrdeutigem Ort
"""
import argparse

from betriebe_api import BetriebeAPI, LimitErreicht, OrtMehrdeutig


def main():
    ap = argparse.ArgumentParser(description="Betriebe im Umkreis suchen")
    ap.add_argument("taetigkeit")
    ap.add_argument("ort")
    ap.add_argument("--anzahl", type=int, default=3)
    ap.add_argument("--umkreis", type=float, default=30)
    a = ap.parse_args()

    api = BetriebeAPI()
    ort = a.ort
    while True:
        try:
            antwort = api.suche(a.taetigkeit, ort, anzahl=a.anzahl, umkreis_km=a.umkreis, ganze_antwort=True)
            break
        except OrtMehrdeutig as e:
            print(e)
            for i, angabe in enumerate(e.angaben, 1):
                print(f"  {i}) {angabe}")
            wahl = input("Nummer waehlen: ").strip()
            ort = e.angaben[int(wahl) - 1]
        except LimitErreicht as e:
            print(f"{e}  (wieder moeglich in {e.sekunden} s)")
            return

    print(f"\n{antwort['activity']} · {antwort['location']} · {antwort['radius_km']} km"
          + (" (Umkreis erweitert)" if antwort.get("radius_extended") else ""))
    if not antwort["businesses"]:
        print("Keine Treffer.")
    for b in antwort["businesses"]:
        print(f"\n  {b['name']}  ({b['distance_km']} km)")
        print(f"  {b.get('address', '')}")
        for feld in ("phone", "email", "website"):
            if b.get(feld):
                print(f"  {feld:8} {b[feld]}")
    if api.verbleibend is not None:
        print(f"\nNoch {api.verbleibend} Abrufe in dieser Stunde.")


if __name__ == "__main__":
    main()
