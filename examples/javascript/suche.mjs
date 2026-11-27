// Suche mit Node.js 18+ (ohne zusaetzliche Pakete)
//   node suche.mjs "Dachdecker" "Regensburg" 3
const API = process.env.BETRIEBE_API_URL ?? "https://api.ainea.org";

export async function suche(taetigkeit, ort, { anzahl = 1, umkreisKm = 30, apiKey } = {}) {
  const url = new URL("/search", API);
  url.search = new URLSearchParams({ activity: taetigkeit, location: ort, limit: anzahl, radius_km: umkreisKm });
  const r = await fetch(url, { headers: apiKey ? { "X-API-Key": apiKey } : {} });
  const daten = await r.json();
  if (r.status === 429) {
    const e = new Error(daten.error);
    e.retryAfter = Number(r.headers.get("Retry-After") ?? 60);
    throw e;
  }
  if (daten.candidates) {
    const e = new Error(daten.error);
    e.kandidaten = daten.candidates.map(k => k.location_query);
    throw e;
  }
  if (daten.error) throw new Error(daten.error);
  return { ...daten, verbleibend: r.headers.get("X-RateLimit-Remaining") };
}

// Bestimmten Betrieb ueber Namen oder Website finden
export async function findeBetrieb(name, { ort, anzahl = 3, apiKey } = {}) {
  const url = new URL("/company", API);
  url.search = new URLSearchParams({ name, limit: anzahl, ...(ort ? { location: ort } : {}) });
  const r = await fetch(url, { headers: apiKey ? { "X-API-Key": apiKey } : {} });
  const daten = await r.json();
  if (!r.ok || daten.error) throw new Error(daten.error ?? `HTTP ${r.status}`);
  return daten.businesses;   // ggf. leer, dann steht in daten.hint ein Tipp
}

// Direkt aufgerufen? -> Kommandozeile
if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith("suche.mjs")) {
  const [taetigkeit = "Elektriker", ort = "Regensburg", anzahl = "3"] = process.argv.slice(2);
  try {
    const erg = await suche(taetigkeit, ort, { anzahl: Number(anzahl) });
    console.log(`${erg.activity} · ${erg.location} · ${erg.radius_km} km`);
    for (const b of erg.businesses) {
      console.log(`\n  ${b.name} (${b.distance_km} km)\n  ${b.address ?? ""}`);
      for (const f of ["phone", "email", "website"]) if (b[f]) console.log(`  ${f.padEnd(8)} ${b[f]}`);
    }
    if (erg.verbleibend !== null) console.log(`\nNoch ${erg.verbleibend} Abrufe in dieser Stunde.`);
  } catch (e) {
    console.error(e.message);
    if (e.kandidaten) console.error("Moeglich:", e.kandidaten.join(" | "));
    if (e.retryAfter) console.error(`Erneut in ${e.retryAfter} s`);
    process.exitCode = 1;
  }
}
