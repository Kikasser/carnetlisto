"""Generate focused practice banks. IDs stay stable across translations."""
from pathlib import Path
import json
from html import escape

BASE=Path(__file__).parent/'permit_banks'
DMV='https://www.dmv.ca.gov/portal/handbook/california-driver-handbook/'
SOURCES={
 '4':('Reglamento General de Conductores · art. 4','https://www.boe.es/buscar/act.php?id=BOE-A-2009-9481#a4'),
 '5':('Reglamento General de Conductores · art. 5','https://www.boe.es/buscar/act.php?id=BOE-A-2009-9481#a5'),
 '12':('Reglamento General de Circulación · art. 12','https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514#a12'),
 'D':('DGT · En moto','https://www.dgt.es/muevete-con-seguridad/viaja-seguro/en-moto/'),
 '6':('California DMV · § 6',DMV+'navigating-the-roads/'),
 '7':('California DMV · § 7',DMV+'laws-and-rules-of-the-road/'),
 '8':('California DMV · § 8',DMV+'safe-driving/')}
ROUTES={'a1':'/moto/a1/','a2':'/moto/a2/','ca':'/california/clase-c/','en':'/en/california/class-c/'}
TITLES={'a1':'Permiso A1','a2':'Permiso A2','ca':'California · Clase C','en':'California · Class C'}

def questions(bank):
    moto=bank in ('a1','a2')
    file=BASE/('es/moto.psv' if moto else 'us-ca/class-c.psv')
    questions=[]
    for line in file.read_text(encoding='utf-8').splitlines():
        key,source,*fields=line.split('|')
        if len(fields)!=(5 if moto else 10) or not all(fields):
            raise ValueError(key)
        if moto and key.split('-')[0] not in (bank,'both'):
            continue
        prompt,right,b,c,explanation=fields[5:] if bank=='en' else fields[:5]
        if len({right,b,c})!=3:raise ValueError(key)
        ref,url=SOURCES[source]
        questions.append(dict(kind=key,vehicle='all',prompt=prompt,correct=right,options=[right,b,c],
                              explanation=explanation,ref=ref,source=url))
    for k in ('kind','prompt'):
        if len({q[k] for q in questions})!=len(questions) or not questions:raise ValueError(bank)
    return questions

def links(lang,market=None):
    if lang not in ('es','en') or market not in (None,'es','us-ca'):return ''
    banks=['en'] if lang=='en' else ['a1','a2','ca']
    if market=='es':banks=['a1','a2'] if lang=='es' else []
    if market=='us-ca' and lang=='es':banks=['ca']
    if not banks:return ''
    labels={'a1':'Moto · España','a2':'Moto · España','ca':'Coche · EE. UU.','en':'Car · United States'}
    items=''.join(f'<a class="country" href="{ROUTES[b]}"><strong>{TITLES[b]} →</strong><small>{labels[b]} · {len(questions(b))} {"questions" if lang=="en" else "preguntas"}</small></a>' for b in banks)
    title='Practice by license' if lang=='en' else 'Practica por permiso'
    return f'<section class="shell section"><h2>{title}</h2><div class="grid">{items}</div></section>'

def write(root,domain,txt,panel,footer):
    for bank,path in ROUTES.items():
        english=bank=='en'
        moto=bank in ('a1','a2')
        lang='en' if english else 'es'
        title=TITLES[bank]
        rows=questions(bank)
        data=json.dumps(dict(market='es-'+bank if moto else 'california-c',code='ES' if moto else 'CA',
            questions=rows,t={k:txt(lang,k) for k in ['correct','incorrect','answer','source','empty','studied']}),
            ensure_ascii=False).replace('<',r'\u003c')
        partner={'en':'ca','ca':'en','a1':'a2','a2':'a1'}[bank]
        switch=TITLES[partner] if moto else ('Español' if english else 'English')
        home='/en/' if english else '/'
        exam='https://sedeweb.dgt.gob.es/WEB_AUTO-9/examen/Instrucciones.xhtml' if moto else 'https://www.dmv.ca.gov/portal/driver-education-and-safety/educational-materials/sample-driver-license-dl-knowledge-tests/'
        official='DMV sample tests' if english else ('Tests de la DGT' if moto else 'Tests del DMV')
        note=('Original practice questions based on the California Driver’s Handbook. Not an official exam.' if english else
              'Preguntas propias de práctica basadas en el BOE y la DGT. Ambos permisos comparten los casos de seguridad vial.' if moto else
              'Preguntas propias de práctica basadas en el manual del DMV de California. Las distancias se expresan en unidades de EE. UU.')
        modes=''.join(f'<option value="{k}">{escape(txt(lang,k))}</option>' for k in ['all','quick','unseen','mistakes'])
        folder=root/path.strip('/')
        folder.mkdir(parents=True,exist_ok=True)
        page=f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Test | CarnetListo</title><link rel="canonical" href="{domain}{path}"><meta name="description" content="{note}">
<link rel="stylesheet" href="/international/portal.css?v=3"><link rel="icon" href="/img/favicon.svg">
<script defer src="/international/portal.js?v=3"></script>
<style>.shell{{max-width:920px}}.hero{{padding:26px 0}}.hero h1{{font-size:clamp(2rem,5vw,3rem)}}.hero p{{margin:0}}.options{{grid-template-columns:1fr}}.question-scene{{max-height:130px}}.practice-permit{{margin:0}}.setup{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:16px}}.practice-permit select{{max-width:80vw}}</style></head>
<body><header class="top"><div class="shell topbar"><a class="brand" href="{home}"><img src="/img/favicon.svg" alt="">CarnetListo</a>
<a class="button" href="{ROUTES[partner]}">{switch}</a><button type="button" class="button" id="theme">{'Theme' if english else 'Tema'}</button></div></header>
<main><div class="hero"><div class="shell"><div class="eyebrow">{len(rows)} {txt(lang,'questions')}</div><h1>{title}</h1><p>{note}</p></div></div>
<section class="shell section"><div class="setup"><label class="practice-permit">{txt(lang,'mode')}<select id="mode">{modes}</select></label><span id="study-count"></span></div>
{panel(lang,data)}
<p><a href="{exam}" target="_blank" rel="noopener">{official} ↗</a></p></section></main>{footer(lang)}</body></html>"""
        (folder/'index.html').write_text(page,encoding='utf-8')
