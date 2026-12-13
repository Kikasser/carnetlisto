"""Generate permanent links to every Spanish practice set and historical model."""
from pathlib import Path
import json
from cases import cases
import topics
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
    bank=json.loads((root/'simulacro/bank.json').read_text())
    for permit in ['AM','C1','C','D1','D','B+E','C1+E','C+E','D1+E','D+E','LVA','LCM','ADR']:
        total=sum(permit in row['permits'] and not row.get('extension') for row in bank)
        assert total>=(25 if permit=='ADR' else 20)
        groups.append(group(f'{permit} · Práctica específica · {total} preguntas',[(f'/simulacro/#{permit}-serie-1','Test 01 · Serie completa')]))
    for permit in ['B','AM','A1','A2','C1','C','D1','D','B+E','C1+E','C+E','D1+E','D+E','LVA','LCM']:
        total=sum(permit in row['permits'] and row.get('extension',False) for row in bank)
        n=(total+19)//20
        groups.append(group(f'{permit} · Casos prácticos · {total} preguntas',[
           (f'/simulacro/#{permit}-casos-{i+1}',f'Test {i+1:02} · {(i+1)*total//n-i*total//n} preg.') for i in range(n)]))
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
    for topic in topics.create(root/'cap-oficial',models,questions):
        groups.append(group('CAP por temas · '+topic['name'],[
          (f"/cap-oficial/#tema-{topic['slug']}-{i+1}",f'Test {i+1:02} · {len(test)} preg.') for i,test in enumerate(topic['sets'])]))
    page=root/'espana/index.html'
    page.write_text(page.read_text().replace('@@SETS@@',''.join(groups)))

def simulator(root):
    source=Path(__file__).parent
    groups={'ligero':'AM LVA LCM','pesado':'C C1 D D1 B+E C+E C1+E D+E D1+E','tren':'B+E C+E C1+E D+E D1+E'}
    questions=[]
    for line in (source/'especificos.txt').read_text().splitlines():
        if not line or line.startswith('#'):continue
        group,article,title,correct,b,c,detail=line.split('|')
        rule=article.startswith('P')
        n=article.lstrip('P')
        ref='https://www.boe.es/buscar/act.php?id=BOE-A-'+('2009-9481' if rule else '2003-23514')+'#a'+n
        permits=groups.get(group,group.replace(',',' ')).split()
        questions.append(dict(permits=permits,q=title,o=[correct,b,c],e=detail,url=ref,b=article))
    for permit in ['A1','A2']:
        page=html.parse(str(root/'moto'/permit.lower()/'index.html'))
        for row in json.loads(page.xpath('//*[@id="quiz-data"]')[0].text)['questions']:
            questions.append(dict(permits=[permit],q=row['prompt'],o=[row['correct']]+[x for x in row['options'] if x!=row['correct']],e=row['explanation'],url=row['source'],b=row['kind'].split('-')[0]))
    questions.extend(cases())
    for permit in set(' '.join(groups.values()).split())|{'B','A1','A2','ADR'}:
        items=[x for x in questions if permit in x['permits']]
        assert len({x['q'] for x in items})==len(items)>=20,permit
        assert all(len(set(x['o']))==len(x['o'])>=3 for x in items)
    dest=root/'simulacro'
    dest.mkdir(exist_ok=True)
    (dest/'bank.json').write_text(json.dumps(questions,ensure_ascii=False,separators=(',',':')))
    engine=(root/'js/engine.js').read_text()
    diagram=engine[engine.index('  function diagram('):engine.index('  function question()')]
    script=(source/'simulacro/exam.js').read_text().replace('/*DIAGRAM*/',diagram.strip())
    (dest/'exam.js').write_text(script)
    (dest/'index.html').write_text((source/'simulacro/index.html').read_text())
