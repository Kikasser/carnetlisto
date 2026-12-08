"""Report jurisdiction records separately from globally distinct learning objectives."""
import csv
import json
import sys
from pathlib import Path
from build_portal import MARKETS, PERMITS, LANGS, TABLE

per_permit = "--por-permiso" in sys.argv
writer = csv.writer(sys.stdout)
writer.writerow(['país','jurisdicción','permiso (filtro actual)','oficiales autorizadas','originales verificadas en esta entrega','registros previos pendientes de revalidación','registros publicados por territorio','temas (identificadores)','idiomas del portal','fecha de revisión en esta entrega','estado'])
for market, (code, authority, rows) in MARKETS.items():
    # A row is reviewed when it has an explanation in every portal language (banks/*.json).
    is_reviewed = lambda row: 'why_' + row[0] in TABLE
    dates = [q['reviewed'] for path in sorted((Path(__file__).parent / 'banks' / market).glob('*.json')) for q in json.loads(path.read_text())]
    keys = [row[0] for row in rows]
    assert len(keys) == len(set(keys)), market
    for key,answer,others,vehicle,source,reference in rows:
        assert source.startswith('https://') and key in TABLE
        for lang in LANGS:
            labels = [TABLE.get(value, {}).get(lang, value) for value in [answer, *others]]
            assert len(labels) == len(set(labels)) and TABLE[key][lang].strip()
            if 'why_' + key in TABLE:
                assert TABLE['why_'+key][lang].strip()
    codes = PERMITS.get(market, {'car':'B','moto':'A','truck':'C','bus':'D'})
    groups = codes.items() if per_permit else [(None, ' / '.join(codes.values()))]
    for vehicle, label in groups:
        selected = [row for row in rows if vehicle is None or row[3] == 'all' or vehicle in row[3].split(',')]
        count = len(selected)
        verified = sum(1 for row in selected if is_reviewed(row))
        writer.writerow([code, market, label, 0, verified,
                         count - verified, count, ' '.join(row[0] for row in selected), ' '.join(LANGS),
                         max(dates) if dates else '', 'Práctica parcial'])
