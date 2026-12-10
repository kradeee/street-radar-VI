#!/usr/bin/env python3
"""Street Radar - prepara i posti per l'app.

Legge un file OpenStreetMap (.osm.pbf o .osm) già filtrato sulle categorie che servono
e scrive un file JSON per ogni "cella" di 0,25 gradi (circa 28 x 20 km), più un indice.

Ogni riga: [lon, lat, categoria, nome, marca, orari, indirizzo, id]
categorie: 0 tabacchi, 1 banca, 2 bancomat, 3 distributore, 4 ricarica elettrica, 5 fast food

Uso: python tools/build_dati.py posti.osm.pbf dati
"""
import collections
import datetime
import json
import math
import os
import shutil
import sys

import osmium

CELL = 0.25
CATS = [('shop', 'tobacco'), ('amenity', 'bank'), ('amenity', 'atm'),
        ('amenity', 'fuel'), ('amenity', 'charging_station'), ('amenity', 'fast_food')]


def categoria(tags):
    for i, (k, v) in enumerate(CATS):
        if tags.get(k) == v:
            return i
    return None


class Posti(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.celle = collections.defaultdict(list)
        self.totale = 0

    def aggiungi(self, tipo, oid, lon, lat, tags):
        c = categoria(tags)
        if c is None:
            return
        via = ' '.join(x for x in (tags.get('addr:street', ''), tags.get('addr:housenumber', '')) if x)
        citta = tags.get('addr:city', '')
        indirizzo = via + (', ' if via and citta else '') + citta
        marca = tags.get('brand', '') or tags.get('operator', '')
        riga = [round(lon, 5), round(lat, 5), c, tags.get('name', ''), marca,
                tags.get('opening_hours', ''), indirizzo, tipo + str(oid)]
        chiave = f'{math.floor(lat / CELL)}_{math.floor(lon / CELL)}'
        self.celle[chiave].append(riga)
        self.totale += 1

    def node(self, n):
        if len(n.tags) and n.location.valid():
            self.aggiungi('n', n.id, n.location.lon, n.location.lat, n.tags)

    def way(self, w):
        if not len(w.tags) or categoria(w.tags) is None:
            return
        punti = [(nd.lon, nd.lat) for nd in w.nodes if nd.location.valid()]
        if not punti:
            return
        if len(punti) > 1 and punti[0] == punti[-1]:
            punti = punti[:-1]  # anello chiuso: non conto due volte il primo punto
        lon = sum(p[0] for p in punti) / len(punti)
        lat = sum(p[1] for p in punti) / len(punti)
        self.aggiungi('w', w.id, lon, lat, w.tags)


def main():
    sorgente, uscita = sys.argv[1], sys.argv[2]
    h = Posti()
    h.apply_file(sorgente, locations=True)
    cartella = os.path.join(uscita, 'celle')
    shutil.rmtree(cartella, ignore_errors=True)
    os.makedirs(cartella)
    for chiave, righe in h.celle.items():
        righe.sort(key=lambda r: (r[2], r[7]))  # ordine stabile: niente modifiche inutili tra una settimana e l'altra
        with open(os.path.join(cartella, chiave + '.json'), 'w', encoding='utf-8') as f:
            json.dump(righe, f, ensure_ascii=False, separators=(',', ':'))
    indice = {
        'generato': datetime.date.today().isoformat(),
        'fonte': 'OpenStreetMap (Geofabrik, Italia) - ODbL',
        'cella': CELL,
        'totale': h.totale,
        'celle': {k: len(v) for k, v in sorted(h.celle.items())},
    }
    with open(os.path.join(uscita, 'indice.json'), 'w', encoding='utf-8') as f:
        json.dump(indice, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{h.totale} posti in {len(h.celle)} celle')


if __name__ == '__main__':
    main()
