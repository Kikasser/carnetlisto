"""Original Spanish exercises. Each entry keeps its regulatory reference."""
from itertools import combinations

ROAD='https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514#a'
ITV='https://www.boe.es/buscar/act.php?id=BOE-A-2017-12841#a'
PERM='https://www.boe.es/buscar/act.php?id=BOE-A-2009-9481#a'
HEAVY='C C1 D D1 C+E C1+E D+E D1+E'
LIGHT='AM A1 A2 B LCM LVA'
TRAILER='B+E C+E C1+E D+E D1+E'
ALL=LIGHT+' B+E '+HEAVY

def cases():
    rows=[]
    def add(p,topic,ref,title,right,x,y,reason):
        rows.append(dict(permits=sorted(set(p.split())),b=topic,url=ref,q=title,o=[right,x,y],e=reason,extension=True))

    # Order matters. Art. 62 a-j, with no traffic control or prior entry.
    ranks=[
      ('Un transporte especial que excede las dimensiones reglamentarias','C C+E LVA'),
      ('Un turismo con remolque de 1.200 kg de MMA',TRAILER),
      ('Un carro de tracción animal','LVA'),
      ('Una autocaravana sin remolque','B B+E'),
      ('Un autobús de línea regular','D D1 D+E D1+E'),
      ('Un camión rígido ordinario','C C1 C+E C1+E'),
      ('Un turismo sin remolque','B'),
      ('Un tractor agrícola de dimensiones y masas ordinarias','LVA'),
      ('Un ciclomotor de tres ruedas','AM'),
      ('Una motocicleta sin sidecar','A1 A2')]
    for i,((first,p),(second,r)) in enumerate(combinations(ranks,2)):
        a,b=(first,second) if i%2 else (second,first)
        add(p+' '+r,'Estrechamientos',ROAD+'62',
            f'{a} y {b.lower()} llegan a la vez a un paso estrecho y llano, sin señales ni agentes. No caben ambos. ¿Quién pasa primero?',
            first+'.',second+'.','Cualquiera, porque no hay una regla aplicable.',
            f'En igualdad de condiciones, el orden del artículo 62 sitúa antes a {first.lower()} que a {second.lower()}.')
    def item(permits,art,q,a,b,c,e):
        link={'I':ITV,'P':PERM,'R':ROAD}[art[0]]
        add(permits,art,link+art[1:],q,a,b,c,e)
    for line in DATA.strip().splitlines():
        if not line: continue
        p,*fields=line.split('|')
        item(dict(all=ALL,heavy=HEAVY,light=LIGHT,trail=TRAILER,road=ALL+' ADR').get(p,p),*fields)
    # Pick a representative case from each statutory inspection interval.
    intervals=[
      ('AM','un ciclomotor particular de dos ruedas L1e',[(2,0),(5,2)],'Hasta tres años está exento. Después pasa la ITV cada dos años.'),
      ('AM','un cuatriciclo ligero particular L6e',[(3,0),(6,2)],'No pertenece a L1e. Está exento hasta cuatro años y después la inspección es bienal.'),
      ('A1 A2','una motocicleta particular L3e',[(3,0),(8,2)],'Las motos particulares de esta clase están exentas hasta cuatro años y después pasan la ITV cada dos años.'),
      ('B B+E','un turismo M1 particular de uso ordinario',[(2,0),(7,2),(12,1)],'Hasta cuatro años está exento. Después la revisión es bienal hasta los diez años y anual a partir de entonces.'),
      ('B B+E','una furgoneta de mercancías N1 de uso ordinario',[(1,0),(4,2),(8,1),(12,3)],'En N1 los cambios de intervalo se producen a los dos, seis y diez años.'),
      ('D1 D1+E','un minibús M2 de servicio regular',[(3,1),(7,3)],'En M2 la revisión es anual hasta los cinco años y luego semestral.'),
      ('D D+E','un autocar M3 de servicio regular',[(4,1),(9,3)],'Los M3 pasan revisión anual hasta los cinco años y después cada seis meses.'),
      ('C1 C1+E','un camión rígido N2 de 6 t de MMA',[(7,1),(13,3)],'En N2 la revisión es anual hasta diez años y semestral después.'),
      ('C C+E','un camión N3 de 18 t de MMA',[(8,1),(12,3)],'Para N3 la frecuencia cambia de anual a semestral al superar diez años.'),
      ('B+E','una caravana remolcada O2',[(5,0),(9,2)],'La caravana remolcada O2 está exenta hasta los seis años y luego la inspección es bienal.'),
      (TRAILER,'un remolque O2 de mercancías',[(5,1),(12,3)],'Al no ser una caravana se aplica el intervalo anual hasta diez años y semestral después.'),
      ('C1+E C+E D1+E D+E','un remolque O3 de uso ordinario',[(6,1),(14,3)],'Los O3 se inspeccionan anualmente hasta diez años y después cada seis meses.'),
      ('LVA','un tractor agrícola de ruedas con velocidad de fabricación de 45 km/h',[(3,0),(6,2),(18,1)],'Al superar 40 km/h de fabricación está exento hasta cuatro años, luego la revisión es bienal hasta los dieciséis y anual después.'),
      ('LVA','un tractor agrícola de ruedas con velocidad de fabricación de 35 km/h',[(6,0),(12,2),(19,1)],'Al no superar 40 km/h de fabricación está exento hasta ocho años, después pasa revisión bienal hasta dieciséis y anual en adelante.')]
    labels=['Exento por antigüedad.','Cada año.','Cada dos años.','Cada seis meses.']
    for p,vehicle,tests,explanation in intervals:
        for age,answer in tests:
            age_text=f'{age} años' if age>1 else 'un año'
            wrong=[labels[i] for i in ([0,1,2] if answer==0 or age<4 else [1,2,3]) if i!=answer]
            add(p,'ITV',ITV+'6',f'¿Qué periodicidad de ITV corresponde a {vehicle} con {age_text} de antigüedad?',labels[answer],*wrong[:2],explanation)
    return rows

