#!/usr/bin/env python3
"""Build static, crawlable localized copies. Translation is performed at build time,
never sent to remote services by a visitor's browser. Spanish is the source of truth."""
import argparse, copy, hashlib, html, json, re, subprocess, sys
from pathlib import Path
from collections import Counter
from lxml import html as LH, etree
from urllib.parse import urlsplit
LOCALES = {"es":"Español","en":"English","de":"Deutsch","fr":"Français","nl":"Nederlands","sv":"Svenska","no":"Norsk","da":"Dansk","fi":"Suomi","ja":"日本語"}
LABEL = dict(es="Idioma",en="Language",de="Sprache",fr="Langue",nl="Taal",sv="Språk",no="Språk",da="Sprog",fi="Kieli",ja="言語")
AD = dict(es="Publicidad",en="Advertisement",de="Anzeige",fr="Publicité",nl="Advertentie",sv="Annons",no="Annonse",da="Annonce",fi="Mainos",ja="広告")
NOTES = dict(es="El idioma no cambia la normativa aplicable.",en="The language does not change the applicable law. Translation for study; always check the official original.",de="Die Sprache ändert nicht die geltenden Vorschriften. Übersetzung zu Lernzwecken; maßgeblich ist die amtliche Originalfassung.",fr="La langue ne modifie pas la réglementation applicable. Traduction à des fins d’étude ; vérifiez toujours le texte officiel original.",nl="De taal verandert de toepasselijke regelgeving niet. Vertaling voor studiedoeleinden; raadpleeg altijd de officiële brontekst.",sv="Språket ändrar inte vilka regler som gäller. Översättning för studier; kontrollera alltid den officiella originaltexten.",no="Språket endrer ikke hvilke regler som gjelder. Oversettelse til studiebruk; kontroller alltid den offisielle originalteksten.",da="Sproget ændrer ikke de gældende regler. Oversættelse til studiebrug; kontroller altid den officielle originaltekst.",fi="Kieli ei muuta sovellettavia sääntöjä. Käännös on opiskelua varten; tarkista aina virallinen alkuperäisteksti.",ja="表示言語を変更しても適用法令は変わりません。学習用の翻訳です。必ず公式の原文を確認してください。")
DOMAIN="https://carnetlisto.pages.dev"
HERE=Path(__file__).resolve().parent
ATTRS={"title","aria-label","placeholder","alt","aria-description"}
SKIP={"script","style","path","code"}
EXACT_SKIP={"CarnetListo","CAP","REBT","CDL","ITV","DGT","UE","ES","EE. UU.","US","NIF/CIF","V-16","Blog","Google AdSense"}
NUM=re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)*(?![A-Za-z])")
LETTER=re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]",re.UNICODE)
def norm(s): return s.strip()
def eligible(s):
    s=norm(s)
    if not s or not LETTER.search(s) or s in EXACT_SKIP: return False
    if re.fullmatch(r"[A-Z0-9\s/+-]+",s): return False
    if re.match(r"(?:https?://|mailto:|cl_|ca-pub-|pub-|www\.|[.#/])",s): return False
    if s in {"cl_profiles","cl_v1","cl_theme","cl_days","cl_goal","cl_exam"}:return False
    if "@" in s or re.fullmatch(r"[\d.,\s]+(?:h|min|km/h|mm²|m|A|W|kW|V|%)?",s): return False
    return True
def preserve(s,fn):
    start=len(s)-len(s.lstrip());end=len(s.rstrip())
    if end<=start:return s
    q=s[start:end]
    return s[:start]+fn(q)+s[end:] if eligible(q) else s
def json_walk(obj,fn,keys=None):
    if isinstance(obj,list): return [json_walk(x,fn,keys) for x in obj]
    if isinstance(obj,dict):
        out={}
        for k,v in obj.items():
            if k in ("id","b","a","sk","s","code","badge","live","scopes","cert","ico","u","@context","@type","position","item","url","mainEntityOfPage","inLanguage","datePublished","dateModified","sameAs"):out[k]=v
            elif keys is None: out[k]=json_walk(v,fn,keys)
            elif k in keys or isinstance(v,(dict,list)):out[k]=json_walk(v,fn,keys)
            else:out[k]=v
        return out
    if isinstance(obj,str):return preserve(obj,fn)
    return obj
