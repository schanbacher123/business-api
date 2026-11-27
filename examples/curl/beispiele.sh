#!/usr/bin/env bash
# Beispiele fuer die ainea Betriebe-API mit curl.  Aufruf:  bash beispiele.sh
API="${API:-https://api.ainea.org}"

echo "== Ein Elektriker in Regensburg (Standard: 1 Treffer)"
curl -s "$API/search?activity=Elektriker&location=Regensburg"; echo

echo "== Bis zu 5 Dachdecker im Umkreis von 20 km um die PLZ 80331"
curl -s -G "$API/search" --data-urlencode "activity=Dachdecker" \
     --data-urlencode "location=80331" -d limit=5 -d radius_km=20; echo

echo "== Englischer Suchbegriff, Ort mit Region"
curl -s -G "$API/search" --data-urlencode "activity=plumber" --data-urlencode "location=Springfield, US-IL"; echo

echo "== Koordinaten statt Ort (Schluesseldienst in Muenchen)"
curl -s -G "$API/search" --data-urlencode "activity=Schlüsseldienst" -d lat=48.137 -d lon=11.575; echo

echo "== Bestimmten Betrieb ueber den Namen finden (auch Teile, Tippfehler, Domain)"
curl -s -G "$API/company" --data-urlencode "name=SPL Rechtsanwälte"; echo
curl -s -G "$API/company" --data-urlencode "name=spl-rechtsanwaelte.de"; echo

echo "== Limits ansehen (Header)"
curl -s -D - -o /dev/null "$API/search?activity=Friseur&location=Wien" | grep -i -E "ratelimit|retry-after"

echo "== Liste der Taetigkeiten (kostet kein Kontingent)"
curl -s "$API/categories" | head -c 400; echo