DATA="""
all|R60|Un vehículo ya está dentro de un estrechamiento llano sin señalizar cuando llegas al otro extremo. ¿Quién tiene preferencia?|El que entró primero.|El vehículo que pesa más.|Quien llega por la derecha.|Si consta quién entró primero, no hace falta comparar las categorías.
all|R62|Dos vehículos del mismo tipo coinciden en un paso llano y estrecho sin señalizar. Nadie entró antes. Uno tendría que retroceder 80 m y otro 12 m. ¿Quién tiene preferencia?|Quien tendría que retroceder 80 m.|Quien tendría que retroceder 12 m.|El que lleve menos ocupantes.|A igualdad de tipo pasa antes el que tendría que recorrer más distancia marcha atrás.
all|R62|Dos vehículos del mismo tipo y de idéntica longitud y MMA tendrían que retroceder lo mismo. En un paso estrecho llano sin señalizar y sin entrada previa, ¿cuál tiene preferencia?|El más ancho.|El más estrecho.|El que tenga más potencia.|Si la distancia de retroceso coincide, una mayor anchura puede decidir la preferencia.
all|R63|En una pendiente estrecha del 9 %, sin señales, dos vehículos se encuentran de frente y no hay apartaderos. ¿Quién pasa primero?|El que sube.|El que baja.|El que circula más rápido.|En gran pendiente tiene preferencia quien asciende salvo que pueda llegar antes a un apartadero.
all|R63|La cuesta tiene exactamente un 7 % de inclinación. ¿Es ya un tramo de gran pendiente a efectos de prioridad en un estrechamiento?|Sí, alcanza el mínimo.|No, debe superar el 10 %.|Solo si el pavimento está mojado.|El umbral reglamentario incluye el 7 %.
all|R63|Subes por un tramo estrecho del 12 % sin señales y puedes llegar a un apartadero antes que quien baja. ¿Se mantiene tu preferencia por subir?|No, debo facilitar el cruce utilizando el apartadero.|Sí, siempre debo pasar primero.|Sí, si llevo encendidas las luces.|El apartadero accesible antes por el vehículo ascendente es la excepción a la regla general.
all|R61|En un puente estrecho hay señales que regulan la prioridad. ¿Qué criterio aplicas primero si no hay agentes?|La señalización del puente.|El tamaño de los vehículos.|La distancia a la última curva.|La comparación por clases de vehículos se utiliza en ausencia de señalización.
all|R60|Un operario autorizado dirige el tráfico en una obra con paso alternativo. ¿Puedes entrar cuando el coche anterior avanza si el operario te ordena esperar?|No, debo obedecer al personal de la obra.|Sí, mientras vea la salida.|Sí, si el carril parece libre.|El personal que regula el paso en las obras da instrucciones que deben respetarse.
all|R133|En un cruce, un agente te ordena detenerte aunque el semáforo esté verde. ¿Qué haces?|Me detengo.|Continúo hasta que cambie el semáforo.|Solo me detengo si hay peatones.|Las órdenes del agente prevalecen frente al semáforo.
all|R133|Dos señales verticales del mismo tipo aplicables a tu circulación parecen contradecirse. ¿Cuál prevalece?|La más restrictiva.|La situada más alta.|La de mayor tamaño.|Si las señales son del mismo tipo se aplica la más restrictiva.
all|R133|Una marca vial permite una maniobra que una señal vertical prohíbe. Sin otras indicaciones, ¿qué haces?|Respeto la señal vertical.|Sigo la marca por estar en mi carril.|Elijo la opción más conveniente.|La señal vertical tiene prioridad sobre la marca vial.
all|R56|Llegas por una vía sin pavimentar a un cruce sin señales. Desde tu izquierda se acerca un vehículo por una vía pavimentada. ¿Debes cederle el paso?|Sí, la vía pavimentada tiene preferencia.|No, porque yo estoy a su derecha.|Solo si se trata de un autobús.|En este cruce hay una excepción a la prioridad de la derecha.
all|R56|Un tranvía se aproxima por la izquierda a una intersección sin señalización. ¿Quién pasa primero?|El tranvía.|Yo, por estar a su derecha.|El vehículo más corto.|Los vehículos que circulan sobre raíles tienen preferencia en este supuesto.
all|R59|El semáforo está verde, pero una retención te obligaría a quedar atravesado impidiendo el tránsito lateral. ¿Entras?|No, espero antes del cruce.|Sí, porque tengo luz verde.|Sí, si activo las luces de emergencia.|La prioridad no permite bloquear la circulación transversal.
all|R64|Giras para entrar en otra calle y hay ciclistas cruzándola en las proximidades. ¿Quién tiene prioridad?|Los ciclistas.|Yo, por haber señalizado el giro.|Yo, si giro a la derecha.|Al girar debes ceder el paso a los ciclistas que circulan en las proximidades y cruzan tu trayectoria.
all|R65|Al girar hacia otra vía encuentras peatones cruzándola, sin paso marcado. ¿Debes cederles el paso?|Sí.|No, al faltar las marcas.|Solo si son menores.|Al entrar en otra vía se debe respetar a los peatones que la están cruzando.
all|R69|Un vehículo prioritario en servicio urgente se aproxima por detrás con las señales reglamentarias. ¿Cómo facilitas su paso?|Me aparto, normalmente a la derecha, o me detengo si es preciso.|Freno en medio de la vía sin comprobar el entorno.|Acelero para circular delante de él.|La maniobra se debe adaptar a las circunstancias y dejar libre el paso.
all|R110|En poblado, ¿puedes tocar el claxon para avisar a un conocido de que has llegado?|No.|Sí, si es un toque corto.|Sí, durante el día.|Saludar no es una causa autorizada para utilizar las advertencias acústicas.
all|R110|¿Está permitido usar una señal acústica para evitar un posible accidente en una curva de poca visibilidad?|Sí, como advertencia necesaria.|No, solo se permite al adelantar.|Solo en autopista.|Evitar un posible accidente es uno de los usos permitidos del avisador.
all|R74|Un intermitente lleva encendido varios segundos. ¿Otorga prioridad a quien quiere cambiar de carril?|No, debe respetar a quienes circulan por el carril que pretende ocupar.|Sí, una vez pasados tres segundos.|Sí, si cambia al carril derecho.|La advertencia anticipa una maniobra, pero no concede preferencia.
"""

