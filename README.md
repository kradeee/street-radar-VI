# Street Radar

Mappa della città in stile GTA: vista 3D inclinata con edifici estrusi, blip per tabacchi, banche, distributori e fast food, radar, destinazione con percorso e modalità guida.

Online: https://kradeee.github.io/street-radar-VI/ (installabile: Aggiungi a schermata Home)

Dati: © OpenStreetMap contributors (Overpass API), tile OpenFreeMap / OpenMapTiles, percorsi OSRM (routing.openstreetmap.de di FOSSGIS, auto e a piedi), ricerca Nominatim.

## Dati dei posti

Ogni lunedì l'automazione `Aggiorna i posti (Italia)` (cartella `.github/workflows`) scarica l'estratto di OpenStreetMap per l'Italia da Geofabrik, tiene tabacchi, banche, bancomat, distributori, colonnine e fast food e li scrive in `dati/` divisi per zona (`tools/build_dati.py`). L'app legge quei file; fuori dall'Italia usa Overpass e Nominatim. Si può avviare anche a mano dalla scheda **Actions** → *Aggiorna i posti (Italia)* → **Run workflow**.
