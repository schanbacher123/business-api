// Suche mit Node.js 18+ (ohne zusaetzliche Pakete)
//   node suche.mjs "Dachdecker" "Regensburg" 3
const API = process.env.BETRIEBE_API_URL ?? "https://api.ainea.org";

export async function suche(taetigkeit, ort, { anzahl = 1, umkreisKm = 30, apiKey } = {}) {
  const url = new URL("/suche", API);
  url.search = new URLSearchParams({ taetigkeit, ort, anzahl, umkreis_km: umkreisKm });
  const r = await fetch(url, { headers: apiKey ? { "X-API-Key": apiKey } : {} });
  const daten = await r.json();
  if (r.status === 429) {
    const e = new Error(daten.fehler);
    e.retryAfter = Number(r.headers.get("Retry-After") ?? 60);
    throw e;
  }
  if (daten.kandidaten) {
    const e = new Error(daten.fehler);
    e.kandidaten = daten.kandidaten.map(k => k.angabe);
    throw e;
  }
  if (daten.fehler) throw new Error(daten.fehler);
  return { ...daten, verbleibend: r.headers.get("X-RateLimit-Remaining") };
}

// Bestimmten Betrieb ueber Namen oder Website finden
export async function findeBetrieb(name, { ort, anzahl = 3, apiKey } = {}) {
  const url = new URL("/firma", API);
  url.search = new URLSearchParams({ name, anzahl, ...(ort ? { ort } : {}) });
  const r = await fetch(url, { headers: apiKey ? { "X-API-Key": apiKey } : {} });
  const daten = await r.json();
  if (!r.ok || daten.fehler) throw new Error(daten.fehler ?? `HTTP ${r.status}`);
  return daten.betriebe;   // ggf. leer, dann steht in daten.hinweis ein Tipp
}

// Direkt aufgerufen? -> Kommandozeile
if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith("suche.mjs")) {
  const [taetigkeit = "Elektriker", ort = "Regensburg", anzahl = "3"] = process.argv.slice(2);
  try {
    const erg = await suche(taetigkeit, ort, { anzahl: Number(anzahl) });
    console.log(`${erg.taetigkeit} · ${erg.ort} · ${erg.umkreis_km} km`);
    for (const b of erg.betriebe) {
      console.log(`\n  ${b.name} (${b.entfernung_km} km)\n  ${b.adresse ?? ""}`);
      for (const f of ["telefon", "email", "website"]) if (b[f]) console.log(`  ${f.padEnd(8)} ${b[f]}`);
    }
    if (erg.verbleibend !== null) console.log(`\nNoch ${erg.verbleibend} Abrufe in dieser Stunde.`);
  } catch (e) {
    console.error(e.message);
    if (e.kandidaten) console.error("Moeglich:", e.kandidaten.join(" | "));
    if (e.retryAfter) console.error(`Erneut in ${e.retryAfter} s`);
    process.exitCode = 1;
  }
}
