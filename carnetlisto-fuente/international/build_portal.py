#!/usr/bin/env python3
import hashlib, re, special
import argparse, html, json, shutil, sys
from pathlib import Path
from lxml import html as LH, etree
from data import MARKETS, PERMITS
from spanish_b import extend_spanish_bank
ROOT=Path(__file__).parent
LANGS=['es','en','de','fr','nl','sv','no','da','fi','ja','ru']
NAMES=['Español','English','Deutsch','Français','Nederlands','Svenska','Norsk','Dansk','Suomi','日本語','Русский']
DOMAIN='https://carnetlisto.pages.dev'
SPAIN_LANDING_ROUTES=('/espana/','/simulacro/','/cap-oficial/','/revista/')
TABLE={}
for line in (ROOT/'strings.tsv').read_text().splitlines():
 p=line.split('\t');assert len(p)==len(LANGS)+1,(p[0],len(p));assert p[0] not in TABLE,p[0];TABLE[p[0]]=dict(zip(LANGS,[x.strip() for x in p[1:]]))
def e(x):return html.escape(str(x),quote=True)
def url(l,m=None):return ('/' if l=='es' else '/'+l+'/')+('drive/'+m+'/' if m else '')
def old(l,p):return url("en" if l=="ru" and p not in RU_LEGAL else l)+p
def txt(l,k):return TABLE[k][l] if k in TABLE else str(k)
def alternates(l,m):return ''.join(f'<link rel="alternate" hreflang="{a}" href="{DOMAIN}{url(a,m)}">' for a in LANGS)+f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{url("es",m)}">'
def options(l,m):
 return ''.join(f'<option value="{url(a,m)}"'+(' selected' if a==l else '')+f'>{n}</option>' for a,n in zip(LANGS,NAMES))
def countryopts(l,m):
 return f'<option value="{url(l)}"'+(' selected' if not m else '')+f'>{e(txt(l,"all"))}</option>'+''.join(f'<option value="{url(l,k)}"'+(' selected' if k==m else '')+f'>{e(txt(l,k))}</option>' for k in MARKETS)
def permit_options(l,m):
 codes=PERMITS.get(m,{'car':'B','moto':'A','truck':'C','bus':'D'})
 return ''.join(f'<option value="{v}">{e(txt(l,v))}'+(f' · {e(codes[v])}' if v!='all' else '')+'</option>' for v in ['all',*codes])
def permit_select(l,m):
 return f'<label class="permit-label">{e(txt(l,"license"))}<select id="permit" aria-label="{e(txt(l,"license"))}">{permit_options(l,m)}</select></label>' if m else ''
def header(l,m):
 return f'<a class="screenreader" href="#main">{e(txt(l,"start"))}</a><header class="top"><div class="shell topbar"><a class="brand" href="{url(l)}"><img src="/img/favicon.svg" alt="" width="38" height="38">CarnetListo</a><a class="nav" href="{old(l,"legacy")}">{e(txt(l,"legacy"))}</a><label>{e(txt(l,"country"))}<select data-nav id="jurisdiction" data-region="{e(txt(l,"region"))}">{countryopts(l,m)}</select></label>{permit_select(l,m)}<label>{e(txt(l,"language"))}<select data-nav id="site-language">{options(l,m)}</select></label><button class="theme" id="theme" type="button" aria-label="☀ / ☾">◐</button></div></header>'
def footer(l):
 # Same-page legacy links are kept; legal terminology in source locale dictionaries.
 terms={'es':['Contacto','Privacidad','Cookies','Aviso legal','Términos','Blog','Guías'],'en':['Contact','Privacy','Cookies','Legal notice','Terms','Blog','Guides'],'de':['Kontakt','Datenschutz','Cookies','Impressum','Nutzungsbedingungen','Blog','Ratgeber'],'fr':['Contact','Confidentialité','Cookies','Mentions légales','Conditions','Blog','Guides'],'nl':['Contact','Privacy','Cookies','Juridische informatie','Voorwaarden','Blog','Gidsen'],'sv':['Kontakt','Integritet','Cookies','Juridisk information','Villkor','Blogg','Guider'],'no':['Kontakt','Personvern','Informasjonskapsler','Juridisk informasjon','Vilkår','Blogg','Veiledninger'],'da':['Kontakt','Privatliv','Cookies','Juridisk information','Vilkår','Blog','Guider'],'fi':['Yhteystiedot','Tietosuoja','Evästeet','Oikeudelliset tiedot','Ehdot','Blogi','Oppaat'],'ja':['お問い合わせ','プライバシー','Cookie','法的情報','利用規約','ブログ','ガイド'],'ru':['Контакты','Конфиденциальность','Cookie','Правовая информация','Условия использования','Блог (EN)','Руководства (EN)']}
 return '<footer class="footer"><div class="shell"><strong>CarnetListo</strong>'+''.join(f'<a href="{old(l,p)}">{e(n)}</a>' for n,p in zip(terms[l],['contacto','privacidad','cookies','aviso-legal','terminos','blog','guias']))+'</div></footer>'
