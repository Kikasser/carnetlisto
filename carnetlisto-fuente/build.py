#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera el sitio estático de CarnetListo.

Uso:
  python3 build.py --mode prod --domain https://tu-dominio.es --out ../carnetlisto
  python3 build.py --mode preview --out /ruta/preview

prod     -> URLs sin extensión (/cap), canonical, sitemap, service worker, manifest. Para Cloudflare Pages.
preview  -> enlaces relativos con .html, marcadores de anuncio visibles, sin service worker.
"""
import argparse, hashlib, html, json, os, random, shutil, datetime
import re
from preguntas import BLOCKS, Q, VERIFIED
from guias import GUIDES, BY_SLUG
from catalogo import COUNTRIES, SCOPE_OF_SRC, SCOPE_LABEL, CERT_INFO
from blog import ARTICLES

ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["prod", "preview"], default="prod")
ap.add_argument("--domain", default="https://tu-dominio.es")
ap.add_argument("--out", required=True)
ap.add_argument("--ads-client", default="", help="ca-pub-XXXXXXXXXXXXXXXX (opcional; también se puede editar config/ads-config.js)")
ap.add_argument("--titular", default="", help="Nombre o razón social para las páginas legales")
ap.add_argument("--nif", default="", help="NIF/CIF del titular")
ap.add_argument("--domicilio", default="", help="Domicilio del titular")
ap.add_argument("--email", default="franvidalmartinezz@gmail.com", help="Email de contacto")
args = ap.parse_args()
OWNER = {"NOMBRE O RAZÓN SOCIAL": args.titular, "NIF/CIF": args.nif, "DOMICILIO": args.domicilio, "EMAIL DE CONTACTO": args.email}
PROD = args.mode == "prod"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(args.out)
DOMAIN = args.domain.rstrip("/")
TODAY = datetime.date.today().isoformat()

e = html.escape
SRC = {
    "561": ("Reglamento (CE) 561/2006", "https://europa.eu/youreurope/business/human-resources/transport-sector-workers/road-transportation-workers/index_es.htm"),
    "165": ("Reglamento (UE) 165/2014", "https://boe.es/doue/2014/060/L00001-00033.pdf"),
    "284": ("Real Decreto 284/2021", "https://boe.es/boe/dias/2021/04/24/pdfs/BOE-A-2021-6624.pdf"),
    "hos": ("FMCSA: horas de servicio (49 CFR Parte 395)", "https://www.fmcsa.dot.gov/sites/fmcsa.dot.gov/files/2022-04/FMCSA-HOS-395-DRIVERS-GUIDE-TO-HOS(2022-04-28)_0.pdf"),
    "rd970": ("Real Decreto 970/2020 (velocidad en vías urbanas)", "https://boe.es/boe/dias/2020/11/11/pdfs/BOE-A-2020-13969.pdf"),
    "dgtvel": ("DGT: velocidad a la que debe circular (revista DGT)", "https://revista.dgt.es/es/sabia-que/normas/2018/0103velocidad-a-la-que-debe-circular.shtml"),
    "alc": ("DGT: alcohol y drogas, argumentario (dic. 2023)", "https://www.dgt.es/export/sites/web-DGT/.galleries/downloads/conoce-el-estado-del-trafico/vigilancia-y-control/campanas/2023_12-CCyV-Alcohol-y-Drogas-Argumentario.pdf"),
    "pxp": ("DGT: cómo funciona el permiso por puntos", "https://www.dgt.es/nuestros-servicios/permisos-de-conducir/tus-puntos-y-tus-permisos/como-funciona-el-permiso-por-puntos/"),
    "v16": ("DGT: baliza V-16 conectada (nota de prensa)", "https://www.dgt.es/export/sites/web-DGT/.galleries/downloads/nota_prensa/2025/20251125.pdf"),
    "dgtint": ("Revista DGT: intersecciones sin prioridad", "https://revista.dgt.es/es/formacion-educacion/conducir-mejor/2018/0703Intersecciones-sin-prioridad.shtml"),
    "dgtglor": ("DGT: glorietas, cómo circular de forma segura", "https://www.dgt.es/comunicacion/noticias/glorietas-como-circular-de-forma-segura/"),
    "dgtsen": ("Revista DGT: señales circunstanciales y orden de prevalencia", "https://revista.dgt.es/es/reportajes/2022/12DICIEMBRE/1214-Senales-circunstanciales.shtml"),
    "man1": ("DGT: Manual I, normas y señales reguladoras de la circulación (2024)", "https://sede.dgt.gob.es/.galleries/permisos-de-conducir/certificacion-aptitud-profesores-formacion-vial/2024/Manual-I-Normas-y-Senales-2024.pdf"),
    "dgtmul": ("DGT: tipos de infracciones y sanciones", "https://www.dgt.es/nuestros-servicios/multas-y-sanciones/conoce-los-tipos-de-infracciones-y-sanciones/"),
    "itv": ("Revista DGT: dudas sobre la ITV (RD 920/2017)", "https://revista.dgt.es/es/motor/noticias/2019/04ABRIL/0411-DudasITV.shtml"),
    "rebt": ("REBT (Real Decreto 842/2002)", "https://boe.es/buscar/pdf/2002/BOE-A-2002-18099-consolidado.pdf"),
}
CERTS = {"cap": {"name": "CAP de conductores", "short": "CAP"}, "rebt": {"name": "REBT de baja tensión", "short": "REBT"},
         "cdl": {"name": "CDL de conductores de carga (EE. UU.)", "short": "CDL"},
         "pb": {"name": "Permiso B: normas de circulación", "short": "Permiso B"}}
# Pictogramas propios (trazo), uno por carnet: camión, cuadro eléctrico, escudo con registro de horas y coche.
ICONS = {
    "cap": '<rect x="4" y="11" width="24" height="21" rx="2"/><path d="M28 18h8.5l6.5 8v6H28z"/><circle cx="13" cy="35" r="4.5" fill="currentColor" stroke="none"/><circle cx="36" cy="35" r="4.5" fill="currentColor" stroke="none"/>',
    "rebt": '<rect x="9" y="5" width="30" height="38" rx="4"/><path d="M27 11 17 26h7l-3 11 10-15h-7z" fill="currentColor" stroke="none"/>',
    "cdl": '<path d="M24 5c6 3.5 12 4.5 17 4.5V23c0 10-7 17-17 21C14 40 7 33 7 23V9.5C12 9.5 18 8.5 24 5z"/><path d="M15 31h5v-9h9v9h5"/>',
    "pb": '<rect x="5" y="27" width="38" height="12" rx="3"/><path d="M10 27l4-10c.8-2 2-2.5 4-2.5h12c2 0 3.2.5 4 2.5l4 10"/><circle cx="14" cy="39" r="4.5" fill="currentColor" stroke="none"/><circle cx="34" cy="39" r="4.5" fill="currentColor" stroke="none"/>',
}
def ico(k):
    return '<span class="ico" aria-hidden="true"><svg viewBox="0 0 48 48" focusable="false">%s</svg></span>' % ICONS[k]
CHEAD_RE = re.compile(r'(<div class="cert (cap|rebt|cdl|pb)"[^>]*>)<div><h2>(.*?)</h2>')
CERT_PAGE = {"pb": "permiso-b"}  # el carnet "pb" vive en /permiso-b
PAGE_CERT = {v: k for k, v in CERT_PAGE.items()}
CP = lambda c: CERT_PAGE.get(c, c)
NQ = len(Q)

# ------------------------------------------------------------------ datos
questions = []
counters = {}
for (b, text, ok, bad, exp, sk, sd) in Q:
    counters[b] = counters.get(b, 0) + 1
    qid = "%s-%02d" % (b, counters[b])
    opts = [ok] + list(bad)
    random.Random(qid).shuffle(opts)
    questions.append(dict(id=qid, b=b, q=text, o=opts, a=opts.index(ok), e=exp, sk=sk, sd=sd, s=SCOPE_OF_SRC[sk]))
QB = {}
for q in questions:
    QB.setdefault(q["b"], []).append(q)
BSCOPE = {}
for b in BLOCKS:
    sc = {q["s"] for q in QB[b["id"]]}
    assert len(sc) == 1, "bloque con preguntas de ámbitos mezclados: " + b["id"]
    BSCOPE[b["id"]] = sc.pop()
NUE = len([q for q in questions if q["s"] == "UE"])
NUS = len([q for q in questions if q["s"] == "US"])
data = dict(verified=VERIFIED, certs={k: {"name": v["name"], "short": v["short"], "desc": CERT_INFO[k]["desc"], "by": CERT_INFO[k]["by_country"], "ico": ICONS[k]} for k, v in CERTS.items()},
            countries=[dict({k: c[k] for k in ("code", "badge", "name", "live", "scopes")}, lics=c.get("lics", [])) for c in COUNTRIES], scopeLabel=SCOPE_LABEL,
            blocks=[dict({k: b[k] for k in ("id", "cert", "name", "short")}, s=BSCOPE[b["id"]]) for b in BLOCKS],
            src={k: {"n": v[0], "u": v[1]} for k, v in SRC.items()}, questions=questions)

# ------------------------------------------------------------------ ayudas
def U(name):
    if name == "index":
        return "/" if PROD else "index.html"
    return "/" + name if PROD else name + ".html"

def TEST(h=""):
    return U("test") + ("#" + h if h else "")

def PH(t):
    if OWNER.get(t):
        return ('<a href="mailto:%s">%s</a>' % (e(OWNER[t]), e(OWNER[t]))) if t == "EMAIL DE CONTACTO" else e(OWNER[t])
    return '<span class="ph-field">[%s]</span>' % e(t)

DICT = {}
def asset_ver():
    h = hashlib.sha1()
    for root, _, files in sorted(os.walk(os.path.join(HERE, "static"))):
        for f in sorted(files):
            h.update(open(os.path.join(root, f), "rb").read())
    h.update(json.dumps(data, sort_keys=True).encode())
    return h.hexdigest()[:8]
VER = asset_ver()

def A(path):
    return ("/" if PROD else "") + path

def AV(path):
    return A(path) + "?v=" + VER

ICON = '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#FFD154"/><path d="M27 9h10L57 55H7Z" fill="#14263B"/><path d="M32 14v7m0 6v8m0 7v9" stroke="#FFD154" stroke-width="3.5" stroke-linecap="round"/><path d="M25 11 11 51M39 11l14 40" stroke="#FFF" stroke-width="1.2" stroke-linecap="round"/></svg>'
MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg>'
MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'

NAV = [("cap", "CAP"), ("rebt", "REBT"), ("cdl", "CDL"), ("permiso-b", "Permiso B"), ("guias", "Guías"), ("blog", "Blog"), ("calculadora-pausas", "Pausas"), ("progreso", "Mi disco")]
PAGES = {}  # nombre -> html

def page(name, title, desc, body, scripts=("app",), noindex=False, current=None, full_title=None, ld=None, scope=None):
    body = CHEAD_RE.sub(lambda m: '%s<header class="chead">%s<h2>%s</h2></header><div>' % (m.group(1), ico(m.group(2)), m.group(3)), body)
    ttl = full_title or ("%s | CarnetListo" % title)
    canon = "" if (not PROD or name == "404") else '<link rel="canonical" href="%s%s">' % (DOMAIN, "/" if name == "index" else "/" + name)
    pwa = ('<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">' if PROD else "")
    og_img = ('<meta property="og:image" content="%s/img/og.png"><meta name="twitter:card" content="summary_large_image">' % DOMAIN if PROD else "")
    ld_html = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (ld or []))
    nav = "".join('<a href="%s"%s%s>%s</a>' % (U(n), ' aria-current="page"' if n == current else "",  ' data-cert="%s"' % PAGE_CERT.get(n, n) if PAGE_CERT.get(n, n) in CERTS else "", t) for n, t in NAV)
    foot_cols = (
        '<div><h3>Practicar</h3><ul><li><a href="%s">Test del CAP</a></li><li><a href="%s">Test del REBT</a></li><li><a href="%s">Test del CDL (EE. UU.)</a></li><li><a href="%s">Test del permiso B</a></li><li><a href="%s">Calculadora de pausas</a></li><li><a href="%s">Mi disco de dominio</a></li><li><a href="%s">Mis perfiles</a></li></ul></div>'
        '<div><h3>Recursos</h3><ul><li><a href="/blog">Blog</a></li><li><a href="/sobre-nosotros">Sobre nosotros</a></li><li><a href="%s">Guías ilustradas</a></li><li><a href="%s">Normativa y fuentes</a></li><li><a href="%s">Convocatorias</a></li><li><a href="%s">Qué cubrimos en cada país</a></li><li><a href="%s">Cómo hacemos las preguntas</a></li></ul></div>'
        '<div><h3>Legal</h3><ul><li><a href="/terminos">Términos de uso</a></li><li><a href="/descargo">Descargo de responsabilidad</a></li><li><a href="%s">Aviso legal</a></li><li><a href="%s">Privacidad</a></li><li><a href="%s">Cookies</a></li><li><a href="%s">Contacto</a></li><li><button class="linkbtn" id="ad-prefs" hidden>Preferencias de publicidad</button></li></ul></div>'
    ) % (U("cap"), U("rebt"), U("cdl"), U("permiso-b"), U("calculadora-pausas"), U("progreso"), U("perfil"), U("guias"), U("normativa"), U("convocatorias"), U("paises"), U("metodologia"),
         U("aviso-legal"), U("privacidad"), U("cookies"), U("contacto"))
    js = ('<script src="%s"></script><script src="%s"></script><script src="%s"></script>' % (AV("config/config.js"), AV("config/ads-config.js"), AV("js/preguntas.js")))
    js += "".join('<script src="%s"></script>' % AV("js/%s.js" % s) for s in scripts)
    return """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>%(ttl)s</title>
