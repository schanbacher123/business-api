// findMyLawyer – Beispiel-Anwendung fuer die ainea Betriebe-API.
// Laeuft komplett im Browser (z.B. GitHub Pages). Jeder Besucher fragt die API selbst ab
// und hat damit sein eigenes Kontingent (10 Abrufe/Stunde).
// Zum Testen gegen einen eigenen Server: index.html?api=http://127.0.0.1:8000

const API = new URLSearchParams(location.search).get("api") ?? "https://api.ainea.org";

const RECHTSGEBIETE = {
  "Anwalt Arbeitsrecht": "Arbeitsrecht (Kündigung, Abfindung)",
  "Anwalt Familienrecht / Scheidung": "Familienrecht & Scheidung",
  "Anwalt Mietrecht": "Mietrecht",
  "Anwalt Bau- & Energierecht": "Bau- & Energierecht (Solar, Wärmepumpe)",
  "Anwalt Erbrecht": "Erbrecht & Testament",
  "Anwalt Strafrecht": "Strafrecht",
  "Anwalt Verkehrsrecht": "Verkehrsrecht (Unfall, Bußgeld)",
  "Notar": "Notar",
};

const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const sichereUrl = u => (/^https?:\/\//i.test(u ?? "") ? u : null);

for (const [wert, text] of Object.entries(RECHTSGEBIETE)) $("rechtsgebiet").add(new Option(text, wert));

let koordinaten = null;   // gesetzt, wenn der Nutzer seinen Standort freigibt

async function sucheKanzleien({ ort, lat, lon }) {
  const params = { activity: $("rechtsgebiet").value, limit: 10, radius_km: $("umkreis").value };
  if (lat != null) Object.assign(params, { lat, lon }); else params.location = ort;
  const url = new URL("/search", API);
  url.search = new URLSearchParams(params);

  const antwort = await fetch(url);
  const daten = await antwort.json();
  if (antwort.status === 429) {
    throw new Error(`Zu viele Suchen in kurzer Zeit. ${daten.error ?? ""}`);
  }
  if (daten.candidates) return { auswahl: daten.candidates.map(k => k.location_query), meldung: daten.error };
  if (daten.error) throw new Error(daten.error);
  return { kanzleien: daten.businesses, ort: daten.location, umkreis: daten.radius_km, erweitert: daten.radius_extended };
}

function zeigeKanzleien(erg) {
  $("status").textContent = erg.kanzleien.length
    ? `${erg.kanzleien.length} Kanzleien im Umkreis von ${erg.umkreis} km um ${erg.ort}` + (erg.erweitert ? " (Umkreis erweitert)" : "")
    : `Keine Kanzlei im Umkreis von ${erg.umkreis} km um ${erg.ort} gefunden.`;
  $("ergebnisse").innerHTML = erg.kanzleien.map(k => {
    const web = sichereUrl(k.website);
    return `<article class="kanzlei">
      <h3>${esc(k.name)}</h3>
      <div class="unter">${esc(RECHTSGEBIETE[$("rechtsgebiet").value] ?? k.category)} · ${k.distance_km} km · ${esc(k.address)}</div>
      <div class="kontakt">
        ${k.phone ? `<a href="tel:${esc(k.phone.replace(/[^+\d]/g, ""))}">☎ ${esc(k.phone)}</a>` : ""}
        ${k.email ? `<a href="mailto:${esc(k.email)}">✉ E-Mail</a>` : ""}
        ${web ? `<a href="${esc(web)}" target="_blank" rel="noopener nofollow">🌐 Website</a>` : ""}
      </div></article>`;
  }).join("");
}

function zeigeAuswahl(erg) {
  $("status").innerHTML = `<div class="auswahl">${esc(erg.meldung)}<br>` +
    erg.auswahl.map(a => `<button data-ort="${esc(a)}">${esc(a)}</button>`).join("") + "</div>";
  $("ergebnisse").innerHTML = "";
  document.querySelectorAll(".auswahl button").forEach(b => b.addEventListener("click", () => {
    $("ort").value = b.dataset.ort;
    starten({ ort: b.dataset.ort });
  }));
}

async function starten(eingabe) {
  const knopf = document.querySelector("button[type=submit]");
  knopf.disabled = true;
  $("status").textContent = "Suche läuft …";
  try {
    const erg = await sucheKanzleien(eingabe);
    erg.auswahl ? zeigeAuswahl(erg) : zeigeKanzleien(erg);
  } catch (e) {
    $("status").innerHTML = `<div class="fehler">${esc(e.message)}</div>`;
    $("ergebnisse").innerHTML = "";
  } finally {
    knopf.disabled = false;
  }
}

$("suche").addEventListener("submit", e => {
  e.preventDefault();
  koordinaten = null;
  starten({ ort: $("ort").value.trim() });
});

$("standort").addEventListener("click", () => {
  if (!navigator.geolocation) return ($("status").textContent = "Ihr Browser unterstützt keine Standortfreigabe.");
  $("status").textContent = "Standort wird ermittelt …";
  navigator.geolocation.getCurrentPosition(
    p => {
      koordinaten = { lat: p.coords.latitude.toFixed(4), lon: p.coords.longitude.toFixed(4) };
      $("ort").value = "Mein Standort";
      starten(koordinaten);
    },
    () => ($("status").textContent = "Standort nicht verfügbar – bitte Ort eingeben."),
    { timeout: 10000 }
  );
});
