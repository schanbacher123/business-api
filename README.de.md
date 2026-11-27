# Betriebe-API – Beispiele

🇬🇧 [English](README.md) · 🇩🇪 **Deutsch**

Beispielcode für die **[ainea Betriebe-API](https://ainea.org/de/)**: Handwerker, Anwälte, Ärzte und
andere Dienstleister in Europa und Nordamerika im Umkreis eines Ortes finden. Mit Adresse, Telefon, E-Mail
und Website, für Websites, Apps und KI-Bots.

```bash
curl "https://api.ainea.org/search?activity=Elektriker&location=Regensburg"
curl -G "https://api.ainea.org/company" --data-urlencode "name=SPL Rechtsanwälte"
```

Sie brauchen keinen Schlüssel und keine Registrierung. Die vollständige Dokumentation finden Sie unter **https://ainea.org/de/** (English: https://ainea.org,
Español: https://ainea.org/es/, Français: https://ainea.org/fr/), die technische OpenAPI-Referenz unter
https://api.ainea.org/docs.

## Inhalt

| Ordner | Was | Technik |
|---|---|---|
| [`examples/find-my-lawyer`](examples/find-my-lawyer) | Komplette Anwaltssuche nach Rechtsgebiet und Ort, mit Standortfreigabe | HTML + JavaScript, ohne Server |
| [`examples/notdienst`](examples/notdienst) | Notdienst-Finder: Schlüsseldienst, Rohrbruch, Elektriker, Abschleppdienst | eine HTML-Datei |
| [`examples/python`](examples/python) | Client-Bibliothek, Kommandozeilen-Suche, Backend mit Cache, Claude-Chatbot | Python 3.9+ |
| [`examples/javascript`](examples/javascript) | Suche mit Node.js | Node 18+, ohne Pakete |
| [`examples/curl`](examples/curl) | Alle Aufrufe zum Ausprobieren | Bash + curl |

## Schnellstart

**Browser-Beispiele:** `examples/find-my-lawyer/index.html` einfach im Browser öffnen oder per GitHub Pages
veröffentlichen.

**Python:**
```bash
cd examples/python
pip install -r requirements.txt
python suche.py "Anwalt Mietrecht" "Köln" --anzahl 5
```

**Node.js:**
```bash
node examples/javascript/suche.mjs "Dachdecker" "Regensburg" 3
```

**Claude-Chatbot:**
```bash
cd examples/python
export ANTHROPIC_API_KEY=...
python chatbot_claude.py
```

## API in Kürze

| Endpunkt | Zweck |
|---|---|
| `GET /search?activity=…&location=…` | Betriebe im Umkreis. Optional: `limit` (1–10, Standard 1), `radius_km` (Standard 30), `country`, `lat`/`lon` |
| `GET /company?name=…` | Bestimmten Betrieb über Namen oder Website finden (optional `location`; toleriert Tippfehler) |
| `GET /business/{id}` | Details zu einem Betrieb, inklusive Koordinaten |
| `GET /categories` | die 60 suchbaren Tätigkeiten |
| `POST /mcp` | MCP-Server für Claude und andere Agenten |
| `GET /openapi.json` | OpenAPI-Schema, z. B. für ChatGPT-GPT-Actions |

Parameter, Felder und Meldungen sind englisch. Die früheren deutschen Endpunkte (`/suche`, `/firma`, `/betrieb`,
`/kategorien`) funktionieren für bestehende Integrationen weiterhin.

Bei einem mehrdeutigen Ort (z. B. „Springfield“) kommen statt Treffern `candidates` zurück. Suchen Sie dann
erneut mit dem Wert aus `location_query`, z. B. `Springfield, US-IL`.

## Limits und Fair Use

Die API ist öffentlich und kostenlos. Damit sie es bleibt, gelten pro IP-Adresse höchstens **3 Abrufe pro Minute,
10 pro Stunde und 30 pro Tag**. Gezählt werden nur Abrufe, die Betriebsdaten liefern. Beim Überschreiten
antwortet die API mit HTTP 429 und dem Header `Retry-After`.

- **Plattformen:** Rufen Sie die API am besten direkt aus dem Browser Ihrer Nutzer auf (CORS ist freigeschaltet).
  Dann hat jeder Besucher sein eigenes Kontingent. Für Server-zu-Server-Nutzung vergeben wir auf Anfrage einen
  API-Schlüssel (Header `X-API-Key`).
- **Zwischenspeichern** von Ergebnissen für einige Stunden ist ausdrücklich erwünscht.
- **Nicht erlaubt** sind das systematische Auslesen der Daten, der Aufbau von Adresslisten und unverlangte
  Werbung an die gefundenen Kontakte.

## Daten und Hinweise

Datenquelle: öffentliche Informationen und Websites der Unternehmen. Alle Angaben sind ohne Gewähr. Die Sortierung ist keine Empfehlung und keine
Qualitätsbewertung. Es gelten die Nutzungsbedingungen und der Haftungsausschluss der API ([Nutzungsbedingungen](https://ainea.org/nutzungsbedingungen.html)).

## Lizenz

Der Beispielcode in diesem Repository steht unter der [MIT-Lizenz](LICENSE). Für die über die API abgerufenen
Daten gelten die oben genannten Bedingungen.