JS_IGNORE={"selected","on","checked","soon","intro","pulse","is-bad","lit","cur","use strict","min","h","W.","ABCD","dominada","dominado"} 
def split_js(s,fn):
    if s.strip() in {"Correcto.","No es esa."}:return preserve(s,fn)
    if s.strip() in JS_IGNORE:return s
    if '"' in s and "<" not in s and ">" not in s:
        # Dynamic aria attributes end mid-value; their markup is not a string to translate.
        m=re.search(r'(aria-label|title|placeholder|alt)="([^"]+)$',s)
        if m:return s[:m.start(2)]+html.escape(preserve(m[2],fn),quote=True)
        return s

    # Translate only visible text in HTML fragments, preserving HTML syntax and JS keys.
    if "<" in s or ">" in s:
        # Some concatenated templates begin with text and end at a closing tag.
        m=re.match(r"^([^<>\"=]+)(?=<)",s)
        if m:s=html.escape(preserve(html.unescape(m[1]),fn),quote=False)+s[m.end(1):]
        if s.startswith(" ") and re.match(r"^ [^<>\"=]+\">",s):
            s=re.sub(r"^( [^<>\"=]+)(\">)",lambda m:html.escape(preserve(m[1],fn),quote=True)+m[2],s)
        s=re.sub(r'(aria-label|title|placeholder|alt)="([^"]+)"',lambda m:m[1]+'="'+html.escape(preserve(html.unescape(m[2]),fn),quote=True)+'"',s)
        return re.sub(r'(?<=>)([^<>]+)(?=<|$)',lambda m:html.escape(preserve(html.unescape(m[1]),fn),quote=False) if not re.search(r'[="\[\]{}]',m[1]) else m[1],s)
    # JS identifiers / control keys must remain unchanged. User-facing Spanish strings
    # are recognized by spaces, punctuation, accents, or an approved single-word list.
    if re.search(r'[<>=@#{}\[\]_/\\:;]',s) and not re.search(r"[áéíóúñ¿¡]|\s[a-z]{2,}",s,re.I):return s
    if re.search(r'^(?:[.\s]*[.#/]|-?[a-z]+-[a-z]+$|(?:class|data|style|aria)-|https?:|[a-z]+\.[a-z]+)',s):return s
    if re.fullmatch(r'[\w-]+',s) and s not in SINGLE and not re.search(r'[áéíóúñüÁÉÍÓÚÑÜ]',s):return s
    if re.match(r'^\s*(?:class|id|style|data-|aria-|type|role|value)\s*[=\-]',s):return s
    if re.search(r'\s|[áéíóúñü¿¡]',s) or s in SINGLE:return preserve(s,fn)
    return s
SINGLE=set("Correcta Correcto Incorrecta Incorrecto Error Errores Perfil Perfiles España Francia Alemania México Argentina Colombia Chile Perú Sí No Elegir Guardar Cancelar Continuar Siguiente Anterior Pregunta Preguntas Resultado Resultados Repaso Simulacro Falladas Practicar Reiniciar Exportar Importar Nuevo Nueva Iluminación Automatización Calefacción Secadora Minutos Horas Día Días País Carnet Respuesta Respuestas Dominadas Pendientes Volver Empezar Cerrar Eliminar Cambiar Editar Todos Todas Ninguno Ninguna Nombre Fecha Objetivo Racha Progreso Disponible Publicidad".split())
def js_transform(path,fn):
    src=path.read_text()
    tokens=json.loads(subprocess.check_output(["node","--expose-internals",str(HERE/"js_strings.js"),str(path)],text=True))
    # Acorn indices are UTF-16. Source files before replacements use no astral
    # characters except emoji; convert offsets safely instead of assuming bytes.
    indices={0:0};n=0
    for i,c in enumerate(src):
        n+=2 if ord(c)>65535 else 1;indices[n]=i+1
    for t in reversed(tokens):
        v=t["value"];new=split_js(v,fn)
        if new!=v:src=src[:indices[t["start"]]]+json.dumps(new,ensure_ascii=False)+src[indices[t["end"]]:]
    return src
def data_transform(path,fn):
    prefix="window.CL_DATA="
    data=json.loads(path.read_text()[len(prefix):].rstrip(";"))
    return prefix+json.dumps(json_walk(data,fn),ensure_ascii=False,separators=(",",":"))+";"