<meta name="description" content="%(desc)s">
%(robots)s%(canon)s
<meta name="theme-color" content="#FFC400">
<meta name="google-adsense-account" content="ca-pub-2189538164956745">
<meta property="og:type" content="website"><meta property="og:site_name" content="CarnetListo"><meta property="og:locale" content="es_ES">
<meta property="og:title" content="%(ttl)s"><meta property="og:description" content="%(desc)s">%(og)s
<link rel="icon" href="%(fav)s" type="image/svg+xml">%(pwa)s
<script>try{var t=localStorage.getItem("cl_theme");if(t)document.documentElement.dataset.theme=t}catch(e){}</script>
<link rel="preload" href="%(f1)s" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="%(css)s">
%(ld)s</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
<header class="site-head"><div class="wrap head-in">
<a class="brand" href="%(home)s" aria-label="CarnetListo, inicio">%(icon)s<span>CarnetListo</span></a>
<nav class="nav" id="nav" aria-label="Principal">%(nav)s</nav>
<button class="iconbtn" id="theme-btn" aria-label="Cambiar entre tema claro y oscuro" title="Tema claro u oscuro">%(moon)s</button>
<button class="iconbtn" id="menu-btn" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav">%(menu)s</button>
</div></header>
<main id="main"%(mattr)s>
%(body)s
</main>
<footer class="foot"><div class="wrap">
<div class="foot-grid"><div><a class="brand" href="%(home)s">%(icon)s<span>CarnetListo</span></a><p class="small" style="margin-top:12px">Tests de certificaciones profesionales con la norma delante. %(nq)s preguntas originales, cada una con su fuente.</p></div>%(cols)s</div>
<p class="fine">CarnetListo es un proyecto independiente: no está vinculado a la DGT, al Ministerio de Transportes ni a ningún organismo examinador. Las preguntas son de redacción propia y no son preguntas oficiales de examen. Practicar aquí no garantiza aprobar.</p>
</div></footer>
%(js)s
</body>
</html>
""" % dict(ttl=e(ttl), desc=e(desc), robots='<meta name="robots" content="noindex,follow">\n' if noindex else "", canon=canon,
           fav=A("img/favicon.svg"), pwa=pwa, f1=A("fonts/cl-display.woff"), css=AV("css/style.css"), home=U("index"), icon=ICON,
           nav=nav, moon=MOON, menu=MENU, body=body, mattr=(' data-scope="%s"' % scope if scope else ""), nq=NQ, cols=foot_cols, js=js, og=og_img, ld=ld_html)

def ad(slot):
    return '<div class="wrap"><div class="ad" data-slot="%s"></div></div>' % slot

def badge(sc):
    return '<span class="scope %s">%s</span>' % (sc.lower(), SCOPE_LABEL[sc])

def block_rows(cert):
    out = '<ul class="rows">'
    for b in BLOCKS:
        if b["cert"] != cert:
            continue
        out += ('<li data-scope="%s"><a href="%s" data-block="%s"><strong>%s %s</strong><span class="go">Practicar</span><span class="n">%d preguntas</span><span class="bar"></span></a></li>'
                % (BSCOPE[b["id"]], U(b["id"]), b["id"], e(b["name"]), badge(BSCOPE[b["id"]]), len(QB[b["id"]])))
    return out + "</ul>"

def srcline(q):
    n, u = SRC[q["sk"]]
    return '<a href="%s" rel="noopener" target="_blank">%s</a>, %s' % (u, e(n), e(q["sd"]))


def fill(h):
    h = re.sub(r"\[\[u:([\w-]+)\]\]", lambda m: U(m.group(1)), h)
    return re.sub(r"\[\[t:([\w-]+)\]\]", lambda m: TEST(m.group(1)), h)

def url_of(name):
    return DOMAIN + ("/" if name == "index" else "/" + name)

def bc(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": url_of(u)} for i, (n, u) in enumerate(items)]}

GUIDE_OF = {g["test"]: g for g in GUIDES}
GSCOPE = {g["slug"]: BSCOPE[g["test"]] for g in GUIDES}

def guide_rows(guides):
    return '<ul class="rows guides">' + "".join(
        '<li data-scope="%s"><a href="%s"><strong>%s %s</strong><span class="go">Leer</span><span class="n">%s</span></a></li>' % (GSCOPE[g["slug"]], U(g["slug"]), e(g["h1"]), badge(GSCOPE[g["slug"]]), e(g["lead"])) for g in guides) + "</ul>"

def guide_section(cert):
    gs = [g for g in GUIDES if g["cert"] == cert]
    return '<section class="band tight"><div class="wrap"><h2>Guías ilustradas del %s</h2>%s</div></section>' % (CERTS[cert]["short"], guide_rows(gs))

FAQ_HOME = [
    ("¿Son las preguntas oficiales del examen?", "No. Son preguntas de redacción propia, basadas en la normativa. Los exámenes oficiales los convocan y corrigen las administraciones competentes.", None),
    ("¿Cuántas preguntas hay?", "Ahora mismo %d, repartidas en %d bloques. Es un banco inicial que seguimos ampliando y revisando. Verás el número exacto en cada bloque." % (NQ, len(BLOCKS)), None),
    ("¿Se guarda mi progreso?", "Sí, pero solo en tu navegador. No hay cuentas ni recibimos tus respuestas. Puedes crear varios perfiles, uno por persona o por carnet, y pasar tu progreso a otro dispositivo con una copia descargable. Si borras los datos del navegador sin copia, empiezas de cero.", None),
    ("¿Hay tests del carnet de conducir (permiso B, A…)?", "Hay un primer test de normas de circulación del permiso B en España (velocidad, prioridad y glorietas, señales, alcohol, puntos, multas, ITV y baliza V-16), que no es el examen teórico completo. Del resto de permisos todavía no hay tests, salvo el CAP, que se apoya en los permisos C y D. Elige tu permiso en el selector y pídenos el test que te falte.", None),
    ("¿Sirve si no estoy en España?", "Depende del tema. Los tiempos de conducción, los descansos y el tacógrafo son normas de la UE y sirven en cualquier país de la Unión. La formación del CAP y el REBT son normas españolas. Para Estados Unidos hay tests de horas de servicio de conductores de carga, en español. Para otros países todavía no hay tests.",
     'Depende del tema. Los tiempos de conducción, los descansos y el tacógrafo son normas de la UE y sirven en cualquier país de la Unión. La formación del CAP y el REBT son normas españolas. Para Estados Unidos hay tests de horas de servicio de conductores de carga, en español. Para otros países todavía no hay tests: <a href="%s">mira qué cubrimos en cada país</a>.' % U("paises")),
    ("¿Cómo funciona el repaso inteligente?", "Cada acierto sube la pregunta una caja y tarda más en volver a salir. Un fallo la devuelve a la primera. Así dedicas el tiempo a lo que todavía no dominas.", None),
    ("He encontrado un error. ¿Qué hago?", "Pulsa «Avisar de un error» bajo la pregunta o escríbenos desde la página de contacto, con la pregunta y la norma que contradice. Lo revisamos y, si procede, lo corregimos.",
     'Pulsa «Avisar de un error» bajo la pregunta o escríbenos desde <a href="%s">contacto</a>, con la pregunta y la norma que contradice. Lo revisamos y, si procede, lo corregimos.' % U("contacto")),
    ("¿Sirve para aprobar?", "Sirve para practicar. No sustituye al curso ni al temario oficial, y aprobar no está garantizado.", None),
]
FAQ_HTML = "".join("<details><summary>%s</summary><p>%s</p></details>" % (e(q), h or e(a)) for q, a, h in FAQ_HOME)
FAQ_LD = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, h in FAQ_HOME]}

# ------------------------------------------------------------------ portada
demo_q = QB["cap-conduccion"][0]
sample = demo_q
sample_html = ('<div class="sample"><p class="qt">%s</p>' % e(sample["q"]) +
               "".join('<div class="a%s">%s</div>' % (" ok" if i == sample["a"] else "", e(o)) for i, o in enumerate(sample["o"])) +
               '<p class="why"><strong>Correcto.</strong> %s</p><p class="cite">%s · comprobado %s</p></div>' % (e(sample["e"]), srcline(sample), e(VERIFIED)))

index_body = """
<section class="hero"><div class="wrap hero-grid">
<div>
<h1>Practica el test con la norma delante</h1>
<p class="lead">Tests del CAP de conductores, del REBT, del CDL de EE. UU. y del permiso B. Cada pregunta explica la respuesta y cita el artículo del que sale, con la fecha en que lo comprobamos.</p>
<div class="btns" id="hero-btns"><a class="btn" href="%(cap)s">Test del CAP</a><a class="btn ghost" href="%(rebt)s">Test del REBT</a><a class="btn ghost" href="%(cdl)s">Test del CDL (EE. UU.)</a><a class="btn ghost" href="%(pb)s">Test del permiso B</a></div>
<div id="start-root"></div>
<p class="small" style="margin-top:18px">%(nq)s preguntas originales por ahora, en %(nb)d bloques. Es un banco inicial en ampliación.</p>
<p class="small chip" id="streak-chip" hidden></p>
</div>
<div class="hero-dial"><div id="dial-hero"></div><ul class="legend" id="legend-hero"></ul>
<div class="key" aria-label="Cómo leer el disco"><span><i style="height:8px"></i>sin hacer</span><span><i style="height:13px"></i>en repaso</span><span><i style="height:18px"></i>dominada</span><span><i style="height:18px;background:var(--bad)"></i>fallada</span></div></div>
</div></section>
<div class="road" aria-hidden="true"></div>