DATA+="""
all|I9|La ITV encuentra solo un defecto leve. ¿Cuál es el resultado de la inspección?|Favorable.|Desfavorable.|Negativo.|Una inspección puede ser favorable aunque existan defectos leves que deban subsanarse.
all|I9|El informe de inspección señala un defecto grave y ninguno muy grave. ¿Qué resultado corresponde?|Desfavorable.|Negativo.|Favorable sin observaciones.|Un defecto grave basta para una calificación desfavorable.
all|I9|Un defecto supone riesgo directo e inmediato para la seguridad vial y se califica como muy grave. ¿Qué resultado tendrá la ITV?|Negativo.|Favorable condicionado.|Desfavorable por defecto leve.|Un defecto muy grave determina un resultado negativo.
all|I11|¿Qué plazo máximo tienes para reparar un defecto leve que figura en una ITV favorable?|Dos meses.|Hasta la siguiente ITV periódica.|Un año.|No precisar reinspección por ese defecto no elimina la obligación de repararlo en dos meses.
all|I11|¿Exige por sí solo un defecto leve volver a la estación para comprobar su reparación?|No.|Sí, en 48 horas.|Sí, antes de volver a circular.|Los defectos leves se reparan sin una nueva inspección específica.
all|I11|Con la ITV desfavorable por un defecto grave, ¿puedes hacer un viaje de ocio antes de ir al taller?|No.|Sí, durante el plazo de reparación.|Sí, si no llevas pasajeros.|Solo están previstos los desplazamientos para reparar o regularizar y volver a la inspección.
all|I11|La ITV ha sido negativa por un defecto muy grave. ¿Cómo llevas el vehículo al taller?|Por medios ajenos al vehículo, como una grúa.|Conduciéndolo directamente al taller.|Conduciéndolo solo por vías urbanas.|El vehículo queda inhabilitado para circular por sus propios medios.
all|I11|Vuelves a la segunda ITV una vez vencido el plazo de reparación. ¿Qué inspección procede?|Una inspección completa.|Solo una comprobación visual.|Ninguna si aporto factura.|Superado el plazo, la segunda visita requiere una inspección completa.
all|I6|Compras un vehículo usado de matriculación nacional. Para calcular la frecuencia de ITV, ¿desde cuándo cuenta su antigüedad?|Desde la primera matriculación o puesta en servicio que conste.|Desde la compra más reciente.|Desde la última ITV favorable.|El cambio de titular no reinicia la antigüedad.
B B+E|P4|Un turismo de 3.300 kg de MMA arrastra un remolque de 700 kg de MMA y la ficha lo permite. ¿Basta el B ordinario?|Sí, el remolque es ligero.|No, siempre que la suma supere 3.500 kg se necesita B+E.|No, hace falta C1.|Con un vehículo de clase B se admite un remolque de hasta 750 kg de MMA.
B B+E|P4|Un turismo de 2.200 kg de MMA lleva un remolque de 1.200 kg de MMA. El conjunto es técnicamente admisible. ¿Basta el B ordinario?|Sí, la suma no supera 3.500 kg.|No, cualquier remolque de más de 750 kg exige B+E.|Solo si el remolque está vacío.|Con remolque no ligero, el conjunto suma 3.400 kg, dentro del límite ordinario.
B B+E|P5|Un conjunto técnicamente apto suma 4.100 kg de MMA con turismo de 2.600 kg y caravana de 1.500 kg. ¿Qué opción permite conducirlo sin obtener B+E?|B con autorización 96.|B ordinario sin autorización adicional.|Permiso de moto A2.|El conjunto supera 3.500 kg sin exceder 4.250 kg y el remolque pesa más de 750 kg de MMA.
B+E|P5|¿Qué permiso previo en vigor se necesita para obtener el B+E?|B.|Solo AM.|Solo A1.|El permiso del vehículo tractor es requisito para expedir la extensión correspondiente.
C1|P4|El camión tiene exactamente 7.500 kg de MMA, dos plazas y ningún remolque. ¿Basta C1?|Sí, el extremo superior está incluido.|No, solo admite menos de 7.500 kg.|Solo si la carga pesa menos de una tonelada.|El C1 permite llegar a 7.500 kg de MMA.
C1|P4|Con el C1 conduces un camión de 7.200 kg de MMA. ¿Puedes enganchar un remolque homologado de 700 kg de MMA sin extensión E?|Sí.|No, porque el conjunto supera 7.500 kg.|No, el C1 nunca admite remolques.|El límite de 7.500 kg se refiere al tractor y puede añadirse un remolque ligero.
C|P4|¿El permiso C tiene el mismo techo de 7.500 kg de MMA que el C1 para un camión rígido?|No, puede superar esa masa.|Sí, en vías públicas.|Solo puede superarla cuando circula vacío.|El permiso C permite conducir camiones de más de 3.500 kg sin el límite superior propio del C1.
C|P4|Tienes C y te asignan un vehículo para transportar veinte pasajeros además del conductor. ¿Te habilita el C por sí solo?|No, se necesita la categoría de viajeros correspondiente.|Sí, si supera 3.500 kg.|Sí, si circula sin pasajeros.|La categoría del vehículo depende de las plazas de diseño y de su naturaleza, no de cuántas estén ocupadas.
D1|P4|Un minibús mide exactamente ocho metros y admite dieciséis viajeros además del conductor. ¿Entra en la clase D1?|Sí, cumple ambos máximos.|No, tiene que medir menos de ocho metros.|No, el conductor cuenta como uno de los dieciséis viajeros.|Se admiten hasta ocho metros y dieciséis pasajeros además de quien conduce.
D1|P4|Un minibús de 7,5 m para doce viajeros lleva remolque de 750 kg de MMA. ¿Basta el D1 si la ficha lo permite?|Sí.|No, requiere siempre D1+E.|Solo si circula sin equipaje.|El D1 admite un remolque de hasta 750 kg de MMA.
D|P4|Un autobús está diseñado para 32 viajeros y el conductor. Solo suben seis. ¿Cambia la clase de permiso exigida por llevar pocas personas?|No, sigue siendo de clase D.|Sí, ahora basta el B.|Sí, basta el C1.|Se tiene en cuenta la capacidad de diseño del autobús.
D|P4|Un autocar de clase D lleva un remolque homologado de equipaje de 600 kg de MMA. ¿Es obligatorio el D+E?|No, el D cubre ese remolque.|Sí, por tratarse de transporte colectivo.|Sí, aunque el remolque sea ligero.|El remolque no supera los 750 kg de MMA.
C1+E|P4|Camión C1 de 7.000 kg y remolque de 5.000 kg de MMA. Si están homologados para ello, ¿basta C1+E?|Sí, el conjunto alcanza exactamente el máximo.|No, debe sumar menos de 12.000 kg.|No, todo remolque de más de 3.500 kg exige C+E.|El máximo conjunto de 12.000 kg incluye el propio límite.
C1+E|P5|¿Qué permiso de turismo con remolque se obtiene también al obtener el C1+E?|B+E.|D1+E.|Ninguno.|La concesión del C1+E implica también la del B+E.
C+E|P5|Ya tienes D y obtienes C+E. ¿Qué permiso adicional de viajeros con remolque implica en este caso?|D+E.|Solo D1 sin remolque.|Ninguno.|El permiso D previo es la condición para que C+E implique D+E.
C+E|P5|Al obtener C+E, ¿qué sucede con la clase C1+E?|También queda concedida.|Requiere siempre otra prueba de circulación.|Solo se concede si se posee D.|La concesión del C+E incluye C1+E.
D1+E|P5|Para obtener el permiso D1+E, ¿qué categoría previa de viajeros debe estar en vigor?|D1.|Solo C1.|Solo B+E.|Se exige la habilitación para el vehículo tractor correspondiente.
D1+E|P5|¿Permite la obtención de D1+E conducir también un conjunto de la clase B+E?|Sí.|No, únicamente minibuses.|Solo si también se obtiene el C.|D1+E implica la concesión del permiso B+E.
D+E|P5|¿Qué clase inferior de viajeros con remolque incluye la concesión del D+E?|D1+E.|C+E.|Solo AM.|La concesión de D+E implica D1+E.
D+E|P5|¿La obtención del D+E concede automáticamente el C+E a quien no tiene permiso de camión?|No.|Sí, por tratarse de vehículos pesados.|Sí, con un año de experiencia.|Las equivalencias no incluyen esa conversión automática a la categoría de camiones.
"""
