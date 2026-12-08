# Original study questions; each row is (template, correct, alternatives, vehicle, source).
# Source URLs were cross-checked against government/legislative pages 2026-12-05.
EU='https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02006L0126-20201101'
DGT='https://www-pro.dgt.es/muevete-con-seguridad/viaja-seguro/consejos-extranjeros/normas-basicas-de-circulacion/'
DMV='https://www.dmv.ca.gov/portal/handbook/california-driver-handbook/laws-and-rules-of-the-road/'
DMV2='https://www.dmv.ca.gov/portal/handbook/california-driver-handbook/laws-and-rules-of-the-road-cont1/'
FM='https://www.fmcsa.dot.gov/registration/commercial-drivers-license/drivers'
UK='https://www.gov.uk/guidance/the-highway-code/general-rules-techniques-and-advice-for-all-drivers-and-riders-103-to-158'
UK2='https://www.gov.uk/guidance/the-highway-code/using-the-road-159-to-203'
UKL='https://www.gov.uk/driving-licence-categories'
DE3='https://www.gesetze-im-internet.de/stvo_2013/__3.html'
DE8='https://www.gesetze-im-internet.de/stvo_2013/__8.html'
DE21='https://www.gesetze-im-internet.de/stvo_2013/__21a.html'
FR='https://www.service-public.gouv.fr/particuliers/vosdroits/F19460?lang=fr'
FRP='https://www.service-public.gouv.fr/particuliers/actualites/A19086'
FRR='https://www.legifrance.gouv.fr/codes/id/LEGISCTA000006159602/'
NL='https://www.government.nl/documents/2024/02/09/road-traffic-signs-and-regulations-in-the-netherlands'
NLP='https://www.government.nl/documents/question-and-answer/mobility-public-transport-and-road-safety/phone-while-driving'
SE='https://www.transportstyrelsen.se/en/road/vehicles/winter-tyres/'
SEL='https://www.transportstyrelsen.se/en/road/Driving-licences/im-going-to-take-my-driving-licence/driving-licence-categories/'
NO='https://www.vegvesen.no/en/traffic-information/traffic-information/drive-safe-in-norway/drive-safe-in-norway'
NOS='https://www.vegvesen.no/en/traffic-information/traffic-safety/how-to-drive-safe/'
NOL='https://www.vegvesen.no/en/driving-licences/driving-licence-holders/what-are-you-entitled-to-drive/'
DK='https://retsinformation.dk/eli/lta/2026/118'
DKL='https://www.fstyr.dk/privat/koerekort/koerekortkategorier'
FI='https://www.finlex.fi/fi/lainsaadanto/2018/729?language=fin'
JP='https://www.npa.go.jp/english/bureau/traffic/document/r8_followtherules_en02.pdf'
def yn(k,correct,url,v='all',ref=''):
 return (k,'yes' if correct else 'no',['no' if correct else 'yes'],v,url,ref)
def num(k,val,alts,url,v='all',ref=''):
 return (k,str(val),list(map(str,alts)),v,url,ref)
def licences(url,ref):
 return [(f'license_{v}',c,[a for a in 'ABCD' if a!=c],v,url,ref) for v,c in [('car','B'),('moto','A'),('truck','C'),('bus','D')]]