<section class="band tight"><div class="wrap"><div class="demo">
<div><h2>Prueba una pregunta</h2><div id="demo-q" data-q="%(dq)s"><noscript>Activa JavaScript para practicar con las preguntas.</noscript></div></div>
<div class="demo-side"><h3>Cada muesca es una pregunta</h3>
<p>El disco de arriba reúne todas las preguntas, agrupadas por bloque. Empieza con muescas cortas. Al responder, la muesca crece:</p>
<ul><li>Media: la has visto y sigue en repaso.</li><li>Larga: la has acertado tres veces seguidas.</li><li>Larga y roja: la fallaste la última vez.</li></ul>
<p class="small">Tu progreso se guarda solo en este navegador. No hace falta registrarse.</p></div>
</div></div></section>

<section class="band" data-anycert><div class="wrap">
<h2>Cuatro certificaciones, %(nb)d bloques</h2>
<p class="lead" style="margin-bottom:28px">Cuatro carnets con mucha norma y mucha cifra que memorizar. Cada uno, con las fuentes que lo respaldan.</p>
<div class="cert cap" data-cert="cap"><div><h2>CAP de conductores</h2><p>Tiempos de conducción y descansos, tacógrafo y formación del CAP. Las cifras salen del Reglamento (CE) 561/2006, del Reglamento (UE) 165/2014 y del Real Decreto 284/2021.</p>
<div class="btns"><a class="btn" href="%(tcap)s">Hacer un simulacro</a><a class="btn ghost" href="%(cap)s">Ver el CAP</a></div></div>
<div>%(rows_cap)s</div></div>
<div class="cert rebt" data-cert="rebt"><div><h2>REBT de baja tensión</h2><p>Circuitos de la vivienda, conductores y aislamiento, y cuartos de baño, según el Reglamento Electrotécnico para Baja Tensión y sus instrucciones técnicas (ITC-BT).</p>
<div class="btns"><a class="btn" href="%(trebt)s">Hacer un simulacro</a><a class="btn ghost" href="%(rebt)s">Ver el REBT</a></div></div>
<div>%(rows_rebt)s</div></div>
<div class="cert cdl" data-cert="cdl"><div><h2>CDL de EE. UU.</h2><p>Horas de servicio de los conductores de carga: 11 horas de conducción, ventana de 14 horas, pausa de 30 minutos y límites de 60 y 70 horas, según las reglas federales de la FMCSA. En español.</p>
<div class="btns"><a class="btn" href="%(tcdl)s">Hacer un simulacro</a><a class="btn ghost" href="%(cdl)s">Ver el CDL</a></div></div>
<div>%(rows_cdl)s</div></div>
<div class="cert pb" data-cert="pb"><div><h2>Permiso B (España)</h2><p>Un primer test de normas de circulación del permiso B con lo que hemos podido verificar: velocidad, prioridad y glorietas, señales, alcohol, puntos, multas, ITV y baliza V-16. No es el examen teórico completo.</p>
<div class="btns"><a class="btn" href="%(tpb)s">Hacer un simulacro</a><a class="btn ghost" href="%(pb)s">Ver el permiso B</a></div></div>
<div>%(rows_pb)s</div></div>
</div></section>
<section class="band tight" id="paises"><div class="wrap"><h2>Cada país, sus normas</h2>
<p class="lead" style="margin-bottom:12px">Elige tu país arriba y te enseñamos solo lo que te aplica.</p>
<ul class="facts-list">
<li>%(badue)s Tiempos de conducción, descansos y tacógrafo: reglamentos europeos, válidos en cualquier país de la UE (%(nue)d preguntas).</li>
<li>%(bades)s Formación del CAP, REBT y permiso B: normas españolas (%(nes)d preguntas).</li>
<li>%(badus)s Horas de servicio de los conductores de carga en EE. UU.: reglas federales de la FMCSA, en español (%(nus)d preguntas).</li>
<li>Otros países: todavía no hay tests. Si necesitas el tuyo, pídelo desde contacto.</li>
</ul>
<p><a href="%(paises)s">Qué cubrimos en cada país</a></p></div></section>
<section class="band tight"><div class="wrap"><h2>Guías para estudiar con tablas y esquemas</h2><p class="lead" style="margin-bottom:12px">Las cifras clave de cada tema en una sola página, con el artículo al lado.</p>%(gr)s<p><a href="%(guias)s">Ver todas las guías</a></p></div></section>
%(ad)s
<section class="band"><div class="wrap anat">
<div><h2>Cada pregunta enseña de dónde sale</h2>
<p class="lead">Un test que solo dice «correcto» o «incorrecto» te hace memorizar a ciegas. Aquí cada respuesta trae su porqué.</p>
<dl class="facts"><dt>La explicación</dt><dd>Qué dice la norma y por qué las otras opciones fallan.</dd>
<dt>El artículo</dt><dd>Un enlace al texto legal o al resumen oficial del que sale la cifra.</dd>
<dt>La fecha de comprobación</dt><dd>Cuándo contrastamos la pregunta con la norma vigente. Si cambia, se corrige.</dd>
<dt>Redacción propia</dt><dd>No copiamos exámenes ni bancos de otras webs.</dd></dl>
<p><a href="%(met)s">Cómo hacemos y revisamos las preguntas</a></p></div>
<div>%(sample)s</div>
</div></section>
<section class="band tight"><div class="wrap"><h2>Preguntas frecuentes</h2>
%(faq)s
</div></section>
""" % dict(cap=U("cap"), rebt=U("rebt"), cdl=U("cdl"), pb=U("permiso-b"), tpb=TEST("pb-simulacro"), rows_pb=block_rows("pb"), nq=NQ, nb=len(BLOCKS), dq=demo_q["id"], tcap=TEST("cap-simulacro"), trebt=TEST("rebt-simulacro"), tcdl=TEST("cdl-simulacro"),
           rows_cap=block_rows("cap"), rows_rebt=block_rows("rebt"), rows_cdl=block_rows("cdl"), ad=ad("home"), sample=sample_html, met=U("metodologia"), con=U("contacto"), faq=FAQ_HTML,
           guias=U("guias"), gr=guide_rows(GUIDES[:3]), badue=badge("UE"), bades=badge("ES"), nue=NUE, nes=NQ - NUE - NUS, nus=NUS, badus=badge("US"), paises=U("paises"))
PAGES["index"] = page("index", "", "Tests del CAP y del REBT con explicación, fuente y fecha de comprobación en cada pregunta. Gratis, sin registro.",
                      index_body, scripts=("app", "inicio"), full_title=("CarnetListo: tests del CAP y del REBT con la norma delante" if PROD else "CarnetListo Tests"), current="index",
                      ld=[{"@context": "https://schema.org", "@type": "WebSite", "name": "CarnetListo", "url": DOMAIN + "/", "inLanguage": "es"}, FAQ_LD])

# ------------------------------------------------------------------ certificaciones
cap_body = """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Test del CAP para conductores profesionales</h1>
<p class="lead" data-not="UE">Practica los bloques que más se repiten: tiempos de conducción y descansos, tacógrafo y formación del CAP. Con la explicación y el artículo en cada respuesta.</p>
<p class="lead" data-only="UE">Practica los bloques europeos: tiempos de conducción y descansos, y tacógrafo. Con la explicación y el artículo en cada respuesta.</p>
<div class="btns"><a class="btn" data-sim="cap" href="%(sim)s">Simulacro de %(n)d preguntas</a><a class="btn ghost" href="%(rep)s">Repaso inteligente</a></div>
<div class="note" data-only="UE"><strong>Perfil de la UE.</strong> Aquí solo entran las normas europeas: conducción, descansos y tacógrafo. La formación y los exámenes del CAP son nacionales y los regula cada país. <a href="%(paises)s">Qué cubrimos en cada país</a></div>
</div></section>
<div class="road" aria-hidden="true"></div>
<section class="band tight"><div class="wrap"><div class="cert cap" style="grid-template-columns:1fr"><div><h2>Elige un bloque</h2>%(rows)s</div></div></div></section>
%(ad)s
<section class="band tight" data-scope="ES"><div class="wrap">
<h2>Lo esencial del CAP en España</h2>
<ul class="facts-list">
<li>El CAP acredita la cualificación inicial y la formación continua de los conductores de determinados vehículos de transporte por carretera. Lo regula el Real Decreto 284/2021.<span class="s">Real Decreto 284/2021</span></li>
<li>La cualificación inicial son 280 horas de curso en la modalidad ordinaria o 140 en la acelerada, más el examen, que debe superarse en el plazo de un año desde que termina el curso.<span class="s">arts. 5.1, 6.1 y 16.1</span></li>
<li>La formación continua es de 35 horas y se repite al menos cada cinco años. Puede fraccionarse en períodos de al menos 7 horas dentro del mismo año natural.<span class="s">art. 7</span></li>
<li>El certificado no tiene plazo fijo de validez, pero depende de hacer la formación continua. La tarjeta de cualificación sí caduca a los cinco años.<span class="s">arts. 3.1 y 20.1</span></li>
<li>Están exentos de la cualificación inicial los permisos C, C+E, C1 y C1+E expedidos antes del 11/09/2009 y los D, D+E, D1 y D1+E expedidos antes del 11/09/2008.<span class="s">art. 3.2</span></li>
</ul>
<div class="note"><strong>Reforma reciente.</strong> El Real Decreto 487/2026, publicado en el BOE el 18 de junio de 2026, modifica el 284/2021: permite impartir parte de la cualificación inicial por aula virtual y endurece el control de asistencia. Consulta el texto para la fecha de entrada en vigor. <a href="%(norm)s">Ver normativa y fuentes</a></div>
<p class="small">Qué no cubre este test: los supuestos prácticos del examen ni todo el temario. Es un banco inicial en ampliación.</p>
</div></section>
""" % dict(home=U("index"), sim=TEST("cap-simulacro"), rep=TEST("cap-repaso"), n=min(30, len([q for q in questions if q["b"].startswith("cap")])),
           rows=block_rows("cap"), ad=guide_section("cap") + ad("cert"), norm=U("normativa"), paises=U("paises"))
PAGES["cap"] = page("cap", "Test del CAP: conducción, descansos, tacógrafo y formación",
                    "Test del CAP con explicación y artículo en cada pregunta: tiempos de conducción y descansos, tacógrafo y formación del CAP. Gratis y sin registro.", cap_body, current="cap", scope="ES,UE")

rebt_body = """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Test del REBT: baja tensión en viviendas</h1>
<p class="lead">Circuitos, conductores y cuartos de baño según el Reglamento Electrotécnico para Baja Tensión. Con la ITC-BT de la que sale cada respuesta.</p>
<div class="btns"><a class="btn" href="%(sim)s">Simulacro de %(n)d preguntas</a><a class="btn ghost" href="%(rep)s">Repaso inteligente</a></div>
</div></section>
<div class="road" aria-hidden="true"></div>
<section class="band tight"><div class="wrap"><div class="cert rebt" style="grid-template-columns:1fr"><div><h2>Elige un bloque</h2>%(rows)s</div></div></div></section>
%(ad)s
<section class="band tight"><div class="wrap">
<h2>Lo esencial del REBT en viviendas</h2>
<ul class="facts-list">
<li>El REBT es el Real Decreto 842/2002 y se desarrolla en instrucciones técnicas complementarias (ITC-BT). Este test usa sobre todo la ITC-BT-10, 19, 25 y 27.<span class="s">Real Decreto 842/2002</span></li>
<li>La electrificación básica tiene cinco circuitos (C1 a C5). La elevada se prevé para una potencia no inferior a 9.200 W y añade los circuitos que correspondan.<span class="s">ITC-BT-10 e ITC-BT-25</span></li>
<li>El diferencial de la vivienda es de 30 mA como máximo, y se instala al menos uno por cada cinco circuitos.<span class="s">ITC-BT-25</span></li>
<li>El neutro es azul claro, la protección verde-amarillo y las fases marrón o negro (gris para una tercera fase).<span class="s">ITC-BT-19, apdo. 2.2.4</span></li>
<li>El cuarto de baño se divide en volúmenes 0, 1, 2 y 3, y cada uno limita qué aparatos y mecanismos se admiten.<span class="s">ITC-BT-27</span></li>
</ul>
<div class="note">Este test no sustituye al temario del examen de instalador en baja tensión. Las habilitaciones y sus exámenes los gestiona la administración competente de cada comunidad autónoma: consulta las bases de tu convocatoria. <a href="%(conv)s">Dónde mirar las convocatorias</a></div>
</div></section>
""" % dict(home=U("index"), sim=TEST("rebt-simulacro"), rep=TEST("rebt-repaso"), n=min(30, len([q for q in questions if q["b"].startswith("rebt")])),
           rows=block_rows("rebt"), ad=guide_section("rebt") + ad("cert"), conv=U("convocatorias"))
cdl_body = """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Test del CDL: horas de servicio de conductores de carga</h1>
<p class="lead">Las reglas federales de la FMCSA que limitan cuánto puede conducir y trabajar un conductor de vehículos de carga en EE. UU., explicadas en español y con la parte de la norma de cada respuesta.</p>
<div class="btns"><a class="btn" data-sim="cdl" href="%(sim)s">Simulacro de %(n)d preguntas</a><a class="btn ghost" href="%(rep)s">Repaso inteligente</a></div>
</div></section>
<div class="road" aria-hidden="true"></div>
<section class="band tight"><div class="wrap"><div class="cert cdl" style="grid-template-columns:1fr"><div><h2>Elige un bloque</h2>%(rows)s</div></div></div></section>
%(ad)s
<section class="band tight"><div class="wrap">
<h2>Lo esencial de las horas de servicio</h2>
<ul class="facts-list">
<li>Con 10 o más horas consecutivas fuera de servicio se puede conducir hasta 11 horas.<span class="s">49 CFR 395.3</span></li>
<li>La ventana de 14 horas empieza al iniciar cualquier trabajo. Pasada la hora 14 no se conduce hasta tener otras 10 horas fuera de servicio.<span class="s">49 CFR 395.3</span></li>
<li>Hace falta una pausa de 30 minutos, en un solo bloque, tras 8 horas acumuladas de conducción.<span class="s">49 CFR 395.3</span></li>
<li>Los límites acumulados son de 60 horas en 7 días o de 70 horas en 8 días, y un descanso de 34 horas los reinicia si el conductor quiere.<span class="s">49 CFR 395.3</span></li>
</ul>
<div class="note"><strong>Léelo antes de examinarte.</strong> Este test se basa en la guía de la FMCSA de abril de 2022 y trata las reglas de vehículos de carga en el comercio interestatal. No cubre las de vehículos de pasajeros ni sustituye al manual del CDL de tu estado: los exámenes de conocimientos los administra cada estado y las reglas para el transporte dentro de un solo estado pueden variar. Comprueba el 49 CFR Parte 395 vigente. <a href="%(norm)s">Fuentes y fecha de comprobación</a></div>
</div></section>
""" % dict(home=U("index"), sim=TEST("cdl-simulacro"), rep=TEST("cdl-repaso"), n=min(30, len([q for q in questions if q["b"].startswith("cdl")])),
           rows=block_rows("cdl"), ad=ad("cert"), norm=U("normativa"))
PAGES["cdl"] = page("cdl", "Test del CDL: horas de servicio de conductores de carga (EE. UU.)",
                    "Test en español de las horas de servicio de la FMCSA para conductores de carga: 11 horas, ventana de 14 horas, pausa de 30 minutos y límites de 60 y 70 horas. Gratis y sin registro.", cdl_body, current="cdl", scope="US")

pb_body = """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Test del permiso B: normas de circulación</h1>
<p class="lead">Un primer test con las normas del permiso B que hemos podido contrastar con fuentes oficiales: velocidad, prioridad y glorietas, señales, alcohol, puntos, multas, ITV y baliza V-16. Cada respuesta lleva su fuente.</p>
<div class="btns"><a class="btn" data-sim="pb" href="%(sim)s">Simulacro de %(n)d preguntas</a><a class="btn ghost" href="%(rep)s">Repaso inteligente</a></div>
<div class="note" style="margin-top:18px"><strong>Qué es y qué no es.</strong> No es el examen teórico de la DGT ni reproduce sus preguntas. Es un banco inicial de %(nb)d preguntas originales sobre ocho temas. Faltan, entre otros, reconocer las señales por su dibujo, los adelantamientos, la distancia de seguridad y la mecánica básica. Si necesitas esos temas, pídenoslos desde <a href="%(con)s#pedir=ES-B">contacto</a>.</div>
</div></section>
<div class="road" aria-hidden="true"></div>
<section class="band tight"><div class="wrap"><div class="cert pb" style="grid-template-columns:1fr"><div><h2>Elige un bloque</h2>%(rows)s</div></div></div></section>
%(ad)s
<section class="band tight"><div class="wrap">
<h2>Lo esencial de este test</h2>
<ul class="facts-list">
<li>En una calle con un único carril por sentido el límite genérico es de 30 km/h; con dos o más carriles, 50 km/h; en plataforma única, 20 km/h.<span class="s">art. 50 RGC, Real Decreto 970/2020</span></li>
<li>La tasa general de alcohol es de 0,25 mg/l en aire espirado o 0,5 g/l en sangre. Para noveles y profesionales baja a 0,15 mg/l o 0,3 g/l.<span class="s">art. 20 RGC</span></li>
<li>El permiso parte de 12 puntos, o de 8 si eres novel, y puede llegar a 15 con años sin perder puntos.<span class="s">DGT</span></li>
<li>En un cruce sin señalizar se cede el paso a quien llega por la derecha. En una glorieta tienen prioridad los que ya circulan por ella.<span class="s">DGT</span></li>
<li>Si dos señales se contradicen, prevalecen por este orden: agentes, señales circunstanciales, semáforos, señales verticales y marcas viales.<span class="s">DGT</span></li>
<li>Un turismo pasa la primera ITV a los 4 años, cada 2 años hasta los 10 y cada año a partir de entonces.<span class="s">Real Decreto 920/2017</span></li>
<li>Desde el 1 de enero de 2026 la baliza V-16 conectada es el único medio legal de señalizar un vehículo inmovilizado.<span class="s">DGT, nov. 2025</span></li>
</ul>
<p class="small">Normas comprobadas en %(ver)s. Las normas de tráfico cambian: antes de un examen, comprueba la versión vigente en la <a href="%(norm)s">página de normativa</a>.</p>
</div></section>
""" % dict(home=U("index"), sim=TEST("pb-simulacro"), rep=TEST("pb-repaso"), n=min(30, len([q for q in questions if q["b"].startswith("permiso-b")])),
           nb=len([q for q in questions if q["b"].startswith("permiso-b")]), rows=block_rows("pb"), ad=ad("cert"), norm=U("normativa"), con=U("contacto"), ver=e(VERIFIED))
PAGES["permiso-b"] = page("permiso-b", "Test del permiso B: velocidad, prioridad, señales, multas e ITV",
                          "Test gratis del permiso B en España con la fuente de cada respuesta: velocidad, prioridad y glorietas, señales, alcohol, puntos, multas, ITV y baliza V-16. Sin registro.", pb_body, current="permiso-b", scope="ES")

PAGES["rebt"] = page("rebt", "Test del REBT: circuitos, conductores y cuartos de baño",
                     "Test del REBT con explicación y la ITC-BT de cada respuesta: circuitos de vivienda, conductores y aislamiento, y cuartos de baño. Gratis y sin registro.", rebt_body, current="rebt", scope="ES")

# ------------------------------------------------------------------ páginas de bloque
for b in BLOCKS:
    qs = QB[b["id"]]
    cert = b["cert"]
    facts = "".join('<li>%s<span class="s">%s</span></li>' % (e(q["e"]), srcline(q)) for q in qs)
    srcs = sorted({q["sk"] for q in qs})
    body = """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a> / <a href="%(cu)s">%(cs)s</a></p>
