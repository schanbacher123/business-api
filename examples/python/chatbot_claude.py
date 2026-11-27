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
    {"name": "search_businesses",
     "description": ("Finds tradespeople, doctors, lawyers and other service providers near a location "
                     "(Europe, North America). Returns address, phone, email, website. If the location is "
                     "ambiguous, 'candidates' are returned - then ask the user."),
     "input_schema": {"type": "object", "properties": {
         "activity": {"type": "string", "description": "e.g. plumber, tenancy lawyer, Klempner"},
         "location": {"type": "string", "description": "place, district or postcode, optionally with country, e.g. 'Paris, FR'"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 10, "description": "default 3"},
         "radius_km": {"type": "number", "minimum": 1, "maximum": 100}},
         "required": ["activity", "location"]}},
    {"name": "find_company",
     "description": ("Finds a specific business by its name or website and returns phone, email, address. "
                     "For questions like 'How do I contact company XY?'."),
     "input_schema": {"type": "object", "properties": {
         "name": {"type": "string", "description": "company name (also partial) or domain, e.g. company.com"},
         "location": {"type": "string", "description": "optional: place to narrow down"}},
         "required": ["name"]}},
    {"name": "list_categories",
     "description": "List of searchable activities.",
     "input_schema": {"type": "object", "properties": {}}},
]

SYSTEM = ("Du hilfst Menschen, passende Betriebe zu finden. Nutze search_businesses für konkrete Suchen und "
          "find_company, wenn nach einer bestimmten Firma gefragt wird. Nenne Name, Entfernung, Telefon und "
          "Website. Weise darauf hin, dass die Sortierung keine Qualitätsbewertung ist.")


def werkzeug_ausfuehren(name, eingabe):
    try:
        if name == "search_businesses":
            params = {"limit": 3, **eingabe}
            r = requests.get(f"{API}/search", params=params, timeout=15)
        elif name == "find_company":
            r = requests.get(f"{API}/company", params=eingabe, timeout=15)
        else:
            r = requests.get(f"{API}/categories", timeout=15)
        return r.json()
    except requests.RequestException as e:
        return {"error": f"API not reachable: {e}"}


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
