"""Report jurisdiction records separately from globally distinct learning objectives."""
import csv
import sys
from build_portal import MARKETS, PERMITS, LANGS, TABLE

per_permit = "--por-permiso" in sys.argv
writer = csv.writer(sys.stdout)
writer.writerow(['país','jurisdicción','permiso (filtro actual)','oficiales autorizadas','originales verificadas en esta entrega','registros previos pendientes de revalidación','registros publicados por territorio','temas (identificadores)','idiomas del portal','fecha de revisión en esta entrega','estado'])
for market, (code, authority, rows) in MARKETS.items():
    reviewed = market in {'us-ny','ca-on'}
    keys = [row[0] for row in rows]
    assert len(keys) == len(set(keys)), market
    for key,answer,others,vehicle,source,reference in rows:
        assert source.startswith('https://') and key in TABLE
        for lang in LANGS:
            labels = [TABLE.get(value, {}).get(lang, value) for value in [answer, *others]]
            assert len(labels) == len(set(labels)) and TABLE[key][lang].strip()
            if reviewed:
                assert TABLE['why_'+key][lang].strip()
    codes = PERMITS.get(market, {'car':'B','moto':'A','truck':'C','bus':'D'})
    groups = codes.items() if per_permit else [(None, ' / '.join(codes.values()))]
    for vehicle, label in groups:
        selected = [row for row in rows if vehicle is None or row[3] == 'all' or vehicle in row[3].split(',')]
        count = len(selected)
        writer.writerow([code, market, label, 0, count if reviewed else 0,
                         0 if reviewed else count, count, ' '.join(row[0] for row in selected), ' '.join(LANGS),
                         '2026-12-05' if reviewed else '', 'Práctica parcial'])