<h1>%(name)s: test y repaso</h1>
<p class="lead">%(intro)s</p>
<div class="btns"><a class="btn" href="%(t)s">Empezar test de %(n)d preguntas</a><a class="btn ghost" href="%(cu)s">Otros bloques</a></div>
<p class="small" style="margin-top:14px">Este bloque tiene %(tot)d preguntas. Cada test saca 10 al azar, en orden distinto.</p>
%(guide)s
</div></section>
<div class="road" aria-hidden="true"></div>
<section class="band tight"><div class="wrap">
<h2>Repaso rápido antes de empezar</h2>
<p>Lo que cubre este bloque, con la fuente de cada dato. Léelo una vez y luego ponte a prueba.</p>
<ul class="facts-list">%(facts)s</ul>
</div></section>
%(ad)s
<section class="band tight"><div class="wrap">
<h2>Fuentes de este bloque</h2>
<ul>%(srcs)s</ul>
<p class="small">Preguntas comprobadas contra estas fuentes en %(ver)s. ¿Ves algún error? <a href="%(con)s">Cuéntanoslo</a>.</p>
</div></section>
""" % dict(home=U("index"), cu=U(CP(cert)), cs=CERTS[cert]["short"], name=e(b["name"]), intro=e(b["intro"]), t=TEST(b["id"]), n=min(10, len(qs)), tot=len(qs),
           facts=facts, ad=ad("block"), srcs="".join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (SRC[k][1], e(SRC[k][0])) for k in srcs),
           ver=e(VERIFIED), con=U("contacto"), guide=('<p><a href="%s">Guía ilustrada: %s</a></p>' % (U(GUIDE_OF[b["id"]]["slug"]), e(GUIDE_OF[b["id"]]["h1"])) if b["id"] in GUIDE_OF else ""))
    PAGES[b["id"]] = page(b["id"], "%s: test y repaso (%s)" % (b["name"], CERTS[cert]["short"]), b["intro"][:155], body, current=CP(cert), scope=BSCOPE[b["id"]],
                          ld=[bc([("Inicio", "index"), (CERTS[cert]["short"], CP(cert)), (b["name"], b["id"])])])

# ------------------------------------------------------------------ guías
for g in GUIDES:
    b = next(x for x in BLOCKS if x["id"] == g["test"])
    cert = g["cert"]
    rel = guide_rows([BY_SLUG[r] for r in g["related"]])
    body = """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a> / <a href="%(gs)s">Guías</a></p>
