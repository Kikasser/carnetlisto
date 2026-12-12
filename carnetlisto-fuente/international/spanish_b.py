"""Merge the Spanish B bank into the existing Spanish learning engine."""
import csv
import json
from pathlib import Path

SOURCE = Path(__file__).parent / 'permit_banks/es/b.tsv'
BOE = 'https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514'
GUIDES = {
    'catalogo': ('Catálogo oficial de señales · RD 465/2025', 'https://www.boe.es/buscar/doc.php?id=BOE-A-2025-12199'),
    'lluvia': ('DGT · Conducción bajo la lluvia', 'https://www.dgt.es/comunicacion/noticias/todo-lo-que-necesitas-saber-para-circular-bajo-la-lluvia'),
    'sueno': ('DGT · Conducir con sueño o cansancio', 'https://www.dgt.es/muevete-con-seguridad/evita-conductas-de-riesgo/Conducir-con-sueno-o-cansancio'),
}
PREFIX = 'es-b-rgc-'

def extend_spanish_bank(root):
    target = root / 'js/preguntas.js'
    data = json.loads(target.read_text().removeprefix('window.CL_DATA=').strip().removesuffix(';'))
    data['questions'] = [q for q in data['questions'] if not q['id'].startswith(PREFIX)]
    data['blocks'] = [b for b in data['blocks'] if not b['id'].startswith(PREFIX)]
    data['src'] = {key:value for key,value in data['src'].items() if not key.startswith(PREFIX)}
    themes = {}
    ids = set()
    prompts = {q['q'].strip().casefold() for q in data['questions']}
    with SOURCE.open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            key = PREFIX + row['id']
            prompt = row['pregunta'].strip().casefold()
            choices = [row[c] for c in ('correcta','alternativa1','alternativa2')]
            if key in ids or prompt in prompts or len(set(choices)) != 3 or not all(row.values()):
                raise ValueError('Invalid bank row: ' + key)
            ids.add(key)
            prompts.add(prompt)
            theme = row['tema']
            if theme not in themes:
                slug = PREFIX + ('visual' if theme == 'Señalización ilustrada' else theme.split()[0].lower())
                data['blocks'].append(dict(id=slug, cert='pb',name=theme,short=theme,s='ES'))
                themes[theme] = slug
            article = row['articulo']
            if article in GUIDES:
                name, url = GUIDES[article]
                detail = 'Guía de seguridad vial'
            else:
                article = str(int(article))
                name, url = 'Reglamento General de Circulación', BOE+'#a'+article
                detail = 'Art. '+article
            if article == 'catalogo':
                code = row['id'].split('-')
                detail = 'Anexo I · ' + ('R-' + code[1] if code[0] == 'visual' else '-'.join(code[1:3]))
            source_key = PREFIX + article
            data['src'][source_key] = dict(n=name,u=url)
            data['questions'].append(dict(id=key,b=themes[theme],q=row['pregunta'],o=choices,a=0,
                e=row['explicacion'],sk=source_key,sd=detail,s='ES'))
    target.write_text('window.CL_DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';')
    blocks = {b['id'] for b in data['blocks'] if b['cert']=='pb'}
    return sum(q['b'] in blocks for q in data['questions'])
