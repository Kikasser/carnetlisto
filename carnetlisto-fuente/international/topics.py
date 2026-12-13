"""Index the newest published occurrence of each distinct Spanish CAP prompt."""
import re
import json

TOPICS = [
 ('tacografo','Tacógrafo',r'tacógrafo|tarjeta de conductor|aparato de control'),
 ('descanso','Tiempos de conducción y descanso',r'descanso|tiempo[s]? de conducción|pausa|jornada laboral|tiempo de trabajo'),
 ('ruedas','Neumáticos y ruedas',r'neumático|rueda|llanta|cubierta'),
 ('frenos','Frenado y estabilidad',r'frenado|freno|retardador|estabilidad|\bABS\b|\bESP\b|derrape|adherencia'),
 ('motor','Motor y transmisión',r'motor|embrague|transmisión|revoluciones|caja de cambios|par máximo|lubricación|refrigeración|cilindro'),
 ('salud','Salud y atención',r'fatiga|sueño|cansancio|drogas?|alcohol|alimentación|estrés|distracci|medicamento|ergonom|postura|somnolencia'),
 ('emergencias','Siniestros y emergencias',r'víctima|accidente|hemorragia|incendio|emergencia|herido|socorro|auxilio|extintor|quemadura'),
 ('carga','Carga y estiba',r'\bcarga|descarga|estiba|palé|palet|sujeción|contenedor|centro de gravedad'),
 ('viajeros','Viajeros y autobuses',r'autobús|autobuses|autocar|viajeros?|pasajeros?|transporte escolar|equipaje|billete|movilidad reducida'),
 ('mercancias','Mercancías y camiones',r'camión|camiones|mercancía|porteador|carta de porte|aduana|\bCMR\b|logística|transportista'),
 ('consumo','Consumo y medio ambiente',r'consumo|combustible|carburante|contamin|emisión|conducción eficiente|medio ambiente'),
 ('empresas','Organización y actividad profesional',r'empresa|sociedad|trabajador|laboral|seguro|cooperativa|asalariado|autónomo|cliente|contrato'),
 ('otros','Otros temas del CAP',r'.')
]

def create(folder,models,bank):
    buckets={k:[] for k,_,_ in TOPICS}
    seen=set()
    for model,(_,_,items) in enumerate(models):
        for number,index in items:
            title=bank[index][0][0]
            if title in seen:continue
            seen.add(title)
            topic=next(k for k,_,pattern in TOPICS if re.search(pattern,title,re.I))
            buckets[topic].append([number,index,model])
    groups=[]
    for slug,name,_ in TOPICS:
        rows=buckets[slug]
        count=(len(rows)+19)//20
        sets=[rows[i*len(rows)//count:(i+1)*len(rows)//count] for i in range(count)]
        groups.append(dict(slug=slug,name=name,sets=sets))
    assert sum(len(s) for group in groups for s in group['sets'])==len(seen)==2724
    (folder/'topics.json').write_text(json.dumps(groups,ensure_ascii=False,separators=(',',':')))
    return groups