<h1>%(h1)s</h1>
<p class="lead">%(lead)s</p>
<div class="btns"><a class="btn" href="%(t)s">Practica este tema: test de 10 preguntas</a><a class="btn ghost" href="%(cu)s">Test del %(cs)s</a></div>
<p class="small" style="margin-top:14px">Comprobado con las fuentes oficiales en %(ver)s.</p>
</div></section>
<div class="road" aria-hidden="true"></div>
<section class="band tight"><div class="wrap guide">%(body)s</div></section>
%(ad)s
<section class="band tight"><div class="wrap"><h2>Sigue estudiando</h2>%(rel)s<p><a href="%(t)s">Hacer el test de %(bn)s</a></p></div></section>
""" % dict(home=U("index"), gs=U("guias"), h1=e(g["h1"]), lead=e(g["lead"]), t=TEST(g["test"]), cu=U(cert), cs=CERTS[cert]["short"], ver=e(VERIFIED),
           body=fill(g["body"]), ad=ad("guide"), rel=rel, bn=e(b["name"].lower()))
    PAGES[g["slug"]] = page(g["slug"], g["ttl"], g["desc"], body, current="guias", scope=GSCOPE[g["slug"]], ld=[
        {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "description": g["desc"], "inLanguage": "es", "dateModified": TODAY,
         "mainEntityOfPage": url_of(g["slug"]), "author": {"@type": "Organization", "name": "CarnetListo"}},
        bc([("Inicio", "index"), ("Guías", "guias"), (g["h1"], g["slug"])])])

hub = '<section class="band tight"><div class="wrap"><p class="crumbs"><a href="%s">Inicio</a></p><h1>Guías para estudiar el CAP y el REBT</h1><p class="lead">Tablas y esquemas con las cifras que más se preguntan. Cada dato lleva su artículo y la fecha en que lo comprobamos.</p>' % U("index")
for cert in ("cap", "rebt"):
    hub += "<h2>%s</h2>%s" % (e(CERTS[cert]["name"]), guide_rows([g for g in GUIDES if g["cert"] == cert]))
hub += "</div></section>" + ad("guide")
PAGES["guias"] = page("guias", "Guías para estudiar el CAP y el REBT", "Guías con tablas y esquemas del CAP y del REBT: tiempos de conducción y descansos, tacógrafo, circuitos de vivienda, colores de conductores y volúmenes del baño.", hub, current="guias",
                      ld=[bc([("Inicio", "index"), ("Guías", "guias")])])

# ------------------------------------------------------------------ test
PAGES["test"] = page("test", "Test", "Test de práctica de CarnetListo.", """
<div class="wrap test-wrap" id="app"><noscript><h1>Necesitas JavaScript</h1><p>El test funciona en tu navegador y necesita JavaScript activado.</p></noscript></div>
""", scripts=("app", "engine"), noindex=True)

PAGES["perfil"] = page("perfil", "Mis perfiles", "Elige tu país y tu carnet, crea perfiles y guarda una copia de tu progreso. Todo se queda en tu navegador.", """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Mis perfiles</h1>
<p class="lead">Cada perfil tiene su país, su carnet y su propio progreso. Viven en este navegador: no hay cuentas ni servidor.</p>
<div id="perfil-root"><noscript>Necesitas JavaScript para gestionar tus perfiles.</noscript></div>
</div></section>""" % dict(home=U("index")), scripts=("app", "inicio"), noindex=True)

PAGES["progreso"] = page("progreso", "Mi disco de dominio", "Tu progreso en los tests, guardado solo en tu navegador.", """
<section class="band tight"><div class="wrap">
<h1>Mi disco de dominio</h1>
<p class="lead">Aquí ves cuánto llevas dominado. Tu progreso vive solo en este navegador: no lo enviamos a ningún sitio.</p>
<div id="goal-root"></div>
<div id="progress-root"></div>
<div class="btns"><button class="btn ghost" id="reset-btn">Borrar mi progreso</button></div>
</div></section>""", noindex=True, current="progreso")

# ------------------------------------------------------------------ calculadora
PAGES["calculadora-pausas"] = page("calculadora-pausas", "Calculadora de pausas y conducción diaria",
    "Calcula cuánto puedes conducir antes de la pausa de 45 minutos y cuánto te queda del límite diario de 9 o 10 horas.", """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Calculadora de pausas y conducción diaria</h1>
