"""Bilingual US practice. One shared ID per concept regardless of language."""
from pathlib import Path
import hashlib

BASE = Path(__file__).parent/'permit_banks/us'
STATES = {
 'ca':('California','California','california','C','https://www.dmv.ca.gov/portal/file/california-driver-handbook-pdf/'),
 'ny':('Nueva York','New York','new-york','D','https://dmv.ny.gov/brochure/mv21.pdf'),
 'fl':('Florida','Florida','florida','E','https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0300-0399/0316/0316.html'),
 'tx':('Texas','Texas','texas','C','https://www.dps.texas.gov/Internetforms/Forms/DL-7.pdf')}
FHWA='https://mutcd.fhwa.dot.gov/kno_11th_Editionr1.htm'
ENGLISH={
 'all-way':'ALL WAY below STOP','center':'CENTER LANE ONLY with opposing left-turn arrows',
 'advisory':'30 MPH on a yellow plaque below a curve warning','exit':'EXIT 25 MPH on a yellow plaque',
 'side':'SIDE ROAD (right branch)','grade':'HILL 7% (downhill)','track':'2 TRACKS below a crossbuck',
 'train':'LOW GROUND CLEARANCE at a railroad crossing','accessible':'RESERVED PARKING with the accessibility symbol'}
def question(key,group,source,ref,values):
    q,a,b,c,why=values
    if len({a,b,c})!=3 or not all(values):raise ValueError(key)
    return dict(kind=key,vehicle=group,source=source,ref=ref,prompt=q,correct=a,options=[a,b,c],explanation=why)

def signs(en):
    groups={}
    for line in (BASE/'signs.psv').read_text(encoding='utf-8').splitlines():
        if line.startswith('#'):
            group=groups.setdefault(line[1:],[])
            continue
        key,label,es_meaning,en_meaning=line.split('|')
        group.append((key,ENGLISH.get(key,label) if en else label,en_meaning if en else es_meaning))
    for group in groups.values():
        for i,(key,label,meaning) in enumerate(group):
            # Stable, same-topic distractors. Alternate comprehension and sign selection.
            others=sorted((r for r in group if r[0]!=key),key=lambda r:hashlib.sha256((key+':'+r[0]).encode()).digest())[:2]
            if i%2:
                prompt=('Which sign matches this situation? ' if en else '¿Qué señal corresponde a esta situación? ')+meaning+'.'
                choices=[label]+[r[1] for r in others]
            else:
                prompt=(f'How should you interpret “{label}”?' if en else f'¿Cómo interpretas «{label}»?')
                choices=[meaning]+[r[2] for r in others]
            why=f'{label} — {meaning}.'
            yield question('us-sign-'+key,'signs',FHWA,'FHWA · MUTCD',[prompt,*choices,why])

def practice(state,en):
    for line in (BASE/'local.psv').read_text(encoding='utf-8').splitlines():
        states,key,section,*fields=line.split('|')
        if states!='all' and state not in states.split():continue
        if len(fields)!=10:raise ValueError(key)
        ref={'ca':'California DMV','tx':'Texas DPS · DL-7','ny':'NY DMV · MV-21','fl':'Florida Statutes § 316.'+section}[state]
        url=STATES[state][4]
        if state=='tx' and key not in ('glare','lit'):
            article={'night':'547.302','visibility':'547.302','bus':'545.066','bus-go':'545.066',
                     'fire':'545.407','curb':'545.303','oncoming':'547.333','following':'547.333'}.get(key,'545.302')
            ref='Texas Transportation Code § '+article
            url=f'https://statutes.capitol.texas.gov/?artSec={article}&chapter=TN.{article[:3]}&code=TN&tab=1'
        if state=='fl':url=url.replace('/0316.html','/Sections/0316.'+section+'.html')
        yield question('state-'+key,'local',url,ref,fields[5:] if en else fields[:5])
    for line in (BASE/'safety.psv').read_text(encoding='utf-8').splitlines():
        key,slug,*fields=line.split('|')
        if len(fields)!=10:raise ValueError(key)
        cat='vehicle-safety' if slug in ('seat-belts','tires') else 'risky-driving'
        yield question('safety-'+key,'safety',f'https://www.nhtsa.gov/{cat}/{slug}','NHTSA',fields[5:] if en else fields[:5])
    yield from signs(en)