def parse_page(path,fn):
    doc=LH.parse(str(path)).getroot()
    for el in doc.iter():
        if not isinstance(el.tag,str):continue
        if el.tag=="script" and el.get("type")=="application/ld+json":
            try:el.text=json.dumps(json_walk(json.loads(el.text),fn),ensure_ascii=False,separators=(",",":"))
            except (ValueError,TypeError):pass
        if el.tag not in SKIP and not any(getattr(p,"tag",None) in SKIP for p in el.iterancestors()):
            if el.text:el.text=preserve(el.text,fn)
            for a in ATTRS:
                if el.get(a):el.set(a,preserve(el.get(a),fn))
            if el.tag=="meta" and (el.get("name")=="description" or el.get("property") in ("og:title","og:description")):
                el.set("content",preserve(el.get("content",""),fn))
        if el.tail and not any(getattr(p,"tag",None) in SKIP for p in el.iterancestors()):
            el.tail=preserve(el.tail,fn)
    return doc
def all_segments(root):
    strings={}
    def collect(s):strings[s]=None;return s
    for p in sorted(root.glob("*.html")):parse_page(p,collect)
    data_transform(root/"js/preguntas.js",collect)
    for p in ("app","engine","inicio"):js_transform(root/"js"/(p+".js"),collect)
    return list(strings)
def route(name,lang):
    prefix="" if lang=="es" else "/"+lang
    return prefix+("/" if name=="index" else "/"+name)
def localized_url(value,lang,pages):
    if value.startswith(DOMAIN):return DOMAIN+localized_url(value[len(DOMAIN):],lang,pages)
    if not value.startswith("/") or value.startswith("//"):return value
    u=urlsplit(value);path=u.path.strip("/")
    if not path:path="index"
    if path in pages:return route(path,lang)+("?" + u.query if u.query else "")+("#"+u.fragment if u.fragment else "")
    if path in ("config/config.js","js/preguntas.js","js/app.js","js/engine.js","js/inicio.js","manifest.webmanifest") and lang!="es":
        return "/"+lang+"/"+path+("?" + u.query if u.query else "")
    return value
def rewrite_json_urls(obj,lang,pages):
    if isinstance(obj,dict):return {k:rewrite_json_urls(v,lang,pages) for k,v in obj.items()}
    if isinstance(obj,list):return [rewrite_json_urls(v,lang,pages) for v in obj]
    if isinstance(obj,str) and obj.startswith(DOMAIN):return localized_url(obj,lang,pages)
    return obj
def finish_page(doc,name,lang,pages,active):
    doc.set("lang",lang)
    head=doc.find("head");body=doc.find("body")
    for el in doc.iter():
        if not isinstance(el.tag,str):continue
        for attr in ("href","src"):
            if el.get(attr):el.set(attr,localized_url(el.get(attr),lang,pages))
        if el.tag=="meta" and el.get("property")=="og:locale":el.set("content",{"es":"es_ES","en":"en_US","de":"de_DE","fr":"fr_FR","nl":"nl_NL","sv":"sv_SE","no":"nb_NO","da":"da_DK","fi":"fi_FI","ja":"ja_JP"}[lang])
        if el.tag=="script" and el.get("type")=="application/ld+json":
            try:el.text=json.dumps(rewrite_json_urls(json.loads(el.text),lang,pages),ensure_ascii=False,separators=(",",":"))
            except ValueError:pass
    # Static reciprocal alternates; no fake / locale fallback.
    for el in list(head.xpath('link[@rel="alternate"]')):head.remove(el)
    if name!="404":
        for code in active:etree.SubElement(head,"link",rel="alternate",hreflang=code,href=DOMAIN+route(name,code))
        etree.SubElement(head,"link",rel="alternate",hreflang="x-default",href=DOMAIN+route(name,"es"))
    # Native dropdown in header; selecting a language stays on the same page
    # and preserves test hash without altering local profiles.
    nav=doc.xpath('//nav[@id="nav"]')[0]
    box=etree.Element("div",{"class":"lang-switch"})
    sel=etree.SubElement(box,"select",{"class":"lang-select","id":"site-language","aria-label":LABEL[lang],"title":LABEL[lang]})
    for code in active:
        opt=etree.SubElement(sel,"option",value=route(name if name!="404" else "index",code))
        opt.text=LOCALES[code]
        if code==lang:opt.set("selected","selected")
    if len(active)>1:nav.addnext(box)
    script=etree.SubElement(body,"script")
    script.text='document.getElementById("site-language").addEventListener("change",function(){location.href=this.value+location.hash;});'
    if lang!="es":
        main=doc.xpath('//main[@id="main"]')[0]
        note=etree.Element("p",{"class":"locale-notice wrap small","role":"note"});note.text=NOTES[lang];main.insert(0,note)
    style=etree.SubElement(head,"style");style.text='.ad.on::before{content:'+json.dumps(AD[lang],ensure_ascii=False)+'}'
    return '<!doctype html>\n'+LH.tostring(doc,encoding="unicode",method="html")