<p class="lead">Indica cuánto llevas conduciendo y te decimos cuánto margen te queda antes de la pausa y del límite del día.</p>
<form class="tool" id="pausas" novalidate>
<div class="fields">
<div><label for="h1">Conducción desde la última pausa completa</label><div class="pair"><input id="h1" type="number" min="0" max="12" value="3" inputmode="numeric" aria-label="Horas"><input id="m1" type="number" min="0" max="59" value="15" inputmode="numeric" aria-label="Minutos"></div><p class="small" style="margin:4px 0 0">horas y minutos</p></div>
<div><label for="h2">Conducción total de hoy</label><div class="pair"><input id="h2" type="number" min="0" max="12" value="7" inputmode="numeric" aria-label="Horas"><input id="m2" type="number" min="0" max="59" value="30" inputmode="numeric" aria-label="Minutos"></div><p class="small" style="margin:4px 0 0">horas y minutos</p></div>
<div><label for="ext">Ampliaciones a 10 h ya usadas esta semana</label><select id="ext"><option value="0">Ninguna</option><option value="1">Una</option><option value="2">Dos</option></select></div>
</div>
<div class="out" id="pausas-out" aria-live="polite"></div>
</form>
<div class="note warn"><strong>Herramienta didáctica.</strong> No sustituye al tacógrafo ni a la normativa. No calcula el límite semanal (56 h) ni el bisemanal (90 h), ni los descansos diarios y semanales.</div>
</div></section>
%(ad)s
<section class="band tight"><div class="wrap">
<h2>Las reglas que usa</h2>
<ul class="facts-list">
<li>Conducción diaria: 9 horas, ampliable a 10 horas como máximo dos veces por semana.<span class="s">Reglamento (CE) 561/2006, art. 6</span></li>
<li>Pausa de 45 minutos tras 4,5 horas de conducción. Puede fraccionarse en una primera parte de al menos 15 minutos y una segunda de al menos 30.<span class="s">Reglamento (CE) 561/2006, art. 7</span></li>
</ul>
<p>¿Quieres practicar estas reglas? <a href="%(t)s">Haz el test de conducción y descansos</a>.</p>
</div></section>""" % dict(home=U("index"), ad=ad("tool"), t=TEST("cap-conduccion")), current="calculadora-pausas")

# ------------------------------------------------------------------ recursos
def table(rows):
    return ('<table class="tbl"><thead><tr><th>Norma</th><th>Qué usamos</th><th>Dónde está</th><th>Comprobado</th></tr></thead><tbody>' +
            "".join("<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in rows) + "</tbody></table>")

norm_rows = [
    ("Reglamento (CE) 561/2006", "Tiempos de conducción, pausas y descansos (arts. 6, 7 y 8).", '<a href="%s" rel="noopener" target="_blank">Resumen oficial de la UE</a>' % SRC["561"][1], VERIFIED),
    ("Reglamento (UE) 165/2014", "Tacógrafo: tarjetas, validez, inspecciones y conservación de registros.", '<a href="%s" rel="noopener" target="_blank">Texto original en el DOUE</a>' % SRC["165"][1], VERIFIED),
    ("Real Decreto 284/2021", "CAP: cualificación inicial, formación continua, tarjeta y exenciones.", '<a href="%s" rel="noopener" target="_blank">BOE-A-2021-6624</a>' % SRC["284"][1], VERIFIED),
    ("Real Decreto 487/2026", "Reforma del 284/2021: aula virtual, control de asistencia, exámenes. Publicado el 18/06/2026.", '<a href="https://www.boe.es/boe/dias/2026/06/18/pdfs/BOE-A-2026-13203.pdf" rel="noopener" target="_blank">BOE-A-2026-13203</a>', VERIFIED),
    ("Resolución de 23/10/2026", "Sistemas de control de acceso en los centros de formación CAP. Publicada el 29/10/2026.", '<a href="https://www.boe.es/boe/dias/2026/10/29/pdfs/BOE-A-2026-22676.pdf" rel="noopener" target="_blank">BOE-A-2026-22676</a>', VERIFIED),
    ("FMCSA: horas de servicio (49 CFR Parte 395)", "Conducción, ventana de 14 horas, pausa de 30 minutos, límites de 60/70 horas, litera, excepciones y ELD. Basado en la guía de la FMCSA de abril de 2022.", '<a href="%s" rel="noopener" target="_blank">Guía de horas de servicio de la FMCSA</a>' % SRC["hos"][1], VERIFIED),
    ("Real Decreto 970/2020", "Límites genéricos de velocidad en vías urbanas (art. 50 del Reglamento General de Circulación): 20, 30 y 50 km/h.", '<a href="%s" rel="noopener" target="_blank">BOE-A-2020-13969</a>' % SRC["rd970"][1], VERIFIED),
    ("DGT: velocidad en carretera", "Límites genéricos de turismos: 120 km/h en autopistas y autovías y 90 km/h en carreteras convencionales.", '<a href="%s" rel="noopener" target="_blank">Revista DGT</a>' % SRC["dgtvel"][1], VERIFIED),
    ("DGT: alcohol y drogas", "Tasas máximas de alcohol en aire espirado y en sangre, para conductores en general y para noveles y profesionales (art. 20 del Reglamento General de Circulación).", '<a href="%s" rel="noopener" target="_blank">Argumentario de la DGT</a>' % SRC["alc"][1], VERIFIED),
    ("DGT: permiso por puntos", "Saldo inicial, saldo de los noveles, bonificaciones y máximo de puntos.", '<a href="%s" rel="noopener" target="_blank">Página de la DGT</a>' % SRC["pxp"][1], VERIFIED),
    ("DGT: prioridad de paso y glorietas", "Cruces sin señalizar, prioridad dentro de las glorietas y carriles de entrada y salida.", '<a href="%s" rel="noopener" target="_blank">Glorietas</a> · <a href="%s" rel="noopener" target="_blank">Cruces</a>' % (SRC["dgtglor"][1], SRC["dgtint"][1]), VERIFIED),
    ("DGT: señales", "Orden de prevalencia entre agentes, señales y marcas; color de las señales de obras y de los carteles de destino.", '<a href="%s" rel="noopener" target="_blank">Revista DGT</a> · <a href="%s" rel="noopener" target="_blank">Manual I (2024)</a>' % (SRC["dgtsen"][1], SRC["man1"][1]), VERIFIED),
    ("DGT: multas y puntos", "Cuantías generales de las multas y sanciones por móvil y cinturón.", '<a href="%s" rel="noopener" target="_blank">Página de la DGT</a>' % SRC["dgtmul"][1], VERIFIED),
    ("Real Decreto 920/2017 (ITV)", "Periodicidad de la ITV de los turismos: 4 años, cada 2 años hasta los 10 y anual después.", '<a href="%s" rel="noopener" target="_blank">Revista DGT</a>' % SRC["itv"][1], VERIFIED),
    ("DGT: baliza V-16 conectada", "Obligatoria desde el 1 de enero de 2026, como único medio legal de señalizar un vehículo inmovilizado.", '<a href="%s" rel="noopener" target="_blank">Nota de prensa de la DGT</a>' % SRC["v16"][1], VERIFIED),
    ("Real Decreto 842/2002 (REBT)", "ITC-BT-10, 19, 25 y 27: previsión de cargas, conductores, circuitos de vivienda y cuartos de baño.", '<a href="%s" rel="noopener" target="_blank">BOE-A-2002-18099 (consolidado)</a>' % SRC["rebt"][1], VERIFIED),
]
PAGES["normativa"] = page("normativa", "Normativa y fuentes", "Las normas en las que se basan las preguntas de CarnetListo, con enlace y fecha de comprobación.", """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Normativa y fuentes</h1>
<p class="lead">Todas las cifras de los tests salen de estas normas. Si una cambia, la pregunta se corrige.</p>
%(tbl)s
<div class="note"><strong>Límites a tener en cuenta.</strong>
<ul style="margin:8px 0 0"><li>El enlace del Reglamento 561/2006 lleva al resumen oficial de la UE sobre tiempos de conducción, no al texto legal completo.</li>
<li>El del Reglamento 165/2014 es el texto original de 2014. Parte de su articulado se ha modificado después, así que usamos solo los datos que seguimos viendo vigentes. Contrasta con la versión consolidada.</li>
<li>Los valores de las ITC-BT se contrastaron con reproducciones del texto y se enlazan al REBT consolidado del BOE.</li></ul></div>
<p class="small">Esta página no es asesoramiento jurídico. Ante una duda profesional, consulta el texto oficial vigente.</p>
</div></section>""" % dict(home=U("index"), tbl=table(norm_rows)))

# ------------------------------------------------------------------ países
def country_row(c):
    lic = ""
    if c.get("lics") and c["code"] != "US":
        extra = "un primer test de normas para el B y el CAP para las categorías C y D" if c["code"] == "ES" else "el CAP para las categorías C y D"
        lic = " Permisos de conducir: %s. De los permisos solo hay %s; del resto todavía no hay tests." % (", ".join(l["name"] for l in c["lics"]), extra)
    if c["code"] == "ES":
        st = "Todos los tests: CAP, REBT y permiso B (%d preguntas)." % (NQ - NUS)
    elif c["code"] == "US":
        st = "Horas de servicio de conductores de carga, con reglas federales de la FMCSA (%d preguntas, en español). Sin los exámenes de conocimientos del CDL, que administra cada estado." % NUS
    elif c["code"] == "UE":
        st = "Conducción, descansos y tacógrafo, con normas de la UE (%d preguntas). Sin formación ni exámenes del CAP, que son nacionales." % NUE
    else:
        st = "Todavía no hay tests con normativa de este país."
    return "<tr><td><strong>%s</strong></td><td>%s</td></tr>" % (e(c["name"]), st + lic)

norm_scope = [("Tiempos de conducción y descansos", "Reglamento (CE) 561/2006", "UE"), ("Tacógrafo", "Reglamento (UE) 165/2014", "UE"),
              ("Formación del CAP", "Real Decreto 284/2021", "ES"), ("Instalaciones de baja tensión", "Real Decreto 842/2002 (REBT)", "ES"),
              ("Horas de servicio de conductores de carga", "49 CFR Parte 395 (FMCSA)", "US"),
              ("Velocidad en vías urbanas", "Real Decreto 970/2020 (art. 50 RGC)", "ES"), ("Velocidad en carretera", "DGT y Reglamento General de Circulación", "ES"),
              ("Alcohol al volante", "Reglamento General de Circulación, art. 20", "ES"), ("Permiso por puntos", "DGT", "ES"), ("Baliza V-16", "DGT, nota de prensa de noviembre de 2025", "ES"),
              ("Prioridad de paso y glorietas", "DGT", "ES"), ("Señales y orden de prevalencia", "DGT, Manual I (2024)", "ES"), ("Multas e ITV", "DGT y Real Decreto 920/2017", "ES")]
PAGES["paises"] = page("paises", "Qué cubrimos en cada país", "Qué tests de CarnetListo sirven en cada país: las normas de la UE valen en toda la Unión y las españolas solo en España.", """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Qué cubrimos en cada país</h1>
<p class="lead">Cada pregunta se basa en una norma concreta. Unas son europeas y valen en toda la UE. Otras son españolas y solo valen en España.</p>
<h2>Según la norma</h2>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Tema</th><th>Norma</th><th>Ámbito</th></tr></thead><tbody>%(nrows)s</tbody></table></div>
<h2>Según tu país</h2>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>País</th><th>Qué puedes practicar</th></tr></thead><tbody>%(crows)s</tbody></table></div>
<div class="note"><strong>Un matiz importante.</strong> Una norma europea puede tener aplicación nacional en sanciones, controles y trámites. Estos tests practican la regla general, no el régimen sancionador de cada país.</div>
<h2>Cómo añadimos un país</h2>
<p>Solo añadimos un país cuando podemos contrastar cada pregunta con la norma oficial de ese país y enlazarla. Preferimos tener pocos países bien hechos que muchos a medias.</p>
<p>Si necesitas un carnet de otro país, <a href="%(con)s#pedir">pídelo desde contacto</a> e indícanos el organismo que lo examina.</p>
<p><a href="%(perfil)s">Elegir mi país y mi carnet</a></p>
</div></section>""" % dict(home=U("index"), con=U("contacto"), perfil=U("perfil"),
    nrows="".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(a), e(b), badge(c)) for a, b, c in norm_scope),
    crows="".join(country_row(c) for c in COUNTRIES)))

PAGES["convocatorias"] = page("convocatorias", "Convocatorias de examen: dónde consultarlas",
    "Cómo encontrar las convocatorias oficiales del CAP y de las habilitaciones de baja tensión, con una lista de comprobación antes de apuntarte.", """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Convocatorias de examen: dónde consultarlas</h1>