MARKETS={
'es': ('ES','DGT',licences(EU,'Art. 4')+[yn('belt',1,DGT),yn('helmet',1,DGT,'moto'),yn('round_in',1,DGT),yn('right_priority',1,DGT)]),
'us-ca': ('US','California DMV · FMCSA',[yn('stop',1,DMV),yn('ped',1,DMV),yn('us_4way',1,DMV),yn('us_emergency',1,DMV2),yn('police',1,DMV2),yn('safe_speed',0,'https://qr.dmv.ca.gov/portal/handbook/california-driver-handbook/safe-driving-cont2/','all','Basic Speed Law'),num('us_moto','M1',['M2','C','P'],'https://www.dmv.ca.gov/portal/file/motorcycle-driver-handbook-pdf/','moto'),num('us_bus','P',['H','N','T'],FM,'bus','49 CFR 383'),num('us_truck','A',['B','C','M1'],'https://qr.dmv.ca.gov/portal/driver-licenses-identification-cards/commercial-driver-licenses-cdl/commercial-driver-license-classes-certifications/','truck')]),
'gb': ('GB','GOV.UK · Highway Code',licences(UKL,'Driving licence categories')+[yn('safe_speed',0,UK,'all','125'),num('gap',2,[1,3,5],UK,'car','126'),yn('wet_gap',1,UK,'all','126'),yn('gb_round',1,UK2,'all','185'),yn('belt',1,'https://www.gov.uk/guidance/the-highway-code/rules-for-drivers-and-motorcyclists-89-to-102','all','99')]),
'de': ('DE','StVO · Bundesrecht',licences(EU,'Art. 4')+[yn('safe_speed',0,DE3,'all','§ 3'),num('fog50',50,[30,70,100],DE3,'all','§ 3'),yn('round_in',1,DE8,'all','§ 8(1a)'),yn('right_priority',1,DE8,'all','§ 8'),yn('belt',1,DE21,'all','§ 21a'),yn('helmet',1,DE21,'moto','§ 21a')]),
'fr': ('FR','Service Public · Légifrance',licences(EU,'Art. 4')+[num('urban',50,[30,70,80],FR,'car'),num('rain_motorway',110,[90,100,130],FR,'car'),num('fog50',50,[70,80,110],FR,'car'),yn('phone',0,FRP,'all','R412-6-1'),yn('ped',1,FRR,'all','R415-11')]),
'nl': ('NL','Government.nl · RVV 1990',licences(EU,'Art. 4')+[yn('phone',0,NLP,'all','Art. 61a'),yn('signal_priority',1,NL,'all','Art. 64'),yn('lower_sign',1,NL,'all','Art. 63b')]),
'sv': ('SE','Transportstyrelsen',licences(SEL,'Driving licence categories')+[num('winter_light',3,[1,2,5],SE,'car'),yn('winter_heavy',1,SE,'truck,bus'),yn('winter_trailer',1,SE,'car'),yn('winter_mix',0,SE,'car,truck,bus')]),
'no-country': ('NO','Statens vegvesen',licences(NOL,'Driving licence categories')+[num('urban',50,[30,60,80],NO,'car'),num('rural',80,[50,70,100],NO,'car'),yn('safe_speed',0,NO),yn('tunnel',0,NO),yn('convoy',0,NO),yn('belt',1,NOS)]),
'da': ('DK','Færdselsstyrelsen · Færdselsloven',licences(DKL,'Kørekortkategorier')+[num('urban',50,[30,60,80],DK,'car','§ 42'),num('rural',80,[60,100,110],DK,'car','§ 42'),num('motorway_dk',130,[80,100,110],DK,'car','§ 42'),yn('safe_speed',0,DK,'all','§ 41')]),
'fi': ('FI','Finlex',licences(EU,'Art. 4')+[num('urban',50,[30,60,80],FI,'car','§ 9'),num('rural',80,[60,100,120],FI,'car','§ 9'),yn('safe_speed',0,FI,'all','§ 5'),yn('load',1,FI,'truck','§ 6'),yn('police',1,FI,'all','§ 8'),yn('signal_priority',1,FI,'all','§ 8'),yn('belt',1,FI,'all','§ 90')]),
'ja': ('JP','National Police Agency',[yn('left',1,JP),yn('rail',1,JP),yn('ped',1,JP),yn('phone',0,JP),yn('stop',1,JP),yn('jp_truck',1,JP,'truck'),yn('jp_bus',1,JP,'bus')]),
}
MARKETS['ja'][2].extend([num('jp_car',10,[5,8,12],JP,'car'),yn('jp_moto',1,JP,'moto'),yn('turn_right_jp',1,JP)])
MARKETS['us-ca'][2].extend([num('us_signal',100,[25,50,200],'https://www.dmv.ca.gov/portal/handbook/california-driver-handbook/introduction-to-driving/','all'),num('us_moto_gap',3,[1,2,5],DMV2,'all'),num('us_school','S',['T','H','N'],FM,'bus'),yn('us_train',1,FM,'truck')])
MARKETS['gb'][2].extend([num('gb_wet',2,[1,3,5],UK,'all','126'),num('gb_tunnel',4,[2,3,6],UK,'truck,bus','126')])
MARKETS['de'][2].append(yn('de_round_signal',0,DE8,'all','§ 8(1a)'))
MARKETS['fr'][2].append(num('fr_dual_rain',100,[80,90,110],FR,'car'))
RU='https://www.consultant.ru/document/cons_doc_LAW_2709/'
RUL='https://www.consultant.ru/document/cons_doc_LAW_8585/1e24735df982c4fb8bf865fe29270095749ba3bc/'
MARKETS['ru']=('RU','ПДД РФ · 1090 · 196-ФЗ',[
 num('license_car','B',['A','C','D'],RUL,'car','196-ФЗ, ст. 25'),
 num('ru_moto','A',['B','C','D'],RUL,'moto','196-ФЗ, ст. 25'),
 num('license_truck','C',['A','B','D'],RUL,'truck','196-ФЗ, ст. 25'),
 num('license_bus','D',['A','B','C'],RUL,'bus','196-ФЗ, ст. 25'),
 num('urban',60,[30,50,80],RU,'car','ПДД 10.2'),
 num('rural',90,[60,80,110],RU,'car','ПДД 10.3'),
 num('ru_motorway',110,[80,90,130],RU,'car','ПДД 10.3'),
 num('ru_yard',20,[10,30,40],RU,'all','ПДД 10.2'),
 yn('belt',1,RU,'all','ПДД 2.1.2'),
 yn('helmet',1,RU,'moto','ПДД 2.1.2'),
 yn('phone',0,RU,'all','ПДД 2.7'),
 yn('right_priority',1,RU,'all','ПДД 13.11'),
 yn('ped',1,RU,'all','ПДД 14.1'),
 yn('police',1,RU,'all','ПДД 6.15'),
 yn('ru_lights',1,RU,'all','ПДД 19.5'),
 yn('load',1,RU,'truck','ПДД 23.2')
])
# Representative permits with available practice, not an exhaustive national licence directory.
PERMITS={
 'us-ca':{'car':'C','moto':'M1','truck':'CDL A / B','bus':'CDL + P'},
 'ja':{'car':'普通','moto':'普通二輪 / 大型二輪','truck':'中型 / 大型','bus':'第二種'},
}

from bank_records import load_banks
REVIEWED_BANKS = load_banks()
# Reviewed banks add to the earlier template rows of markets that already exist (EU drivers' hours, FMCSA hours of service).
for _market, _rows in REVIEWED_BANKS.items():
    if _market in MARKETS:
        MARKETS[_market][2].extend(_rows)
MARKETS['us-ny'] = ('US', 'New York State DMV', REVIEWED_BANKS['us-ny'])
PERMITS['us-ny'] = {'car': 'D', 'moto': 'M', 'truck': 'CDL A / B', 'bus': 'CDL + P'}
# Market codes identify routes; jurisdiction counts are separate from country counts.
MARKETS['ca-on'] = ('CA', 'Ontario Ministry of Transportation', REVIEWED_BANKS['ca-on'])
PERMITS['ca-on'] = {'car': 'G1'}
PRIORITY = ['us-ca', 'us-ny', 'gb', 'de', 'ca-on', 'es', 'fr']
MARKETS = {key: MARKETS[key] for key in dict.fromkeys([*PRIORITY, *MARKETS])}