def output(root,dictdir):
    pages={p.stem for p in root.glob("*.html")}
    locales=["es"]+[code for code in LOCALES if code!="es" and (dictdir/(code+".json")).is_file()]
    expected=set(all_segments(root))
    dicts={}
    for code in locales[1:]:
        d=json.loads((dictdir/(code+".json")).read_text())
        missing=expected-set(d)
        if missing:raise RuntimeError(f"{code}: {len(missing)} missing source segments")
        if any(not isinstance(d[k],str) or not d[k].strip() for k in expected):raise RuntimeError(f"{code}: empty translation")
        dicts[code]=d
    # Write translated pages before mutating Spanish source files.
    for code in locales[1:]+["es"]:
        fn=(lambda s:s) if code=="es" else lambda s,d=dicts[code]:d[s]
        dest=root if code=="es" else root/code
        dest.mkdir(exist_ok=True)
        for name in sorted(pages):
            assert (root/(name+".html")).exists()
            doc=parse_page(root/(name+".html"),fn)
            value=finish_page(doc,name,code,pages,locales)
            (dest/(name+".html")).write_text(value,encoding="utf-8")
        if code=="es":continue
        (dest/"js").mkdir(exist_ok=True);(dest/"config").mkdir(exist_ok=True)
        (dest/"js/preguntas.js").write_text(data_transform(root/"js/preguntas.js",fn))
        for s in ("app","inicio","engine"):
            (dest/"js"/(s+".js")).write_text(js_transform(root/"js"/(s+".js"),fn))
        conf=(root/"config/config.js").read_text()
        m=re.search(r"CL.u=(\{.*?\});",conf)
        u=json.loads(m[1]);u={k:localized_url(v,code,pages) for k,v in u.items()}
        (dest/"config/config.js").write_text(conf[:m.start(1)]+json.dumps(u)+conf[m.end(1):])
        man=json.loads((root/"manifest.webmanifest").read_text());man.update(lang=code,start_url=route("index",code),scope="/")
        man["description"]=fn(man["description"]) if man["description"] in expected else "CarnetListo"
        (dest/"manifest.webmanifest").write_text(json.dumps(man,ensure_ascii=False))
    sm=etree.Element("urlset",nsmap={None:"http://www.sitemaps.org/schemas/sitemap/0.9","xhtml":"http://www.w3.org/1999/xhtml"})
    for code in locales[1:]+["es"]:
        for name in sorted(pages-{"404","test","perfil","progreso"}):
            node=etree.SubElement(sm,"url");etree.SubElement(node,"loc").text=DOMAIN+route(name,code)
            for l in locales+["x-default"]:etree.SubElement(node,"{http://www.w3.org/1999/xhtml}link",rel="alternate",hreflang=l,href=DOMAIN+route(name,"es" if l=="x-default" else l))
    (root/"sitemap.xml").write_bytes(etree.tostring(sm,encoding="UTF-8",xml_declaration=True,pretty_print=True))
    # Disable caching of language-specific code after updates; service worker
    # keeps normal pages offline but must not fall back to Spanish on locale navigation.
    with (root/"_headers").open("a") as f:
        for code in locales[1:]:f.write(f"\n/{code}/js/*\n  Cache-Control: no-cache\n/{code}/config/*\n  Cache-Control: no-cache\n")
    sw=root/"sw.js"
    swtext=sw.read_text()
    swtext=swtext.replace('m||caches.match("/")','m||caches.match((new URL(r.url).pathname.match(/^\\/(en|de|fr|nl|sv|no|da|fi|ja)(?:\\/|$)/)||[])[1] ? "/"+(new URL(r.url).pathname.split("/")[1])+"/" : "/")')
    sw.write_text(swtext)
    print("Locales:",",".join(locales),"pages:",len(pages)*len(locales))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["extract","build"]);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--dicts",type=Path,default=HERE.parent/"translations");ap.add_argument("--output",type=Path,default=HERE.parent/"segments.json");a=ap.parse_args()
    if a.mode=="extract":
        ss=all_segments(a.root);a.output.write_text(json.dumps(ss,ensure_ascii=False,indent=1));print(len(ss),"unique segments")
    else:output(a.root,a.dicts)