<p class="lead">Las fechas cambian cada año y dependen de tu comunidad autónoma. Por eso no las publicamos aquí: te llevamos a la fuente oficial.</p>
<h2>CAP</h2>
<p>Cada comunidad publica su calendario de pruebas. Estas son algunas páginas oficiales donde se explican la obtención del CAP y los exámenes:</p>
<ul>
<li><a href="https://www.caib.es/sites/direcciogeneraldetransports/es/cap_-_obtencion_del_certificado/" rel="noopener" target="_blank">Illes Balears: obtención del CAP</a></li>
<li><a href="https://www.juntaex.es/es/w/0607922" rel="noopener" target="_blank">Extremadura: exámenes para la obtención del CAP</a></li>
<li><a href="https://www.larioja.org/transportes/es/certificado-aptitud-profesional-cap" rel="noopener" target="_blank">La Rioja: certificado de aptitud profesional</a></li>
<li><a href="https://www.comunidad.madrid/node/72934" rel="noopener" target="_blank">Comunidad de Madrid: CAP y tarjeta de cualificación</a></li>
</ul>
<p class="small">Si tu comunidad no está, busca «convocatoria CAP» junto al nombre de su consejería de transportes o movilidad.</p>
<h2>Baja tensión</h2>
<p>La habilitación en baja tensión y sus exámenes suele gestionarlos la consejería de industria de cada comunidad, o el organismo que designe. Revisa sus bases antes de preparar el temario.</p>
<h2>Antes de apuntarte</h2>
<ul>
<li>Comprueba el plazo de solicitud y la tasa en la convocatoria vigente.</li>
<li>Reúne la documentación que pide tu comunidad y el justificante de pago.</li>
<li>Mira si el examen incluye supuestos prácticos además del test.</li>
<li>Guarda el texto de la convocatoria: es el que manda si algo difiere de lo que ves en otras webs.</li>
</ul>
</div></section>""" % dict(home=U("index")))

PAGES["metodologia"] = page("metodologia", "Cómo hacemos y revisamos las preguntas", "Cómo se redactan, comprueban y corrigen las preguntas de CarnetListo, y qué límites tiene el banco actual.", """
<section class="band tight"><div class="wrap">
<p class="crumbs"><a href="%(home)s">Inicio</a></p>
<h1>Cómo hacemos y revisamos las preguntas</h1>
<p class="lead">Una pregunta de práctica solo sirve si lo que dice es cierto. Este es el proceso y sus límites.</p>
<h2>Cómo se hace una pregunta</h2>
<ol>
<li>Partimos de un dato concreto de la norma: una cifra, un plazo o un requisito.</li>
<li>Redactamos el enunciado y las tres opciones incorrectas con nuestras palabras. No copiamos exámenes oficiales ni bancos de otras webs.</li>
<li>Escribimos la explicación y anotamos la norma y el artículo de los que sale.</li>
<li>Contrastamos el dato con el texto o resumen oficial y anotamos la fecha de comprobación.</li>
</ol>
<h2>Estado actual</h2>
<p>El banco tiene %(nq)s preguntas en %(nb)d bloques. Están contrastadas con las fuentes de la página de <a href="%(norm)s">normativa</a> en %(ver)s. Todavía no las ha revisado un formador acreditado, y es lo siguiente que haremos antes de ampliar el banco.</p>
<h2>Qué no hacemos</h2>
<ul>
<li>No publicamos preguntas «oficiales» ni «las del examen real».</li>
<li>No prometemos aprobar ni inventamos cifras de aprobados o usuarios.</li>
<li>No incluimos datos que no hayamos podido comprobar.</li>
</ul>
<h2>Si ves un error</h2>
<p>Escríbenos desde <a href="%(con)s">contacto</a> indicando la pregunta y la norma que la contradice. Lo comprobamos y corregimos la pregunta y su fecha.</p>
</div></section>""" % dict(home=U("index"), nq=NQ, nb=len(BLOCKS), norm=U("normativa"), ver=e(VERIFIED), con=U("contacto")))

# ------------------------------------------------------------------ legales
DRAFT = ('' if all(OWNER.values()) else '<!-- QUITAR AL PUBLICAR --><div class="note warn"><strong>Borrador.</strong> Información del titular pendiente de completar. Para dudas y solicitudes, utiliza el contacto indicado.</div>')
PAGES["contacto"] = page("contacto", "Contacto", "Contacto de CarnetListo para dudas, errores en preguntas y sugerencias.", """
<section class="band tight"><div class="wrap">
<h1>Contacto</h1>
<p class="lead">Para dudas, sugerencias y correcciones de preguntas.</p>
<div class="note" id="err-box" hidden></div>
<div class="note" id="req-box" hidden></div>
%(d)s
<p>Escríbenos a %(m)s. Si avisas de un error, indica el bloque, el enunciado de la pregunta y la norma que lo contradice. Si pides un carnet nuevo, indica el país y el organismo que lo examina.</p>
<p class="small">Respondemos en cuanto podemos. No damos asesoramiento jurídico ni resolvemos trámites de examen.</p>
</div></section>""" % dict(d="" if OWNER["EMAIL DE CONTACTO"] else DRAFT, m=PH("EMAIL DE CONTACTO")))

PAGES["aviso-legal"] = page("aviso-legal", "Aviso legal", "Aviso legal y datos del titular de CarnetListo.", """
<section class="band tight"><div class="wrap">
<h1>Aviso legal</h1>
%(d)s
<h2>Titular del sitio</h2>
<p>Titular: %(n)s<br>NIF/CIF: %(nif)s<br>Domicilio: %(dom)s<br>Correo electrónico: %(m)s</p>
<h2>Objeto</h2>
<p>CarnetListo ofrece tests de práctica sobre normativa de transporte por carretera y de baja tensión. Es un proyecto independiente y no está vinculado a ningún organismo examinador.</p>
<h2>Contenidos</h2>
<p>Las preguntas son de redacción propia y tienen finalidad formativa. No son preguntas oficiales de examen y no garantizan el resultado de ninguna prueba. La normativa puede cambiar: consulta siempre el texto oficial vigente.</p>
<h2>Propiedad intelectual</h2>
<p>Los textos, el diseño y el código del sitio pertenecen al titular. Las normas citadas son textos oficiales de las administraciones correspondientes.</p>
<h2>Responsabilidad</h2>
<p>El titular procura que la información sea correcta y esté al día, pero no responde de los errores u omisiones ni de las decisiones tomadas a partir de ella. Los enlaces a sitios de terceros se ofrecen como referencia.</p>
<h2>Legislación aplicable</h2>
<p>Este sitio se rige por la legislación española.</p>
</div></section>""" % dict(d=DRAFT, n=PH("NOMBRE O RAZÓN SOCIAL"), nif=PH("NIF/CIF"), dom=PH("DOMICILIO"), m=PH("EMAIL DE CONTACTO")))

PAGES["privacidad"] = page("privacidad", "Política de privacidad", "Qué datos trata CarnetListo, para qué y qué derechos tienes.", """
<section class="band tight"><div class="wrap">
<h1>Política de privacidad</h1>
%(d)s
<h2>Responsable</h2>
<p>%(n)s, NIF/CIF %(nif)s, %(dom)s. Contacto: %(m)s.</p>
<h2>Qué datos tratamos</h2>
<ul>
<li><strong>Tu progreso, tus perfiles, tu país y tu carnet.</strong> Se guardan únicamente en el almacenamiento de tu navegador. No los recibimos ni los vinculamos a ti. El país que eliges sirve solo para mostrarte las normas que te corresponden: no se envía ni decide si te pedimos consentimiento para anuncios, que depende de desde dónde te conectes.</li>
<li><strong>Copias de seguridad.</strong> Si descargas una copia de tu progreso, el archivo se crea en tu dispositivo y no pasa por nuestros servidores.</li>
<li><strong>Datos técnicos de conexión.</strong> El servicio de alojamiento (Cloudflare) procesa datos como la dirección IP y el tipo de navegador para servir la web y protegerla de abusos.</li>
<li><strong>Mensajes de contacto.</strong> Si nos escribes, usamos tu correo y tu mensaje para responderte. Los conservamos el tiempo necesario para atender la consulta.</li>
</ul>
<p>No hay cuentas de usuario ni formularios con datos personales. Los perfiles son locales y no se sincronizan entre dispositivos.</p>
<h2>Publicidad</h2>
<p>Cuando el sitio muestre anuncios de Google AdSense, Google y sus socios podrán usar cookies o identificadores para mostrar y medir anuncios. En el Espacio Económico Europeo, el Reino Unido y Suiza se gestionarán las preferencias mediante una plataforma de consentimiento certificada por Google, y podrás cambiarlo desde «Preferencias de publicidad», en el pie de página. Más información en <a href="https://policies.google.com/technologies/partner-sites" rel="noopener" target="_blank">cómo usa Google la información de sitios que usan sus servicios</a>.</p>
<h2>Tus derechos</h2>
<p>Puedes ejercer los derechos de acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a %(m)s. Si consideras que no tratamos tus datos correctamente, puedes reclamar ante la Agencia Española de Protección de Datos (<a href="https://www.aepd.es" rel="noopener" target="_blank">aepd.es</a>).</p>
<h2>Cambios</h2>
<p>Si cambia esta política, publicaremos aquí la nueva versión.</p>
</div></section>""" % dict(d=DRAFT, n=PH("NOMBRE O RAZÓN SOCIAL"), nif=PH("NIF/CIF"), dom=PH("DOMICILIO"), m=PH("EMAIL DE CONTACTO")))

PAGES["cookies"] = page("cookies", "Política de cookies", "Qué almacenamiento usa CarnetListo en tu navegador y para qué.", """
<section class="band tight"><div class="wrap">
<h1>Política de cookies</h1>
%(d)s
<p class="lead">CarnetListo no usa cookies propias. Guarda unos pocos datos en el almacenamiento local de tu navegador para que el sitio funcione como esperas.</p>
<table class="tbl"><thead><tr><th>Nombre</th><th>Para qué sirve</th><th>Duración</th></tr></thead><tbody>
<tr><td><strong>cl_profiles</strong></td><td>Tus perfiles: alias, país y carnet que eliges.</td><td>Hasta que lo borres</td></tr>
<tr><td><strong>cl_v1:p1</strong>, <strong>cl_v1:p2</strong>…</td><td>Tu progreso en los tests y el calendario de repaso, uno por perfil.</td><td>Hasta que lo borres</td></tr>
<tr><td><strong>cl_days:p1</strong>…</td><td>Cuántas preguntas respondes cada día, para tu objetivo diario y tu racha.</td><td>Hasta que lo borres</td></tr>
<tr><td><strong>cl_goal:p1</strong>…</td><td>Tu objetivo diario de preguntas.</td><td>Hasta que lo borres</td></tr>
<tr><td><strong>cl_exam:p1</strong>…</td><td>La fecha de examen que indicas en el plan de estudio.</td><td>Hasta que lo borres</td></tr>
<tr><td><strong>cl_theme</strong></td><td>Tu elección de tema claro u oscuro.</td><td>Hasta que lo borres</td></tr>
</tbody></table>
<p>Son datos necesarios para el funcionamiento que pides. Puedes borrarlos en cualquier momento desde los ajustes de tu navegador o desde «Mi disco de dominio» y «Mis perfiles».</p>
<h2>Cookies de terceros</h2>
<p>Mientras no haya publicidad activada, CarnetListo no solicita cookies publicitarias de terceros. Cuando se active Google AdSense, Google y sus socios podrán usar cookies para mostrar y medir anuncios. En el EEE, el Reino Unido y Suiza, según las opciones de consentimiento disponibles mediante una plataforma certificada. Podrás cambiar tu elección desde «Preferencias de publicidad», en el pie de página.</p>
</div></section>""" % dict(d=DRAFT))

PAGES["404"] = page("404", "Página no encontrada", "Esta página no existe.", """
<section class="band"><div class="wrap">
<h1>Esta página no existe</h1>
<p class="lead">Puede que el enlace esté roto o que la página se haya movido.</p>
<div class="btns"><a class="btn" href="%(h)s">Ir al inicio</a><a class="btn ghost" href="%(c)s">Test del CAP</a><a class="btn ghost" href="%(r)s">Test del REBT</a></div>
</div></section>""" % dict(h=U("index"), c=U("cap"), r=U("rebt")), noindex=True)


# Editorial and transparency pages
def article_card(a):
    slug, title, desc, sections, target = a
    return '<article class="blog-card"><span class="blog-kicker">Aprender mejor</span><h2><a href="%s">%s</a></h2><p>%s</p><a class="blog-link" href="%s">Leer artículo →</a></article>' % (U(slug), e(title), e(desc), U(slug))
blog_cards = ''.join(article_card(a) for a in ARTICLES)
PAGES["blog"] = page("blog","Blog de CarnetListo: estudiar, practicar y repasar","Artículos originales para preparar exámenes, aprender con fuentes oficiales y mejorar tus sesiones de estudio.",
    '<section class="band"><div class="wrap"><p class="blog-kicker">Recursos de estudio</p><h1>Blog de CarnetListo</h1><p class="lead">Consejos prácticos de estudio y preparación para usar los tests de forma eficaz.</p><div class="blog-grid">%s</div></div></section>' % blog_cards,current="blog")
for slug,title,desc,sections,target in ARTICLES:
    body = '<section class="band"><div class="wrap article"><p class="crumbs"><a href="%s">Blog</a> / %s</p><h1>%s</h1><p class="lead">%s</p><p class="small">Equipo editorial de CarnetListo · %s</p>' % (U("blog"),e(title),e(title),e(desc),e(VERIFIED))
    body += ''.join('<h2>%s</h2><p>%s</p>'%(e(h),e(t)) for h,t in sections)
    body += '<div class="note"><strong>Importante:</strong> Este contenido es educativo. Comprueba las fuentes oficiales y vigentes antes de tomar decisiones profesionales.</div><div class="btns"><a class="btn" href="%s">Practicar ahora</a><a class="btn ghost" href="%s">Más artículos</a></div></div></section>'%(U(target),U("blog"))
    PAGES[slug] = page(slug,title,desc,body,current="blog",ld=[{"@context":"https://schema.org","@type":"Article","headline":title,"description":desc,"author":{"@type":"Organization","name":"CarnetListo"},"mainEntityOfPage":url_of(slug)}])
PAGES["sobre-nosotros"] = page("sobre-nosotros","Sobre CarnetListo","Conoce la finalidad educativa, fuentes y metodología de CarnetListo.",
    '<section class="band"><div class="wrap article"><h1>Sobre CarnetListo</h1><p class="lead">Un proyecto independiente que ayuda a preparar certificaciones y permisos con preguntas originales y explicaciones basadas en fuentes.</p><h2>Nuestra misión</h2><p>Queremos que estudiar sea más accesible y que cada respuesta tenga un motivo. Ofrecemos herramientas gratuitas para organizar el repaso y localizar las normas que sustentan el contenido.</p><h2>Cómo trabajamos</h2><p>Identificamos el ámbito de cada pregunta, redactamos opciones originales y citamos la fuente correspondiente. El banco sigue en desarrollo y puede contener errores. Las traducciones no cambian la jurisdicción ni sustituyen el texto original de la norma.</p><h2>Independencia</h2><p>No somos una autoescuela, un organismo examinador ni un centro acreditado de formación. No garantizamos aprobar el examen. Consulta las convocatorias y requisitos oficiales.</p><p><a href="/metodologia">Metodología editorial</a> · <a href="/contacto">Contacto</a></p></div></section>')
PAGES["terminos"] = page("terminos","Términos de uso","Condiciones de uso de los tests y herramientas de CarnetListo.",
    '<section class="band"><div class="wrap article"><h1>Términos de uso</h1><h2>Uso del sitio</h2><p>Las herramientas se ofrecen para práctica y aprendizaje. No reproduzcas el banco de preguntas con fines comerciales sin autorización ni realices usos que perjudiquen la disponibilidad del servicio.</p><h2>Progreso local</h2><p>Los perfiles y resultados se conservan en tu navegador. Puedes exportar una copia. No podemos recuperar datos cuando se han eliminado del dispositivo.</p><h2>Contenido y cambios</h2><p>Podemos corregir o actualizar el contenido. Comprueba siempre las referencias oficiales y las condiciones de tu examen. Las traducciones tienen carácter informativo.</p><h2>Publicidad</h2><p>El sitio puede financiarse con anuncios. Los anuncios no implican recomendación de sus productos. Consulta la política de privacidad y cookies.</p><p><a href="/aviso-legal">Aviso legal</a> · <a href="/privacidad">Privacidad</a> · <a href="/contacto">Contacto</a></p></div></section>')
PAGES["descargo"] = page("descargo","Descargo de responsabilidad","Límites y carácter educativo de las preguntas y calculadoras.",
    '<section class="band"><div class="wrap article"><h1>Descargo de responsabilidad</h1><p class="lead">CarnetListo es un recurso educativo independiente, no una fuente oficial de normativa ni asesoramiento profesional.</p><p>Las preguntas, guías y calculadoras sirven para aprender y practicar. No sustituyen la normativa vigente, los programas oficiales de examen, la formación obligatoria ni el asesoramiento de un profesional cualificado.</p><p>Al utilizar un cálculo o una traducción, comprueba las condiciones, las unidades y el ámbito territorial. En caso de discrepancia prevalece el texto oficial vigente. No se garantiza un resultado en el examen.</p><p>Comunica cualquier error con el enlace y la referencia oficial en <a href="/contacto">Contacto</a>.</p></div></section>')

# ------------------------------------------------------------------ escribir
if os.path.exists(OUT):
    shutil.rmtree(OUT)
shutil.copytree(os.path.join(HERE, "static"), OUT)
os.makedirs(os.path.join(OUT, "config"), exist_ok=True)

def w(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

for name, h in PAGES.items():
    w(name + ".html", h)
w("js/preguntas.js", "window.CL_DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";")
urls = dict(index=U("index"), cap=U("cap"), rebt=U("rebt"), cdl=U("cdl"), pb=U("permiso-b"), test=U("test"), progreso=U("progreso"), perfil=U("perfil"), paises=U("paises"), contacto=U("contacto"), sw="/sw.js")
w("config/config.js", "window.CL=window.CL||{};CL.sw=%s;CL.u=%s;" % ("true" if PROD else "false", json.dumps(urls)))
ads = dict(enabled=False, client=args.ads_client or "ca-pub-0000000000000000", slots=dict(home="", cert="", block="", results="", tool="", guide=""), preview=not PROD)
w("config/ads-config.js", "/* Para activar anuncios: pon enabled:true, tu ID de editor (ca-pub-...) y el ID numérico de cada bloque de anuncios. */\nwindow.CL_ADS=" + json.dumps(ads, indent=1) + ";\n")
if args.ads_client:
    pass

if PROD:
    pub = args.ads_client.replace("ca-", "") if args.ads_client else "pub-0000000000000000"
    w("ads.txt", ("google.com, %s, DIRECT, f08c47fec0942fa0\n" % pub) if args.ads_client else "# Añade el identificador de editor antes de solicitar monetización.\n")
    w("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % DOMAIN)
    sm = [n for n in PAGES if n not in ("404", "test", "progreso", "perfil")]
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (DOMAIN, "/" if n == "index" else "/" + n, TODAY) for n in sm) + "</urlset>\n")
    w("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n  X-Frame-Options: SAMEORIGIN\n"
      "/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/css/*\n  Cache-Control: public, max-age=31536000, immutable\n/js/*\n  Cache-Control: public, max-age=31536000, immutable\n"
      "/img/*\n  Cache-Control: public, max-age=2592000\n/config/*\n  Cache-Control: no-cache\n/sw.js\n  Cache-Control: no-cache\n")
    w("manifest.webmanifest", json.dumps(dict(name="CarnetListo", short_name="CarnetListo", description="Tests del CAP y del REBT con la norma delante", lang="es", start_url="/", scope="/",
                                              display="standalone", background_color="#F1F3F0", theme_color="#FFC400",
                                              icons=[dict(src="/img/icon-192.png", sizes="192x192", type="image/png", purpose="any maskable"),
                                                     dict(src="/img/icon-512.png", sizes="512x512", type="image/png", purpose="any maskable")]), ensure_ascii=False, indent=1))
    core = ["/"] + [U(n) for n in PAGES if n not in ("index", "404")] + [AV("css/style.css"), AV("config/config.js"), AV("config/ads-config.js"), AV("js/preguntas.js"), AV("js/app.js"), AV("js/engine.js"), AV("js/inicio.js"),
            "/fonts/cl-display.woff", "/fonts/cl-text.woff", "/fonts/cl-text-bold.woff", "/img/favicon.svg"]
    w("sw.js", """const V="cl-%s";
const CORE=%s;
self.addEventListener("install",e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const r=e.request; if(r.method!=="GET")return;
  const u=new URL(r.url); if(u.origin!==location.origin)return;
  if(r.mode==="navigate"){
    e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));return res}).catch(()=>caches.match(r).then(m=>m||caches.match("/"))));
    return;
  }
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));return res})));
});
""" % (VER, json.dumps(core)))
    # 404 de Cloudflare Pages: usa /404.html tal cual
print("OK %s -> %s | páginas: %d | preguntas: %d | v=%s" % (args.mode, OUT, len(PAGES), NQ, VER))
