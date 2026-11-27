#!/usr/bin/env bash
# Beispiele fuer die ainea Betriebe-API mit curl.  Aufruf:  bash beispiele.sh
API="${API:-https://api.ainea.org}"

echo "== Ein Elektriker in Regensburg (Standard: 1 Treffer)"
curl -s "$API/suche?taetigkeit=Elektriker&ort=Regensburg"; echo

echo "== Bis zu 5 Dachdecker im Umkreis von 20 km um die PLZ 80331"
curl -s -G "$API/suche" --data-urlencode "taetigkeit=Dachdecker" \
     --data-urlencode "ort=80331" -d anzahl=5 -d umkreis_km=20; echo

echo "== Englischer Suchbegriff, Ort mit Region"
curl -s -G "$API/suche" --data-urlencode "taetigkeit=plumber" --data-urlencode "ort=Springfield, US-IL"; echo

echo "== Koordinaten statt Ort (Schluesseldienst in Muenchen)"
curl -s -G "$API/suche" --data-urlencode "taetigkeit=Schlüsseldienst" -d lat=48.137 -d lon=11.575; echo

echo "== Bestimmten Betrieb ueber den Namen finden (auch Teile, Tippfehler, Domain)"
curl -s -G "$API/firma" --data-urlencode "name=SPL Rechtsanwälte"; echo
curl -s -G "$API/firma" --data-urlencode "name=spl-rechtsanwaelte.de"; echo

echo "== Limits ansehen (Header)"
curl -s -D - -o /dev/null "$API/suche?taetigkeit=Friseur&ort=Wien" | grep -i -E "ratelimit|retry-after"

echo "== Liste der Taetigkeiten (kostet kein Kontingent)"
curl -s "$API/kategorien" | head -c 400; echo
