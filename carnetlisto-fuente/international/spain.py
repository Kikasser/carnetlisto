"""Generate permanent links to every Spanish practice set and historical model."""
from pathlib import Path
import json
from html import escape
from lxml import html

def directory(root):
    def group(title, links, opened=False):
        items = ''.join(f'<a class="button" href="{escape(path)}">{escape(label)}</a>' for path,label in links)
        return f'<details{" open" if opened else ""}><summary>{title} · {len(links)} test{"s" if len(links)!=1 else ""}</summary><div class="row">{items}</div></details>'

    data = json.loads((root/'js/preguntas.js').read_text().split('=',1)[1].rstrip(';'))
    blocks = {b['id']:b['cert'] for b in data['blocks']}
    def size(cert):
        return sum(blocks[q['b']]==cert for q in data['questions'])
    def portal(page, vehicle):
        doc = html.parse(str(root/page/'index.html'))
        bank = json.loads(doc.xpath('//*[@id="quiz-data"]')[0].text)['questions']
        return sum(q['vehicle']=='all' or vehicle in q['vehicle'].split(',') for q in bank)

    series = [('B · Turismo', '/test#pb-serie-',size('pb'),30)]
    for permit in ['a1','a2']:
        page='moto/'+permit
        series.append((permit.upper()+' · Moto',f'/{page}/#serie-',portal(page,'all'),20))
    for title,vehicle in [('B · Repaso','car'),('Moto · Repaso común','moto'),('C · Camión','truck'),('D · Autobús','bus')]:
        series.append((title,'/drive/es/#serie-'+vehicle+'-',portal('drive/es',vehicle),20))
    series.append(('CAP · Práctica propia','/test#cap-serie-',size('cap'),20))
    groups=[]
    for title,path,count,step in series:
        links=[(path+str(i+1),f'Test {i+1:02} · {min(step,count-i*step)} preg.') for i in range((count+step-1)//step)]
        groups.append(group(f'{title} · {count} preguntas',links,not groups))
    issues=json.loads((Path(__file__).parent/'revista.json').read_text())['issues']
    groups.append(group('Revista DGT · Archivo', [('/revista/#'+x['id'],f"{i+1:02} · {x['date']}") for i,x in enumerate(issues)]))
    models,questions=json.loads((root/'cap-oficial/exams.json').read_text())
    assert len(models)==192 and sum(len(m[2]) for m in models)==11996
    assert len({q[0][0] for q in questions})==2724
    for i,name in enumerate(['Mercancías','Promoción de mercancías','Viajeros','Promoción de viajeros']):
        links=[]
        for k,urls,rows in models:
            n=int(k.split('_')[1])
            if n//2!=i:continue
            date=urls[1].split('/')[-1][:8]
            for url in urls:
                assert url.startswith('https://territori.gencat.cat/') and url.split('/')[-1].startswith(date)
                assert 'model-'+'AB'[n%2] in url
            assert len(set(num for num,_ in rows))==len(rows)
            for _,idx in rows:
                es,ca,key=questions[idx]
                assert key in range(4) and all(len(row)==5 and all(row) and len(set(row[1:]))==4 for row in (es,ca))
            links.append((f'/cap-oficial/#{date}-{n}',f"{date[6:]}/{date[4:6]}/{date[:4]} · {'AB'[n%2]}"))
        assert len(links)==48
        groups.append(group('CAP oficial · '+name,links))
    page=root/'espana/index.html'
    page.write_text(page.read_text().replace('@@SETS@@',''.join(groups)))