def wrap(l,m,main):
 title=txt(l,'title')+(' · '+txt(l,m) if m else '')+' | CarnetListo'
 if l=='es' and not m:
  title='Test de conducir por país y simulacro del permiso B | CarnetListo'
 desc=(txt(l,m)+'. ' if m else '')+txt(l,'subtitle')
 if l=='es' and not m:
  desc='Practica el permiso B de España con señales ilustradas, simulacros de 30 preguntas y explicaciones. Elige país e idioma para estudiar otras normas.'
 return f'<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{DOMAIN}{url(l,m)}">{alternates(l,m)}<meta name="theme-color" content="#14263b"><meta name="google-adsense-account" content="ca-pub-2189538164956745"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{DOMAIN}/img/og.png"><link rel="icon" href="/img/favicon.svg"><link rel="stylesheet" href="/international/portal.css?v=2"><script defer src="/international/portal.js?v=3"></script></head><body>{header(l,m)}<main id="main">{main}</main>{footer(l)}</body></html>'
ARCHIVE=json.loads((ROOT/'revista.json').read_text(encoding='utf-8'))['issues']
ARCHIVE_COUNT=sum(len(i['items']) for i in ARCHIVE)
def write_archive(root):
 template=(ROOT/'revista.html').read_text(encoding='utf-8')
 data=json.dumps(ARCHIVE,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 page=template.replace('@@COUNT@@',str(ARCHIVE_COUNT)).replace('@@ISSUES@@',str(len(ARCHIVE))).replace('@@DATA@@',data)
 folder=root/'revista'
 folder.mkdir(exist_ok=True)
 (folder/'index.html').write_text(page,encoding='utf-8')

def hub(l, count):
 practice = f'''<section class="shell section"><p><a class="button primary" href="/espana/">Todos los permisos de España →</a> <a class="button" href="/cap-oficial/">CAP · 192 modelos oficiales →</a></p><h2>Permiso B · España</h2><p>{count} preguntas para practicar a tu ritmo. Guarda tus resultados en este navegador.</p><div class="grid">
 <a class="country" href="/simulacro/"><strong>Test general tipo DGT →</strong><small>Con cronómetro y corrección al final</small></a>
 <a class="country" href="/test#es-b-rgc-visual"><strong>Señales ilustradas →</strong><small>Identifica la señal y decide cómo actuar</small></a>
 <a class="country" href="/progreso"><strong>Mi progreso →</strong><small>Consulta tus aciertos por tema</small></a>
 </div><h2 style="margin-top:32px">Revista de la DGT</h2><div class="grid">
 <a class="country" href="/revista/"><strong>Tests por fecha →</strong><small>{ARCHIVE_COUNT} preguntas de archivo en {len(ARCHIVE)} ediciones</small></a>
 <a class="country" href="/revista/#motos"><strong>Motos y ciclomotores →</strong><small>Selección de la revista y especial de motos</small></a>
 <a class="country" href="https://sedeweb.dgt.gob.es/WEB_AUTO-9/examen/Instrucciones.xhtml"><strong>Practicar en la DGT ↗</strong><small>Cuestionarios oficiales por permiso</small></a>
 </div></section>''' if l=='es' else ''
 T=lambda k:e(txt(l,k))
 counts=len({(row[0], row[1]) for _, _, rows in MARKETS.values() for row in rows})
 cards=[]
 for m,(code,authority,qs) in MARKETS.items():
  note=T('ca_note') if m=='us-ca' else T('gb_note') if m=='gb' else T('shared')
  cards.append(f'<a class="country" href="{url(l,m)}"><span class="code">{code}</span><strong>{T(m)}</strong><small>{e(authority)}</small><small>{note}</small><span class="go">{len(qs)} {T("questions")} · {T("test")} →</span></a>')
 return f'<section class="hero"><div class="shell"><div class="eyebrow">CARNETLISTO · GLOBAL DRIVE</div><h1>{T("title")}</h1><p>{T("subtitle")}</p><div class="dashboard"><div class="stat"><strong>{len({entry[0] for entry in MARKETS.values()})}</strong><span>{T("country")}</span></div><div class="stat"><strong>{len(LANGS)}</strong><span>{T("language")}</span></div><div class="stat"><strong>{counts}</strong><span>{T("questions")} · {T("rules")}</span></div><div class="stat"><strong>4</strong><span>{T("vehicles")}</span></div></div></div></section>{practice}{special.links(l)}<section class="shell section"><h2>{T("choose")}</h2><div class="grid">{"".join(cards)}</div><p class="notice">{T("coverage")} {T("notice")}</p></section><section class="shell section"><h2>{T("legacy")}</h2><p>{T("legacy_note")}</p><div class="grid"><a class="country" href="{old(l,"permiso-b")}"><strong>🇪🇸 B · DGT</strong></a><a class="country" href="{old(l,"cap")}"><strong>🇪🇺 CAP</strong></a><a class="country" href="{old(l,"cdl")}"><strong>{T("federal")}</strong></a><a class="country" href="{old(l,"rebt")}"><strong>REBT</strong></a></div><p><a href="{old(l,"legacy")}">{T("legacy")} →</a></p></section>'
def quiz_panel(l,data):
 T=lambda k:e(txt(l,k))
 scene='<svg class="question-scene" viewBox="0 0 900 220" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="900" height="220" fill="#273c52"/><circle cx="745" cy="64" r="48" fill="#ffd154" opacity=".65"/><path d="M0 128 130 55 235 118 335 65 440 125 570 50 770 125 900 48V220H0Z" fill="#172e42"/><path d="M350 220 435 100H465L550 220Z" fill="#465667"/><path d="M450 124V144M450 155V185M450 198V220" stroke="#ffd154" stroke-width="4" stroke-dasharray="12 8"/><rect x="618" y="56" width="58" height="58" rx="10" fill="#ffd154" stroke="#fff" stroke-width="2"/><text id="scene-label" x="647" y="91" text-anchor="middle" font-size="23" font-weight="900" fill="#14263b">?</text><text id="scene-country" x="40" y="43" fill="#fff" font-weight="800" font-size="21"></text><text id="scene-car" x="450" y="211" fill="#fff" font-size="38" text-anchor="middle">◇</text></svg>'
 return f'<div class="panel">{scene}<div class="roadprogress"><span id="progress-bar"></span></div><div class="panelbody"><div class="mini">{T("progress")} · <span id="progress-text"></span></div><div id="stage"><div id="question" class="question" tabindex="-1"></div><div id="options" class="options"></div><div id="feedback" class="feedback" aria-live="polite" hidden><strong id="verdict"></strong><p id="answer"></p><p id="explanation"></p><a id="question-source" target="_blank" rel="noopener noreferrer"></a></div><button class="button primary" id="next" type="button" hidden style="margin-top:16px">{T("next")} →</button></div><div id="result" tabindex="-1" hidden><h2>{T("results")}</h2><p id="result-score" class="question"></p><button class="button primary" id="again" type="button">{T("again")}</button></div></div></div><script id="quiz-data" type="application/json">{data}</script>'
def country(l,m,spanish_b_count=None):
 T=lambda k:e(txt(l,k));code,authority,qs=MARKETS[m]
 questions=[]
 for kind,correct,alts,v,src,ref in qs:
  questions.append(dict(kind=kind,explanation=TABLE.get('why_'+kind,{}).get(l,''),prompt=txt(l,kind),correct=txt(l,correct),options=[txt(l,x) for x in [correct]+alts],vehicle=v,source=src,ref=ref))
 assert all(len(q['options'])==len(set(q['options'])) for q in questions)
 data=json.dumps(dict(market=m,questions=questions,t={k:txt(l,k) for k in ['correct','incorrect','answer','source','empty','studied']},code=code),ensure_ascii=False).replace('<','\\u003c')
 note=T('ca_note') if m=='us-ca' else T('gb_note') if m=='gb' else ''
 vehicles=list(PERMITS.get(m,dict.fromkeys(['car','moto','truck','bus'])))
 filters=''.join(f'<button type="button" class="filter" data-filter="{v}" aria-pressed="{str(v=="all").lower()}">{T(v)} · {len([q for q in questions if v=="all" or q["vehicle"]=="all" or v in q["vehicle"].split(",")])}</button>' for v in ['all',*vehicles])
 source_list=''.join(f'<li><a href="{e(s)}" target="_blank" rel="noopener noreferrer">{e(s.split("/")[2])} · {e(ref or authority)}</a></li>' for s,ref in dict.fromkeys((q['source'],q['ref']) for q in questions))
 if m=='ru':source_list+='<li><a href="https://www.mos.ru/upload/content/files/72710e1bb2104dfcb41f93ac3544ab8e/1090-PPRFot23101993_Opravilahdoroj_dvij%28sizmna16072025deistvs01092025po28022029%29.pdf" target="_blank" rel="noopener noreferrer">mos.ru · ПДД РФ (2025)</a></li>'
 modes=''.join(f'<option value="{key}">{T(key)}</option>' for key in ['all','quick','unseen','mistakes'])
 review=''.join(f'<details><summary>{e(q["prompt"])}</summary><p><strong>{T("answer")}: {e(q["correct"])}</strong> {e(q["explanation"])} · <a href="{e(q["source"])}" target="_blank" rel="noopener noreferrer">{T("source")} {e(q["ref"])}</a></p></details>' for q in questions)
 extra= f'<p><a href="{old(l,"cdl")}">{T("federal")} →</a></p>' if m=='us-ca' else f'<p><a href="{old(l,"permiso-b")}">DGT · B →</a> · <a href="{old(l,"cap")}">CAP →</a></p>' if m=='es' else ''
 if (l,m)==('es','es') and spanish_b_count:
  extra=f'<p><a class="button primary" href="/espana/">Todos los permisos de España →</a> <a class="button" href="/cap-oficial/">CAP · 192 modelos oficiales →</a></p><p><a class="button primary" href="/simulacro/">Test general tipo DGT · Elige permiso</a></p><p>Banco de {spanish_b_count} preguntas. El test general da prioridad a las preguntas menos vistas en este navegador.</p><p><a href="/revista/">Archivo de la revista de la DGT</a> · <a href="/revista/#motos">Tests de motos</a></p>'+extra
 return f'<section class="hero"><div class="shell"><div class="eyebrow">{code} · {e(authority)}</div><h1>{T(m)}</h1><p>{T("shared")} {note}</p><div class="dashboard"><div class="stat"><strong>{len(qs)}</strong><span>{T("questions")}</span></div><div class="stat"><strong>{len(vehicles)}</strong><span>{T("vehicles")}</span></div></div></div></section>{special.links(l,m)}<section class="shell section"><div class="crumb"><a href="{url(l)}">← {T("home")}</a></div><h2>{T("license")}</h2>{extra if (l,m)==("es","es") else ""}<label class="practice-permit">{T("license")}<select id="permit-main">{permit_options(l,m)}</select></label><div class="filters">{filters}</div><label class="practice-permit">{T("mode")}<select id="mode">{modes}</select></label><p id="study-count"></p><p class="notice">{T("coverage")} {T("notice")}</p>{quiz_panel(l,data)}{extra if (l,m)!=("es","es") else ""}</section><section class="shell section review"><h2>{T("review")}</h2>{review}</section><section class="shell section"><h2>{T("sources")}</h2><p>{T("check")} · 2026-12-05</p><ul class="sources">{source_list}</ul></section>'
def preserve_legacy(root,l):
 if l=="ru":return
 folder=root if l=='es' else root/l
 legacy=folder/'legacy.html'; index=folder/'index.html'
 if legacy.exists():return
 doc=LH.parse(str(index));rt=doc.getroot()
 for link in rt.xpath('//link[@rel="canonical"]'):link.set('href',DOMAIN+old(l,'legacy'))
 for link in rt.xpath('//link[@rel="alternate"]'):
  ll=link.get('hreflang');link.set('href',DOMAIN+old('es' if ll=='x-default' else ll,'legacy'))
 for op in rt.xpath('//select[@id="site-language"]/option'):
  dst=op.get('value');op.set('value',dst+'legacy')
 robots=etree.Element('meta',name='robots',content='noindex,follow');rt.xpath('//head')[0].append(robots)
 # Legacy pages have their own historic bank; don't pretend it covers every new jurisdiction.
 tip=etree.Element('div',{'class':'wrap','style':'padding:14px 0'});a=etree.SubElement(tip,'a',href=url(l));a.text='← '+txt(l,'title');rt.xpath('//main')[0].insert(0,tip)
 legacy.write_text('<!doctype html>\n'+LH.tostring(rt,encoding='unicode',method='html'))
from russian_legal import RU_LEGAL
def legal_page(title,page,body):
 return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | CarnetListo</title><link rel="canonical" href="{DOMAIN}{old("ru",page)}"><link rel="icon" href="/img/favicon.svg"><link rel="stylesheet" href="/international/portal.css?v=2"><script defer src="/international/portal.js?v=3"></script></head><body>{header("ru",None)}<main id="main" class="shell section"><h1>{e(title)}</h1>{body}</main>{footer("ru")}</body></html>'
def build(root):
 root=Path(root);(root/'international').mkdir(exist_ok=True)
 write_archive(root)
 for section in ("espana","cap-oficial"):shutil.copytree(ROOT/section,root/section,dirs_exist_ok=True)
 special.write(root,DOMAIN,txt,quiz_panel,footer)
 spanish_b_count=extend_spanish_bank(root)
 for filename in ['portal.css','portal.js']:shutil.copyfile(ROOT/filename,root/'international'/filename)
 for l in LANGS:
  preserve_legacy(root,l)
  folder=root if l=='es' else root/l
  folder.mkdir(exist_ok=True)
  (folder/'index.html').write_text(wrap(l,None,hub(l,spanish_b_count)),encoding='utf-8')
  for m in MARKETS:
   dest=folder/'drive'/m;dest.mkdir(parents=True,exist_ok=True);(dest/'index.html').write_text(wrap(l,m,country(l,m,spanish_b_count)),encoding='utf-8')
 for page,(title,body) in RU_LEGAL.items():
  (root/"ru"/(page+".html")).write_text(legal_page(title,page,body),encoding="utf-8")
 import spain
 spain.simulator(root)
 spain.directory(root)
 for page in ['drive/es','moto/a1','moto/a2']:
  target=root/page/'index.html'
  target.write_text(re.sub(r'portal.js\?v=\d+', 'portal.js?v=5', target.read_text()))
 # All old canonical URLs remain, and country-specific canonical pages enter the sitemap.
 sm=etree.parse(str(root/'sitemap.xml'));rootel=sm.getroot();ns='http://www.sitemaps.org/schemas/sitemap/0.9';x='http://www.w3.org/1999/xhtml'
 existing={n.find('{'+ns+'}loc').text:n for n in rootel if n.find('{'+ns+'}loc') is not None}
 for l in LANGS:
  for m in [None]+list(MARKETS):
   loc=DOMAIN+url(l,m)
   n=existing.get(loc)
   if n is None:
    n=etree.SubElement(rootel,'{'+ns+'}url');etree.SubElement(n,'{'+ns+'}loc').text=loc
   for child in list(n):
    if child.tag=='{'+x+'}link':n.remove(child)
   for a in LANGS+['x-default']:etree.SubElement(n,'{'+x+'}link',rel='alternate',hreflang=a,href=DOMAIN+url('es' if a=='x-default' else a,m))
 for page in RU_LEGAL:
  loc=DOMAIN+old('ru',page)
  if loc not in existing:
   n=etree.SubElement(rootel,'{'+ns+'}url');etree.SubElement(n,'{'+ns+'}loc').text=loc
 for path in SPAIN_LANDING_ROUTES:
  loc=DOMAIN+path
  if loc not in existing:
   n=etree.SubElement(rootel,'{'+ns+'}url');etree.SubElement(n,'{'+ns+'}loc').text=loc
   existing[loc]=n
 sm.write(str(root/'sitemap.xml'),encoding='utf-8',xml_declaration=True,pretty_print=True)
 # Old service worker should not retain the previous home for offline users.
 sw=root/'sw.js'
 revision=hashlib.sha256(b''.join((root/'js'/name).read_bytes() for name in ['preguntas.js','engine.js','app.js'])).hexdigest()[:12]
 sw.write_text(re.sub(r'const V="[^"]+";', f'const V="global-bank-{revision}";', sw.read_text(), count=1))
 print(f'Global portal: {len(LANGS)} languages, {len(MARKETS)} jurisdictions, {sum(len(v[2]) for v in MARKETS.values())} new questions, {len(LANGS)*len(MARKETS)} country pages')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();build(a.root)
