"""
Eigener Chatbot mit Claude, der die Betriebe-API als Werkzeug nutzt (Tool-Calling).

    pip install -r requirements.txt
    set ANTHROPIC_API_KEY=...       (Linux/Mac: export ANTHROPIC_API_KEY=...)
    python chatbot_claude.py

Tipp: Statt eigenem Code koennen Sie in Claude auch direkt den MCP-Konnektor
https://api.ainea.org/mcp hinzufuegen.
"""
import json

import anthropic
import requests

API = "https://api.ainea.org"
MODELL = "claude-sonnet-5-5"

WERKZEUGE = [
    {"name": "suche_betriebe",
     "description": ("Sucht Handwerker, Ärzte, Anwälte und andere Dienstleister im Umkreis eines Ortes "
                     "(Europa, Nordamerika). Liefert Adresse, Telefon, E-Mail, Website. Ist der Ort "
                     "mehrdeutig, kommen 'kandidaten' zurück - dann den Nutzer fragen."),
     "input_schema": {"type": "object", "properties": {
         "taetigkeit": {"type": "string", "description": "z.B. Klempner, Fachanwalt Mietrecht, plumber"},
         "ort": {"type": "string", "description": "Ort, Stadtteil oder PLZ, ggf. mit Land, z.B. 'Paris, FR'"},
         "anzahl": {"type": "integer", "minimum": 1, "maximum": 10, "description": "Standard 3"},
         "umkreis_km": {"type": "number", "minimum": 1, "maximum": 100}},
         "required": ["taetigkeit", "ort"]}},
    {"name": "finde_betrieb",
     "description": ("Findet einen bestimmten Betrieb über seinen Namen oder seine Website und liefert Telefon, "
                     "E-Mail, Adresse. Für Fragen wie 'Wie erreiche ich die Firma XY?'."),
     "input_schema": {"type": "object", "properties": {
         "name": {"type": "string", "description": "Firmenname (auch Teile) oder Domain, z.B. firma.de"},
         "ort": {"type": "string", "description": "optional: Ort zur Eingrenzung"}},
         "required": ["name"]}},
    {"name": "kategorien",
     "description": "Liste der suchbaren Tätigkeiten.",
     "input_schema": {"type": "object", "properties": {}}},
]

SYSTEM = ("Du hilfst Menschen, passende Betriebe zu finden. Nutze suche_betriebe für konkrete Suchen. "
          "Nenne Name, Entfernung, Telefon und Website. Weise darauf hin, dass die Sortierung keine "
          "Qualitätsbewertung ist.")


def werkzeug_ausfuehren(name, eingabe):
    try:
        if name == "suche_betriebe":
            params = {"anzahl": 3, **eingabe}
            r = requests.get(f"{API}/suche", params=params, timeout=15)
        elif name == "finde_betrieb":
            r = requests.get(f"{API}/firma", params=eingabe, timeout=15)
        else:
            r = requests.get(f"{API}/kategorien", timeout=15)
        return r.json()
    except requests.RequestException as e:
        return {"fehler": f"API nicht erreichbar: {e}"}


def main():
    client = anthropic.Anthropic()
    verlauf = []
    print("Fragen Sie z.B.: 'Ich suche eine Fachanwältin für Familienrecht in Graz.'  (leer = Ende)")
    while True:
        frage = input("\nSie: ").strip()
        if not frage:
            break
        verlauf.append({"role": "user", "content": frage})
        while True:
            antwort = client.messages.create(model=MODELL, max_tokens=1500, system=SYSTEM,
                                             tools=WERKZEUGE, messages=verlauf)
            verlauf.append({"role": "assistant", "content": antwort.content})
            aufrufe = [b for b in antwort.content if b.type == "tool_use"]
            if not aufrufe:
                print("\nBot:", "".join(b.text for b in antwort.content if b.type == "text"))
                break
            verlauf.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": a.id,
                 "content": json.dumps(werkzeug_ausfuehren(a.name, a.input), ensure_ascii=False)}
                for a in aufrufe]})


if __name__ == "__main__":
    main()
