# Business API – Examples

🇬🇧 **English** · 🇩🇪 [Deutsch](README.de.md)

Example code for the **[ainea Business API](https://ainea.org/)**: find tradespeople, lawyers, doctors and other
service providers near any location in Europe and North America – with address, phone, email and website. For
websites, apps and AI agents.

```bash
curl "https://api.ainea.org/suche?taetigkeit=electrician&ort=Manchester"
curl -G "https://api.ainea.org/firma" --data-urlencode "name=SPL Rechtsanwälte"
```

No key and no sign-up needed. Full documentation: **https://ainea.org** (Deutsch: https://ainea.org/de/,
Español: https://ainea.org/es/, Français: https://ainea.org/fr/); technical OpenAPI reference:
https://api.ainea.org/docs.

> **Note:** parameter and field names of the API are German (`taetigkeit` = activity, `ort` = place,
> `anzahl` = number of results, `umkreis_km` = radius). Search terms work in English, German, French, Spanish,
> Italian, Dutch and Polish (e.g. `plumber`, `Klempner`, `plombier`). Categories are returned with German names.

## Contents

| Folder | What | Technology |
|---|---|---|
| [`examples/find-my-lawyer`](examples/find-my-lawyer) | Complete lawyer search by practice area and location, with location sharing | HTML + JavaScript, no server |
| [`examples/notdienst`](examples/notdienst) | Emergency finder: locksmith, burst pipe, electrician, towing | single HTML file |
| [`examples/python`](examples/python) | Client library, command-line search, backend with cache, Claude chatbot | Python 3.9+ |
| [`examples/javascript`](examples/javascript) | Search with Node.js | Node 18+, no packages |
| [`examples/curl`](examples/curl) | All requests to try out | Bash + curl |

The example UIs and code comments are in German; the API calls work the same in any language.

## Quick start

**Browser examples:** simply open `examples/find-my-lawyer/index.html` in your browser or publish it via
GitHub Pages.

**Python:**
```bash
cd examples/python
pip install -r requirements.txt
python suche.py "tenancy lawyer" "Cologne" --anzahl 5
```

**Node.js:**
```bash
node examples/javascript/suche.mjs "roofer" "Regensburg" 3
```

**Claude chatbot:**
```bash
cd examples/python
export ANTHROPIC_API_KEY=...
python chatbot_claude.py
```

## API at a glance

| Endpoint | Purpose |
|---|---|
| `GET /suche?taetigkeit=…&ort=…` | Businesses nearby. Optional: `anzahl` (1–10, default 1), `umkreis_km` (default 30), `land`, `lat`/`lon` |
| `GET /firma?name=…` | Find a specific business by name or website (optional `ort`; tolerates typos) |
| `GET /betrieb/{id}` | Details of a business, including coordinates |
| `GET /kategorien` | the 60 searchable activities |
| `POST /mcp` | MCP server for Claude and other agents |
| `GET /openapi.json` | OpenAPI schema, e.g. for ChatGPT GPT actions |

If a place is ambiguous (e.g. “Springfield”), the response contains `kandidaten` (candidates) instead of results.
Search again with the value of `angabe`, e.g. `Springfield, US-IL`.

## Limits and fair use

The API is public and free. To keep it that way, each IP address may make at most **3 requests per minute,
10 per hour and 30 per day**. Only requests that return business data are counted. When exceeded, the API
responds with HTTP 429 and a `Retry-After` header.

- **Platforms:** ideally call the API directly from your users’ browsers (CORS is enabled) – then every visitor has
  their own quota. For server-to-server use we issue an API key on request (header `X-API-Key`).
- **Caching** results for a few hours is explicitly welcome.
- **Not allowed:** systematic harvesting of the data, building address lists and sending unsolicited advertising to
  the contacts found.

## Data and disclaimer

Data source: public information and company websites. All information is provided without warranty. The ranking is
neither a recommendation nor a quality rating. The API’s
[terms of use and disclaimer](https://ainea.org/nutzungsbedingungen.html) apply (German, legally binding).

## License

The example code in this repository is licensed under the [MIT License](LICENSE). The data retrieved via the API is
subject to the terms mentioned above.
