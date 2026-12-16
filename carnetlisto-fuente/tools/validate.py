#!/usr/bin/env python3
"""Verify static routes, correct question IDs/answers/links, JS syntax, metadata,
reciprocal language links and an unambiguous locale selector."""
import argparse,json,re,subprocess
from collections import Counter
from pathlib import Path
from lxml import html,etree
from urllib.parse import urlsplit
from localize import LOCALES,DOMAIN,route
def parseqs(p):
    x=p.read_text();return json.loads(x[len("window.CL_DATA="):].rstrip(";"))
def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--all-languages",action="store_true");a=p.parse_args();r=a.root
    active=["es"]+[l for l in LOCALES if l!="es" and (r/l/"index.html").exists()]
    if a.all_languages:assert len(active)==10,active
    spanish=parseqs(r/"js/preguntas.js")
    pages={x.stem for x in r.glob("*.html")}
    # El banco de permiso B (international/permit_banks/es/b.tsv) solo se añade al español, con tres opciones por pregunta.
    import csv,sys
    RGC="es-b-rgc-"
    core=lambda qs:[q for q in qs if not q["id"].startswith(RGC)]
    bank=[q for q in spanish["questions"] if q["id"].startswith(RGC)]
    tsv=Path(__file__).resolve().parent.parent/"international/permit_banks/es/b.tsv"
    rows=list(csv.DictReader(tsv.open(encoding="utf-8",newline=""),delimiter="\t"))
    assert len(core(spanish["questions"]))==140 and len(pages)>=48
    assert len(bank)==len(rows) and len({q["id"] for q in bank})==len(bank),(len(bank),len(rows))
    for q in bank:assert len(q["o"])==3 and len(set(q["o"]))==3 and q["a"]==0 and q["e"] and q["sk"],q["id"]
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"international"))
    import build_portal as portal
    urls={}
    for lang in active:
        base=r if lang=="es" else r/lang;assert {p.stem for p in base.glob("*.html")}==pages
        data=parseqs(base/"js/preguntas.js")
        assert len(core(data["questions"]))==140 and len(data["questions"])==(140+len(rows) if lang=="es" else 140),lang
        for o,q in zip(core(spanish["questions"]),core(data["questions"])):
            for k in ("id","b","sk","s","a"):assert o[k]==q[k],(lang,o["id"],k)
            assert len(q["o"])==4 and len(set(q["o"]))==4,(lang,q["id"],q["o"])
        for p in (base/"js").glob("*.js"):subprocess.run(["node","--check",str(p)],check=True)
        for name in pages:
            doc=html.parse(str(base/(name+".html")))
            assert doc.getroot().get("lang")==lang,(lang,name)
            assert len(doc.xpath('//select[@id="site-language"]/option'))==len(portal.LANGS if name=="index" else active)
            if name!="404":
                assert doc.xpath('//link[@rel="canonical"]/@href')==[DOMAIN+route(name,lang)],(lang,name,"canonical")
                assert set(doc.xpath('//link[@rel="alternate"]/@hreflang'))==set((portal.LANGS if name=="index" else active)+["x-default"]),(lang,name)
            for url in doc.xpath('//@href|//@src'):
                if not url.startswith("/") or url.startswith("//"):continue
                up=urlsplit(url).path.strip("/")
                if not up:up="index"
                path=r/up
                if not path.exists() and not (r/(up+".html")).exists() and not (path/"index.html").exists():raise AssertionError((lang,name,url))
            urls[DOMAIN+route(name,lang)]=doc.xpath('//meta[@name="robots"]/@content')
    required_sitemap_urls=[]
    if (r/"drive").exists():
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"international"))
        import build_portal as portal
        expected=0
        for lang in portal.LANGS:
            home=r/portal.url(lang).strip("/")/"index.html"
            d=html.parse(str(home))
            assert d.getroot().get("lang")==lang
            assert len(d.xpath('//select[@id="site-language"]/option'))==len(portal.LANGS)
            assert len(d.xpath('//select[@id="jurisdiction"]/option'))==len(portal.MARKETS)+1
            urls[DOMAIN+portal.url(lang)]=[]
            for market,(_,_,questions) in portal.MARKETS.items():
                path=r/portal.url(lang,market).strip("/")/"index.html"
                doc=html.parse(str(path))
                assert doc.getroot().get("lang")==lang
                assert doc.xpath('//link[@rel="canonical"]/@href')==[DOMAIN+portal.url(lang,market)]
                alts={x.get("hreflang"):x.get("href") for x in doc.xpath('//link[@rel="alternate"]')}
                assert alts=={x:DOMAIN+portal.url("es" if x=="x-default" else x,market) for x in portal.LANGS+["x-default"]}
                assert len(doc.xpath('//select[@id="site-language"]/option'))==len(portal.LANGS)
                assert len(doc.xpath('//select[@id="jurisdiction"]/option'))==len(portal.MARKETS)+1
                vehicles=list(portal.PERMITS.get(market,dict.fromkeys(["car","moto","truck","bus"])))
                assert doc.xpath('//select[@id="permit"]/option/@value')==["all",*vehicles]
                assert doc.xpath('//select[@id="permit-main"]/option/@value')==["all",*vehicles]
                records=json.loads(doc.xpath('//script[@id="quiz-data"]/text()')[0])["questions"]
                assert len(records)==len(questions)
                for q,raw in zip(records,questions):
                    assert q["correct"]==portal.txt(lang,raw[1]) and q["source"]==raw[4]
                    assert len(q["options"])==len(set(q["options"])) and q["correct"] in q["options"]
                    assert q["source"].startswith("https://") and q["prompt"]!=q["kind"]
                for v in vehicles:
                    assert any(q["vehicle"]=="all" or v in q["vehicle"].split(",") for q in records)
                urls[DOMAIN+portal.url(lang,market)]=[]
                expected+=1
        for path in portal.SPAIN_LANDING_ROUTES:
            loc=DOMAIN+path
            doc=html.parse(str(r/path.strip("/")/"index.html"))
            assert doc.xpath('//link[@rel="canonical"]/@href')==[loc],(path,"canonical")
            robots=doc.xpath('//meta[@name="robots"]/@content')
            assert not any("noindex" in value.lower() for value in robots),(path,"noindex")
            urls[loc]=robots
            required_sitemap_urls.append(loc)
        for page in portal.RU_LEGAL:
            urls[DOMAIN+portal.old("ru",page)]=[]
        for lang in portal.LANGS:
            for m in [None]+list(portal.MARKETS):
                doc=html.parse(str(r/portal.url(lang,m).strip("/")/"index.html"))
                for link in doc.xpath('//@href|//@src'):
                    if link.startswith("/") and not link.startswith("//"):
                        dest=r/urlsplit(link).path.strip("/")
                        assert dest.is_file() or (dest/"index.html").is_file() or dest.with_suffix(".html").is_file(),(lang,m,link)
        subprocess.run(["node","--check",str(r/"international/portal.js")],check=True)
        print("PASS international:",expected,"country pages;",sum(len(v[2]) for v in portal.MARKETS.values()),"questions per complete locale")
    tree=etree.parse(str(r/"sitemap.xml"))
    locs=Counter(tree.xpath('//*[local-name()="loc"]/text()'))
    for loc in required_sitemap_urls:
        assert locs[loc]==1,(loc,"expected exactly one sitemap entry",locs[loc])
    for loc in locs:
        assert loc in urls and not any("noindex" in x for x in urls[loc]),loc
    assert (r/"ads.txt").read_text().strip()=="google.com, pub-2189538164956745, DIRECT, f08c47fec0942fa0"
    assert '"enabled": false' in (r/"config/ads-config.js").read_text()
    print("PASS",len(active),"languages",len(pages)*len(active),f"HTML pages; 140 questions each, plus {len(rows)} Spanish B bank questions in es")
if __name__=="__main__":main()
