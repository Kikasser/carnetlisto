# -*- coding: utf-8 -*-
"""Banco inicial de preguntas ORIGINALES de CarnetListo.

Cada pregunta: (bloque, enunciado, correcta, [3 incorrectas], explicacion, fuente_clave, detalle_fuente)
Fuentes: ver SRC en build.py. Comprobado contra el texto/resumen oficial en diciembre de 2026.
Estado: borrador contrastado con fuentes; pendiente de revisión por un formador acreditado.
"""

VERIFIED = "dic. 2026"

BLOCKS = [
    dict(id="cap-conduccion", cert="cap", name="Tiempos de conducción y descansos",
         short="Conducción y descansos",
         intro="Los límites de conducción diaria, semanal y bisemanal, las pausas y los descansos son la base del examen del CAP y de la vida diaria de un conductor profesional. Aquí los practicas con las cifras del Reglamento (CE) 561/2006."),
    dict(id="cap-tacografo", cert="cap", name="Tacógrafo",
         short="Tacógrafo",
         intro="El tacógrafo registra tu actividad y es la prueba de que cumples los tiempos de conducción. Este bloque repasa las tarjetas, su validez y las inspecciones, según el Reglamento (UE) 165/2014."),
    dict(id="cap-formacion", cert="cap", name="El CAP y su formación",
         short="Formación del CAP",
         intro="Cuántas horas dura la cualificación inicial, cada cuánto hay que hacer formación continua y a quién exime la norma: el contenido del Real Decreto 284/2021."),
    dict(id="rebt-circuitos", cert="rebt", name="Circuitos de la vivienda",
         short="Circuitos de vivienda",
         intro="Electrificación básica y elevada, circuitos C1 a C13, secciones, calibres y diferenciales. Es la parte del REBT que más se repite en la práctica: las ITC-BT-10 y ITC-BT-25."),
    dict(id="rebt-conductores", cert="rebt", name="Conductores y aislamiento",
         short="Conductores",
         intro="Colores de los conductores, caída de tensión, resistencia de aislamiento y sección del conductor de protección: lo que fija la ITC-BT-19 para las instalaciones interiores."),
    dict(id="rebt-banos", cert="rebt", name="Cuartos de baño",
         short="Cuartos de baño",
         intro="Los volúmenes 0, 1, 2 y 3, qué aparatos y mecanismos admite cada uno y cómo se protege el local: la ITC-BT-27 aplicada a bañeras y duchas."),
    dict(id="cdl-horas", cert="cdl", name="Conducción, ventana de 14 horas y pausa",
         short="Conducción y ventana",
         intro="Las tres reglas que más pesan en el día de un conductor de carga en EE. UU.: 11 horas de conducción, la ventana de 14 horas y la pausa de 30 minutos. Son las reglas federales de la FMCSA (49 CFR 395.3)."),
    dict(id="cdl-limites", cert="cdl", name="Límites acumulados, litera y excepciones",
         short="Límites y excepciones",
         intro="Los límites de 60 y 70 horas, el reinicio de 34 horas, la litera, las condiciones adversas, el trayecto corto, el ELD y el uso personal del vehículo, según las reglas federales de horas de servicio (49 CFR Parte 395)."),
    dict(id="permiso-b-velocidad", cert="pb", name="Velocidad en ciudad y carretera",
         short="Velocidad",
         intro="Los límites genéricos de velocidad para turismos: en las calles según su tipo (20, 30 o 50 km/h), en carretera convencional y en autovía. Salen del Reglamento General de Circulación y de la DGT."),
    dict(id="permiso-b-alcohol", cert="pb", name="Alcohol y permiso por puntos",
         short="Alcohol y puntos",
         intro="Las tasas máximas de alcohol para conductores en general y para noveles y profesionales, y cómo funciona el saldo de puntos del permiso, según la DGT."),
    dict(id="permiso-b-averias", cert="pb", name="Averías y baliza V-16",
         short="Averías y V-16",
         intro="Cómo se señaliza un vehículo inmovilizado desde el 1 de enero de 2026: la baliza V-16 conectada, dónde se coloca y qué ocurre si no se lleva."),
    dict(id="permiso-b-prioridad", cert="pb", name="Prioridad de paso y glorietas",
         short="Prioridad y glorietas",
         intro="A quién se cede el paso en un cruce sin señalizar y las reglas de las glorietas: quién tiene prioridad, por qué carril se entra y por cuál se sale."),
    dict(id="permiso-b-senales", cert="pb", name="Señales y su orden de prioridad",
         short="Señales",
         intro="Qué obedeces cuando dos señales se contradicen, el color de las señales de obras y de los carteles de destino. Sin imágenes: aquí solo hay preguntas de texto."),
    dict(id="permiso-b-sanciones", cert="pb", name="Multas, puntos e ITV",
         short="Multas e ITV",
         intro="Las cuantías generales de las multas, lo que cuestan el móvil y el cinturón y cada cuántos años pasa un turismo la ITV."),
]

Q = []
def q(b, text, ok, bad, exp, src, det):
    Q.append((b, text, ok, bad, exp, src, det))

# ---------------------------------------------------------------- CAP: conducción y descansos
b = "cap-conduccion"
q(b, "Con carácter general, ¿cuántas horas puede conducir un conductor en un mismo día?",
  "9 horas", ["8 horas", "10 horas", "11 horas"],
  "El límite diario general es de 9 horas. Puede ampliarse a 10 horas, como máximo dos veces por semana.", "561", "art. 6")
q(b, "¿Cuántas veces por semana puede ampliarse la conducción diaria a 10 horas?",
  "Dos veces", ["Una vez", "Tres veces", "Todas las que haga falta"],
  "La ampliación a 10 horas solo está permitida hasta dos veces por semana.", "561", "art. 6")
q(b, "¿Cuál es el tiempo máximo de conducción en una semana?",
  "56 horas", ["48 horas", "60 horas", "90 horas"],
  "El máximo semanal es de 56 horas de conducción.", "561", "art. 6")
q(b, "¿Cuántas horas se pueden conducir como máximo en dos semanas consecutivas?",
  "90 horas", ["80 horas", "100 horas", "112 horas"],
  "En cualquier período de dos semanas consecutivas el máximo es de 90 horas. Ojo: no es el doble de 56.", "561", "art. 6")
q(b, "¿Tras cuánto tiempo de conducción hay que hacer una pausa?",
  "Tras 4,5 horas", ["Tras 3 horas", "Tras 4 horas", "Tras 5 horas"],
  "Después de 4,5 horas de conducción hay que hacer una pausa, salvo que se empiece un descanso.", "561", "art. 7")
q(b, "¿Qué duración tiene la pausa obligatoria tras 4,5 horas de conducción?",
  "45 minutos", ["15 minutos", "30 minutos", "60 minutos"],
  "La pausa es de 45 minutos ininterrumpidos, o de 15 + 30 minutos si se fracciona.", "561", "art. 7")
q(b, "La pausa de 45 minutos puede fraccionarse. ¿En qué orden?",
  "Primero al menos 15 minutos y después al menos 30 minutos",
  ["Primero al menos 30 minutos y después al menos 15 minutos", "Tres pausas de 15 minutos", "No se puede fraccionar"],
  "Primero una parte de al menos 15 minutos y luego otra de al menos 30. El orden inverso no vale.", "561", "art. 7")
q(b, "Un conductor conduce 2 horas, para 15 minutos y conduce otras 2 horas y 30 minutos. ¿Qué debe hacer ahora?",
  "Hacer otra pausa de al menos 30 minutos",
  ["Seguir conduciendo mientras no supere las 9 horas del día", "Hacer otra pausa de 15 minutos", "Nada: ya hizo la pausa"],
  "Lleva 4 h 30 min. Solo ha hecho la primera parte (15 min) de la pausa fraccionada, así que necesita completar con otra de al menos 30 minutos.", "561", "art. 7")
q(b, "¿Cuál es la duración mínima del descanso diario normal?",
  "11 horas", ["9 horas", "10 horas", "12 horas"],
  "El descanso diario normal es de al menos 11 horas consecutivas.", "561", "art. 8")
q(b, "¿Cuántas veces puede reducirse el descanso diario a 9 horas entre dos descansos semanales?",
  "Hasta tres veces", ["Una vez", "Dos veces", "Cuatro veces"],
  "Entre dos descansos semanales, el descanso diario puede reducirse a 9 horas como máximo tres veces.", "561", "art. 8")
q(b, "Si el descanso diario se toma en dos partes, ¿qué duración mínima debe tener cada una?",
  "3 horas la primera y 9 horas la segunda",
  ["2 horas la primera y 10 horas la segunda", "4 horas la primera y 8 horas la segunda", "6 horas cada una"],
  "El descanso fraccionado suma al menos 12 horas: una primera parte de 3 horas y una segunda de 9, dentro del plazo de 24 horas desde el inicio de la jornada.", "561", "art. 8")
q(b, "¿Qué duración tiene el descanso semanal normal?",
  "Al menos 45 horas", ["Al menos 24 horas", "Al menos 36 horas", "Al menos 48 horas"],
  "El descanso semanal normal es de al menos 45 horas ininterrumpidas.", "561", "art. 8")
q(b, "¿Qué duración mínima tiene un descanso semanal reducido?",
  "24 horas", ["12 horas", "36 horas", "45 horas"],
  "El descanso semanal reducido es de al menos 24 horas, y solo puede tomarse cada dos semanas.", "561", "art. 8")
q(b, "¿Cómo debe compensarse un descanso semanal reducido?",
  "Con un descanso equivalente antes del final de la tercera semana, unido a otro descanso de al menos 9 horas",
  ["No necesita compensación", "Con una pausa de 45 minutos al día siguiente", "Con un día libre cuando la empresa lo decida"],
  "La diferencia respecto a 45 horas debe compensarse con un período de descanso único, tomado antes del final de la tercera semana y unido a otro descanso de al menos 9 horas.", "561", "art. 8")
q(b, "¿Dónde NO puede tomarse el descanso semanal normal (45 horas o más)?",
  "En la cabina del vehículo",
  ["En un alojamiento adecuado con camas e instalaciones sanitarias", "En un hotel pagado por la empresa", "En el domicilio del conductor"],
  "El descanso semanal normal no puede tomarse en la cabina: debe hacerse en un alojamiento adecuado, con instalaciones para dormir y sanitarias, que paga la empresa.", "561", "art. 8")
q(b, "¿Cuántos períodos consecutivos de 24 horas pueden pasar desde el final del último descanso semanal antes de empezar el siguiente?",
  "Seis", ["Cuatro", "Cinco", "Siete"],
  "Un nuevo descanso semanal debe comenzar, como muy tarde, al terminar seis períodos de 24 horas contados desde el descanso semanal anterior.", "561", "art. 8")

# ---------------------------------------------------------------- CAP: tacógrafo
b = "cap-tacografo"
q(b, "¿Cuál es el plazo máximo de validez de la tarjeta de conductor del tacógrafo?",
  "Cinco años", ["Un año", "Tres años", "Diez años"],
  "La tarjeta de conductor no puede tener un plazo de validez superior a cinco años.", "165", "art. 26.6")
q(b, "¿Cada cuánto tiempo, como mínimo, se realizan las inspecciones periódicas del tacógrafo?",
  "Al menos una vez cada dos años", ["Cada año", "Cada cinco años", "Solo cuando se cambia de vehículo"],
  "Las inspecciones periódicas, que hacen talleres autorizados, se realizan al menos una vez cada dos años.", "165", "art. 23.1")
q(b, "¿Cuál de estas NO es una tarjeta de tacógrafo?",
  "Tarjeta de pasajero", ["Tarjeta de conductor", "Tarjeta de empresa", "Tarjeta de taller"],
  "Las tarjetas de tacógrafo son cuatro: conductor, control, empresa y taller. No existe una tarjeta de pasajero.", "165", "art. 2.2")
q(b, "¿Durante cuánto tiempo, como mínimo, conserva la empresa de transporte las hojas de registro y los documentos impresos del tacógrafo?",
  "Un año después de su uso", ["Seis meses", "Tres años", "Diez años"],
  "La empresa debe conservar las hojas de registro y los documentos impresos, en orden cronológico, al menos un año después de su uso.", "165", "art. 33.2")
q(b, "¿Por cuántos días como máximo puede expedirse una tarjeta de conductor temporal?",
  "185 días", ["30 días", "90 días", "365 días"],
  "Las tarjetas temporales pueden expedirse por un máximo de 185 días y no son renovables.", "165", "art. 26.4")
q(b, "¿Qué reglamento europeo regula los tacógrafos en el transporte por carretera?",
  "Reglamento (UE) 165/2014",
  ["Reglamento (CE) 561/2006, que fija los tiempos de conducción y descanso", "Directiva 2003/59/CE, que regula la cualificación de los conductores", "Reglamento general de conductores"],
  "El Reglamento (UE) 165/2014 regula los tacógrafos. El 561/2006 fija los tiempos de conducción y descanso que el tacógrafo registra.", "165", "art. 1")

# ---------------------------------------------------------------- CAP: formación
b = "cap-formacion"
q(b, "¿Cuántas horas dura la formación continua del CAP?",
  "35 horas", ["21 horas", "70 horas", "140 horas"],
  "La formación continua es de 35 horas.", "284", "art. 7")
q(b, "¿Cada cuánto tiempo, como mínimo, hay que repetir la formación continua?",
  "Cada cinco años", ["Cada dos años", "Cada tres años", "Cada diez años"],
  "La formación continua de 35 horas debe repetirse al menos cada cinco años.", "284", "art. 7")
q(b, "La formación continua puede hacerse en períodos discontinuos de al menos…",
  "7 horas dentro del mismo año natural", ["3 horas dentro del mismo mes", "5 horas dentro del mismo trimestre", "10 horas dentro de los cinco años"],
  "Puede fraccionarse en períodos discontinuos de al menos 7 horas dentro del mismo año natural.", "284", "art. 7.2")
q(b, "¿Cuántas horas de curso tiene la cualificación inicial ordinaria?",
  "280 horas", ["140 horas", "200 horas", "350 horas"],
  "La modalidad ordinaria son 280 horas de curso, más el examen.", "284", "art. 5.1")
q(b, "¿Cuántas horas de curso tiene la cualificación inicial acelerada?",
  "140 horas", ["70 horas", "175 horas", "280 horas"],
  "La modalidad acelerada son 140 horas de curso, más el examen.", "284", "art. 6.1")
q(b, "¿Qué plazo de validez tiene el certificado de aptitud profesional (CAP)?",
  "Ninguno fijo: depende de hacer la formación continua",
  ["Cinco años", "Diez años", "Dos años"],
  "El certificado no tiene un plazo de validez predeterminado, pero se mantiene solo si se hace la formación continua. La que caduca es la tarjeta de cualificación.", "284", "art. 3.1")
q(b, "¿Qué vigencia tiene la tarjeta de cualificación del conductor?",
  "Cinco años", ["Dos años", "Tres años", "Diez años"],
  "La tarjeta de cualificación del conductor tiene una vigencia de cinco años.", "284", "art. 20.1")
q(b, "Tras terminar el curso de cualificación inicial, ¿en qué plazo debe superarse el examen?",
  "En el plazo de un año", ["En seis meses", "En dos años", "En tres años"],
  "El examen debe superarse en el plazo de un año desde que termina el curso.", "284", "art. 16.1")
q(b, "¿Antes de qué fecha debía estar expedido un permiso C, C+E, C1 o C1+E para quedar exento de la cualificación inicial?",
  "Antes del 11 de septiembre de 2009",
  ["Antes del 11 de septiembre de 2008", "Antes del 1 de enero de 2010", "Antes del 11 de septiembre de 2010"],
  "Quedan exentos de la cualificación inicial los titulares de C, C+E, C1 o C1+E expedidos antes del 11/09/2009. Deben hacer formación continua si no tienen tarjeta vigente.", "284", "art. 3.2")
q(b, "¿Antes de qué fecha debía estar expedido un permiso D, D+E, D1 o D1+E para quedar exento de la cualificación inicial?",
  "Antes del 11 de septiembre de 2008",
  ["Antes del 11 de septiembre de 2009", "Antes del 1 de enero de 2009", "Antes del 11 de septiembre de 2007"],
  "Los permisos de viajeros (D1, D1+E, D, D+E) expedidos antes del 11/09/2008 están exentos de la cualificación inicial.", "284", "art. 3.2")

# ---------------------------------------------------------------- REBT: circuitos
b = "rebt-circuitos"
q(b, "¿Cuántos circuitos tiene como mínimo una vivienda con electrificación básica?",
  "Cinco (C1 a C5)", ["Tres", "Cuatro", "Seis"],
  "La electrificación básica comprende los circuitos C1 a C5.", "rebt", "ITC-BT-25")
q(b, "¿Qué sección mínima de conductor y qué calibre de interruptor automático corresponden al circuito C1 de iluminación?",
  "1,5 mm² y 10 A", ["1,5 mm² y 16 A", "2,5 mm² y 10 A", "2,5 mm² y 16 A"],
  "C1 (puntos de luz): 1,5 mm² y automático de 10 A.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué sección mínima y calibre corresponden al circuito C2 de tomas de uso general?",
  "2,5 mm² y 16 A", ["1,5 mm² y 10 A", "4 mm² y 20 A", "6 mm² y 25 A"],
  "C2 (tomas de uso general): 2,5 mm², automático de 16 A y bases de 16 A 2p+T.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué sección mínima y calibre corresponden al circuito C3 de cocina y horno?",
  "6 mm² y 25 A", ["4 mm² y 20 A", "2,5 mm² y 16 A", "10 mm² y 32 A"],
  "C3 (cocina y horno): 6 mm², automático de 25 A y base de 25 A 2p+T.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué alimenta el circuito C4?",
  "Lavadora, lavavajillas y termo eléctrico",
  ["Cocina y horno", "Las tomas del baño y del cuarto de cocina", "La iluminación"],
  "C4 alimenta lavadora, lavavajillas y termo eléctrico.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué sección mínima y calibre corresponden al circuito C4?",
  "4 mm² y 20 A", ["2,5 mm² y 16 A", "6 mm² y 25 A", "1,5 mm² y 10 A"],
  "C4: 4 mm² y automático de 20 A. Cada toma individual puede conectarse con 2,5 mm² si parte de una caja de derivación de 4 mm².", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué circuito alimenta las bases de enchufe del cuarto de baño y del cuarto de cocina?",
  "C5", ["C2", "C3", "C4"],
  "C5 alimenta las tomas del baño y del cuarto de cocina: 2,5 mm² y automático de 16 A.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Cuál es la sensibilidad máxima de los interruptores diferenciales en una vivienda?",
  "30 mA", ["10 mA", "100 mA", "300 mA"],
  "El diferencial de la vivienda es de alta sensibilidad: 30 mA como máximo.", "rebt", "ITC-BT-25")
q(b, "¿Cuántos interruptores diferenciales hay que instalar, como mínimo, en función del número de circuitos?",
  "Uno por cada cinco circuitos", ["Uno por cada tres circuitos", "Uno por cada ocho circuitos", "Uno por vivienda, sea cual sea el número de circuitos"],
  "Se instala, como mínimo, un diferencial por cada cinco circuitos.", "rebt", "ITC-BT-25")
q(b, "¿Qué potencia mínima hay que prever en una vivienda con electrificación elevada?",
  "9.200 W", ["3.450 W", "5.750 W", "7.360 W"],
  "La electrificación elevada se prevé para una potencia no inferior a 9.200 W.", "rebt", "ITC-BT-10")
q(b, "¿Cuál es la previsión mínima de potencia de cualquier vivienda nueva, a 230 V?",
  "5.750 W", ["3.450 W", "7.360 W", "9.200 W"],
  "La previsión de potencia de una vivienda nueva no puede ser inferior a 5.750 W a 230 V.", "rebt", "ITC-BT-10, apdo. 2.2")
q(b, "¿Cuál de estas situaciones obliga a prever electrificación elevada?",
  "Una superficie útil superior a 160 m²",
  ["Que la vivienda tenga más de dos dormitorios", "Que la vivienda tenga garaje", "Que el edificio tenga más de tres plantas"],
  "Se aplica la elevada, entre otros casos, si la superficie útil supera 160 m², si hay calefacción eléctrica o aire acondicionado, si hay más electrodomésticos que en la básica o si hay recarga de vehículo eléctrico en una vivienda unifamiliar.", "rebt", "ITC-BT-10")
q(b, "¿Qué potencia máxima se prevé por circuito de calefacción (C8)?",
  "5.750 W", ["2.300 W", "3.450 W", "9.200 W"],
  "Cada circuito C8 de calefacción admite como máximo 5.750 W, con 6 mm² y automático de 25 A.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué potencia máxima se prevé por circuito de automatización (C11)?",
  "2.300 W", ["1.150 W", "3.450 W", "5.750 W"],
  "Cada circuito C11 de automatización admite como máximo 2.300 W, con 1,5 mm² y automático de 10 A.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué instrucción técnica regula la recarga del vehículo eléctrico en el circuito C13?",
  "ITC-BT-52", ["ITC-BT-10", "ITC-BT-25", "ITC-BT-27"],
  "El circuito C13, de recarga del vehículo eléctrico, remite a la ITC-BT-52.", "rebt", "ITC-BT-25")

# ---------------------------------------------------------------- REBT: conductores
b = "rebt-conductores"
q(b, "¿De qué color es el conductor neutro?",
  "Azul claro", ["Verde-amarillo", "Marrón", "Negro"],
  "El neutro se identifica con el azul claro.", "rebt", "ITC-BT-19, apdo. 2.2.4")
q(b, "¿De qué color es el conductor de protección?",
  "Verde-amarillo", ["Azul claro", "Gris", "Marrón"],
  "El conductor de protección es verde-amarillo.", "rebt", "ITC-BT-19, apdo. 2.2.4")
q(b, "¿Qué colores identifican los conductores de fase?",
  "Marrón o negro, y gris para una tercera fase",
  ["Azul claro y verde-amarillo", "Solo rojo", "Verde y blanco"],
  "Las fases son marrón o negro, y se puede usar gris para identificar una tercera fase.", "rebt", "ITC-BT-19, apdo. 2.2.4")
q(b, "¿Qué caída de tensión máxima se admite en cualquier circuito interior de una vivienda?",
  "Menos del 3 % de la tensión nominal", ["Menos del 1 %", "Menos del 5 %", "Menos del 10 %"],
  "En viviendas la caída de tensión debe ser menor del 3 % de la tensión nominal.", "rebt", "ITC-BT-19, apdo. 2.2.2")
q(b, "En un circuito de hasta 500 V (salvo muy baja tensión de seguridad), ¿qué resistencia de aislamiento mínima se exige?",
  "0,5 MΩ", ["0,25 MΩ", "1 MΩ", "5 MΩ"],
  "Con una tensión de ensayo de 500 V en corriente continua, la resistencia de aislamiento mínima es de 0,5 MΩ.", "rebt", "ITC-BT-19, apdo. 2.9, tabla 3")
q(b, "¿Con qué tensión continua se mide la resistencia de aislamiento en circuitos de hasta 500 V?",
  "500 V", ["230 V", "250 V", "1.000 V"],
  "La tensión de ensayo en corriente continua para circuitos de hasta 500 V (salvo MBTS y MBTP) es de 500 V.", "rebt", "ITC-BT-19, apdo. 2.9, tabla 3")
q(b, "Con conductores de fase de 10 mm², ¿qué sección tiene el conductor de protección?",
  "10 mm²", ["4 mm²", "6 mm²", "16 mm²"],
  "Para fases de hasta 16 mm² el conductor de protección tiene la misma sección que la fase.", "rebt", "ITC-BT-19, apdo. 2.3, tabla 2")
q(b, "Con conductores de fase de 25 mm², ¿qué sección tiene el conductor de protección?",
  "16 mm²", ["10 mm²", "12,5 mm²", "25 mm²"],
  "Para fases entre 16 y 35 mm² el conductor de protección es de 16 mm².", "rebt", "ITC-BT-19, apdo. 2.3, tabla 2")
q(b, "Con conductores de fase de 50 mm², ¿qué sección tiene el conductor de protección?",
  "25 mm²", ["16 mm²", "35 mm²", "50 mm²"],
  "Para fases de más de 35 mm², el conductor de protección tiene la mitad de la sección de la fase.", "rebt", "ITC-BT-19, apdo. 2.3, tabla 2")
q(b, "Un conductor de protección independiente que no lleva protección mecánica, con fases de hasta 16 mm², ¿qué sección mínima debe tener?",
  "4 mm²", ["1,5 mm²", "2,5 mm²", "6 mm²"],
  "Si no forma parte de la canalización de alimentación, el mínimo es de 2,5 mm² con protección mecánica y 4 mm² sin ella.", "rebt", "ITC-BT-19, apdo. 2.3, tabla 2")
q(b, "Como regla general, ¿qué sección debe tener el conductor neutro respecto a las fases?",
  "Como mínimo, la misma", ["La mitad", "Siempre mayor", "Cualquiera, mientras sea de cobre"],
  "El neutro debe tener como mínimo la sección de las fases, salvo que se justifique otra por cálculo.", "rebt", "ITC-BT-19, apdo. 2.2.2")

# ---------------------------------------------------------------- REBT: cuartos de baño
b = "rebt-banos"
q(b, "¿Qué comprende el volumen 0 de un cuarto de baño?",
  "El interior de la bañera o ducha", ["La franja de 0,6 m alrededor de la bañera", "Todo el cuarto de baño", "El espacio bajo la bañera accesible con herramienta"],
  "El volumen 0 es el interior de la bañera o ducha.", "rebt", "ITC-BT-27, apdo. 2.1.1")
q(b, "¿Qué comprende el volumen 1?",
  "Desde el plano superior del volumen 0 hasta 2,25 m de altura, alrededor de la bañera o ducha",
  ["El interior de la bañera", "Una franja de 0,6 m fuera de la bañera", "Todo el local, hasta el techo"],
  "El volumen 1 va desde el plano superior del volumen 0 hasta 2,25 m de altura.", "rebt", "ITC-BT-27, apdo. 2.1.2")
q(b, "¿Qué anchura tiene la franja del volumen 2, exterior al volumen 1?",
  "0,6 m", ["0,3 m", "1,2 m", "2,4 m"],
  "El volumen 2 es una franja exterior al volumen 1 de 0,6 m de anchura, hasta 2,25 m de altura.", "rebt", "ITC-BT-27, apdo. 2.1.3")
q(b, "¿Qué anchura tiene la franja del volumen 3, exterior al volumen 2?",
  "2,4 m", ["0,6 m", "1,2 m", "3 m"],
  "El volumen 3 es una franja exterior al volumen 2 de 2,4 m de anchura, hasta 2,25 m de altura.", "rebt", "ITC-BT-27, apdo. 2.1.4")
q(b, "¿Hasta qué altura llegan, en general, los volúmenes 1, 2 y 3 si el techo es más alto?",
  "2,25 m", ["2 m", "2,5 m", "3 m"],
  "Los volúmenes llegan hasta 2,25 m de altura. Si el techo es más alto, los volúmenes 2 y 3 se extienden hasta el techo o hasta 3 m, lo que sea menor.", "rebt", "ITC-BT-27, apdo. 2.1")
q(b, "¿Qué se admite en el volumen 0?",
  "Solo el cableado de los aparatos fijos allí situados, concebidos para ese volumen",
  ["Una toma de corriente con diferencial de 30 mA", "Interruptores de pared con grado IP44", "Cualquier aparato de clase II"],
  "En el volumen 0 no se permiten mecanismos como las tomas de corriente. Solo el cableado necesario para aparatos fijos concebidos para instalarse en él.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "¿Qué grado de protección IP se exige en el volumen 0?",
  "IPX7", ["IPX1", "IPX4", "IPX5"],
  "El volumen 0 exige IPX7. El volumen 1 exige IPX4 como regla general.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "¿Qué protección permite instalar una base de enchufe en el volumen 3?",
  "Interruptor automático con diferencial de 30 mA",
  ["Un fusible de 16 A", "Un diferencial de 300 mA", "Ninguna: está prohibido"],
  "En el volumen 3 se permiten bases de enchufe si están protegidas por transformador de aislamiento, MBTS o interruptor automático con diferencial de 30 mA.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "¿A qué tensión como máximo pueden alimentarse los interruptores MBTS admitidos en el volumen 1?",
  "12 V en corriente alterna o 30 V en corriente continua", ["24 V en corriente alterna", "50 V en corriente alterna", "230 V con diferencial de 30 mA"],
  "En el volumen 1 solo se admiten interruptores MBTS alimentados a 12 V ca o 30 V cc, con la fuente fuera de los volúmenes 0, 1 y 2.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "¿Qué debe unir la conexión equipotencial local suplementaria en un cuarto de baño?",
  "El conductor de protección con las canalizaciones metálicas (agua, desagües, calefacción) y las partes conductoras accesibles",
  ["Solo el grifo con el neutro", "El neutro con el conductor de fase", "No es necesaria si hay diferencial"],
  "Une el conductor de protección con las partes conductoras accesibles de los equipos de clase I y con las canalizaciones metálicas de agua, desagües, gas y calefacción, entre otras.", "rebt", "ITC-BT-27, apdo. 2.2")
q(b, "¿Qué resistencia de aislamiento mínima permite considerar aislada de la estructura una bañera metálica?",
  "100 kΩ", ["10 kΩ", "500 kΩ", "1 MΩ"],
  "Una bañera o ducha metálica se considera aislada de la estructura si su resistencia de aislamiento es de al menos 100 kΩ. Si no, es una parte conductora externa.", "rebt", "ITC-BT-27, apdo. 2.2")

# ---------------------------------------------------------------- v2: ampliación REBT (ITC-BT-25 tabla 1 y ITC-BT-27, contrastadas en dic. 2026)
b = "rebt-circuitos"
q(b, "¿Qué sección mínima y calibre corresponden al circuito C9 de aire acondicionado?",
  "6 mm² y 25 A", ["2,5 mm² y 16 A", "4 mm² y 20 A", "10 mm² y 32 A"],
  "C9: 6 mm², automático de 25 A y una potencia máxima de 5.750 W por circuito.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué sección mínima y calibre corresponden al circuito C10 de secadora?",
  "2,5 mm² y 16 A", ["1,5 mm² y 10 A", "4 mm² y 20 A", "6 mm² y 25 A"],
  "C10: 2,5 mm², automático de 16 A y una base de 16 A 2p+T.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué sección mínima y calibre corresponden al circuito C11 de automatización?",
  "1,5 mm² y 10 A", ["2,5 mm² y 16 A", "4 mm² y 20 A", "6 mm² y 25 A"],
  "C11: 1,5 mm² y automático de 10 A, con un máximo de 2.300 W por circuito.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Cuántos puntos de luz admite como máximo un circuito C1?",
  "30", ["10", "20", "40"],
  "C1 admite hasta 30 puntos de luz. Cada punto de luz se considera de 200 W.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Cuántas tomas de uso general admite como máximo un circuito C2?",
  "20", ["6", "12", "30"],
  "C2 admite hasta 20 tomas de 16 A 2p+T, y cada una cuenta con 3.450 W.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Cuántas tomas admite como máximo el circuito C5 del baño y del cuarto de cocina?",
  "6", ["2", "3", "20"],
  "C5 admite hasta 6 tomas de 16 A 2p+T. Si se superan, se añade otro circuito de tipo C5 (C12).", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué potencia prevista por toma se considera en el circuito C3 de cocina y horno?",
  "5.400 W", ["3.450 W", "5.750 W", "9.200 W"],
  "En C3 se prevén 5.400 W por toma, con base de 25 A 2p+T.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué diámetro exterior de tubo se prevé para el circuito C3?",
  "25 mm", ["16 mm", "20 mm", "32 mm"],
  "C3 lleva tubo de 25 mm. C1 y C11, 16 mm. C2, C4, C5 y C10, 20 mm.", "rebt", "ITC-BT-25, tabla 1")
q(b, "¿Qué circuito adicional se prevé cuando hay más de 20 tomas de uso general?",
  "C7, con las mismas características que C2", ["C6, igual que C1", "C9, de aire acondicionado", "C12, igual que C3"],
  "C7 es un circuito adicional de tipo C2: uno por cada 20 tomas de uso general o si la superficie útil supera 160 m².", "rebt", "ITC-BT-25")
q(b, "¿Cuándo se añade un circuito C6?",
  "Por cada 30 puntos de luz, como circuito adicional de tipo C1", ["Cuando hay calefacción eléctrica", "Cuando hay más de 20 tomas de uso general", "En toda vivienda de electrificación básica"],
  "C6 es un circuito adicional de tipo C1, que se prevé por cada 30 puntos de luz.", "rebt", "ITC-BT-25")

b = "rebt-banos"
q(b, "¿Qué grado IP se exige, con carácter general, en los volúmenes 1 y 2?",
  "IPX4", ["IPX1", "IPX5", "IPX7"],
  "IPX4 en los volúmenes 1 y 2. Por encima del nivel más alto de un difusor fijo basta IPX2, y en baños comunes con chorros de limpieza se exige IPX5.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "¿Qué condición debe cumplir un calentador de agua instalado en el volumen 1?",
  "Tener una protección diferencial adicional de 30 mA o menos", ["Estar alimentado a 230 V sin protección adicional", "Conectarse mediante una toma de corriente", "Tener un grado de protección IPX1"],
  "En el volumen 1 se admiten calentadores de agua, bombas de ducha y equipos de hidromasaje que cumplan su norma, con protección diferencial adicional de 30 mA o menos.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "¿Qué se exige para instalar una luminaria en el volumen 2?",
  "Que cumpla su norma y tenga protección diferencial de 30 mA o menos", ["Nada: es una zona sin restricciones", "Un diferencial de 300 mA", "Que sea de clase 0 y esté sin proteger"],
  "En el volumen 2 se admiten luminarias, ventiladores y calefactores que cumplan su norma, con protección diferencial de 30 mA o menos.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")
q(b, "En una ducha sin plato con difusor fijo, ¿qué radio tiene el volumen 0 alrededor del difusor?",
  "0,6 m", ["0,3 m", "1,2 m", "2,4 m"],
  "Con difusor fijo, el volumen 0 llega a 0,6 m de radio alrededor del difusor. Con difusor móvil, a 1,2 m de la toma de agua de la pared.", "rebt", "ITC-BT-27, apdo. 2.1.1")
q(b, "¿Se consideran barreras para separar volúmenes los falsos techos y las mamparas?",
  "No", ["Sí, las mamparas", "Sí, los falsos techos", "Solo si son de vidrio"],
  "El REBT indica que los falsos techos y las mamparas no se consideran barreras para separar volúmenes.", "rebt", "ITC-BT-27, apdo. 2.1")
q(b, "¿Qué mecanismos se admiten en el volumen 2?",
  "Interruptores o bases MBTS con la fuente fuera de los volúmenes 0, 1 y 2, y bloques de alimentación de afeitadoras",
  ["Cualquier base de 16 A con diferencial de 30 mA", "Solo interruptores de 230 V", "Ninguno"],
  "En el volumen 2 solo se admiten interruptores o bases MBTS con la fuente de alimentación fuera de los volúmenes 0, 1 y 2, y bloques de alimentación de afeitadoras conformes a su norma.", "rebt", "ITC-BT-27, apdo. 2.3, tabla 1")

# ---------------------------------------------------------------- CDL (EE. UU.): horas de servicio, 49 CFR Parte 395
q('cdl-horas', 'Un conductor de vehículo de carga lleva 10 horas seguidas fuera de servicio. ¿Cuántas horas puede conducir antes de necesitar otro descanso de 10 horas?',
  '11 horas', ['10 horas', '12 horas', '14 horas'],
  'Tras 10 o más horas consecutivas fuera de servicio puede conducir hasta 11 horas. Al llegar a ese límite debe volver a descansar 10 horas seguidas.', "hos", '49 CFR 395.3')
q('cdl-horas', '¿Qué debe hacer un conductor de carga que ha llegado a las 11 horas de conducción?',
  'Estar 10 horas consecutivas fuera de servicio antes de volver a conducir', ['Hacer una pausa de 30 minutos y seguir conduciendo', 'Descansar 8 horas y continuar', 'Esperar 24 horas completas'],
  'Con 11 horas de conducción, el conductor necesita 10 horas consecutivas fuera de servicio, o su equivalente, antes de volver a conducir.', "hos", '49 CFR 395.3')
q('cdl-horas', '¿Cuándo empieza a contar la ventana de 14 horas?',
  'Cuando el conductor empieza cualquier tipo de trabajo', ['Cuando arranca el motor por primera vez', 'Cuando sale con la mercancía cargada', 'A las 00:00 de cada día'],
  'La ventana de 14 horas empieza al iniciar cualquier trabajo, no solo al conducir. El tiempo en servicio, aunque no conduzca, también transcurre dentro de la ventana.', "hos", '49 CFR 395.3')
q('cdl-horas', 'Un conductor pasa 3 horas cargando y después empieza a conducir. ¿Esa carga cuenta dentro de la ventana de 14 horas?',
  'Sí: la ventana empezó cuando comenzó a trabajar', ['No: la ventana solo empieza cuando se conduce', 'Solo si la carga dura más de 4 horas', 'Solo si la carga se paga aparte'],
  'La ventana arranca con cualquier trabajo. Esas 3 horas de carga ya han gastado parte de las 14.', "hos", '49 CFR 395.3')
q('cdl-horas', '¿Qué ocurre cuando se pasa la hora 14 de la ventana?',
  'No se puede conducir hasta tener otras 10 horas consecutivas fuera de servicio o su equivalente', ['Se puede conducir hasta completar las 11 horas', 'Se puede conducir 2 horas más sin ninguna condición', 'Se puede conducir si se hace antes una pausa de 30 minutos'],
  'Pasada la hora 14 no se puede conducir hasta tener otras 10 horas consecutivas fuera de servicio, o su equivalente. Que queden horas de las 11 no lo evita.', "hos", '49 CFR 395.3')
q('cdl-horas', '¿Tras cuántas horas acumuladas de conducción exige la norma una pausa de 30 minutos?',
  '8 horas', ['4 horas', '6 horas', '11 horas'],
  'Hace falta una pausa de 30 minutos después de 8 horas acumuladas de conducción.', "hos", '49 CFR 395.3')
q('cdl-horas', '¿Cómo puede cumplirse la pausa de 30 minutos?',
  'En un solo bloque seguido, en servicio sin conducir, fuera de servicio o en la litera', ['Sumando varios descansos cortos hasta llegar a 30 minutos', 'Solo fuera de servicio', 'Solo en la litera con el motor apagado'],
  'Puede ser en servicio sin conducir, fuera de servicio o en la litera, pero debe ser un bloque seguido: los periodos cortos no se suman.', "hos", '49 CFR 395.3')
q('cdl-limites', '¿Qué se limita con las reglas de 60 horas en 7 días y de 70 horas en 8 días?',
  'El total de horas en servicio en un periodo móvil de 7 u 8 días consecutivos', ['Solo las horas de conducción de cada día', 'Las horas fuera de servicio de cada mes', 'El número de pausas de 30 minutos por semana'],
  'Son límites sobre el total de horas en servicio en un periodo móvil. Al llegar al límite, el conductor puede hacer otras tareas, pero no puede conducir.', "hos", '49 CFR 395.3')
q('cdl-limites', '¿Qué efecto tiene un descanso de 34 horas consecutivas o más, el llamado reinicio de 34 horas?',
  'Reinicia el cálculo del límite de 60 o 70 horas', ['Reinicia el límite de 11 horas de conducción del día', 'Elimina la ventana de 14 horas durante una semana', 'Da derecho a conducir 24 horas seguidas'],
  'Con 34 o más horas consecutivas fuera de servicio o en la litera, o una combinación de ambas, se reinicia el cálculo de 60 o 70 horas.', "hos", '49 CFR 395.3')
q('cdl-limites', '¿Es obligatorio hacer el reinicio de 34 horas?',
  'No, es opcional', ['Sí, cada 7 días', 'Sí, cada 8 días', 'Sí, cada vez que se hace una pausa de 30 minutos'],
  'El reinicio es opcional: sirve para recuperar horas del límite de 60 o 70, pero la norma no lo impone.', "hos", '49 CFR 395.3')
q('cdl-limites', 'En la modalidad de litera 7/3, ¿qué se combina?',
  'Al menos 7 horas seguidas en la litera y hasta 3 horas fuera de servicio o como pasajero, hasta sumar 10 horas como mínimo', ['Al menos 7 horas de conducción y 3 de descanso', 'Dos periodos cualesquiera de 5 horas fuera de servicio', '3 horas en la litera y 7 fuera de servicio, sin mínimo en la litera'],
  'La modalidad 7/3 combina al menos 7 horas consecutivas en la litera con hasta 3 horas fuera de servicio o como pasajero en un vehículo en marcha, hasta un total de al menos 10 horas.', "hos", '49 CFR 395.1')
q('cdl-limites', '¿Cuántas horas más de conducción permite la norma en condiciones adversas imprevistas?',
  'Hasta 2 horas más', ['Hasta 1 hora más', 'Hasta 4 horas más', 'Ninguna: esa excepción no existe'],
  'En condiciones adversas imprevistas puede conducirse hasta 2 horas más de las que se habrían podido conducir en condiciones normales, y la ventana de 14 horas se amplía también hasta 2 horas.', "hos", '49 CFR 395.1')
q('cdl-limites', '¿Cuenta el atasco habitual de hora punta como condición adversa?',
  'No: la condición tiene que ser imprevista', ['Sí, en cualquier ciudad', 'Sí, si dura más de una hora', 'Solo si el vehículo lleva ELD'],
  'El tráfico de hora punta es rutinario, no imprevisto, así que no justifica ampliar los límites.', "hos", '49 CFR 395.1')
q('cdl-limites', 'En la excepción de trayecto corto para conductores con CDL, ¿qué radio de trabajo se exige?',
  '150 millas aéreas (172,6 millas terrestres) desde el lugar habitual de presentación', ['50 millas aéreas desde el lugar de presentación', '100 millas aéreas desde el lugar de presentación', '250 millas terrestres desde el lugar de presentación'],
  'El conductor debe operar dentro de un radio de 150 millas aéreas de su lugar habitual de presentación al trabajo y quedar liberado del trabajo en un plazo de 14 horas consecutivas.', "hos", '49 CFR 395.1(e)(1)')
q('cdl-limites', 'Con esa excepción de trayecto corto, ¿se exige la pausa de 30 minutos?',
  'No', ['Sí, tras 8 horas de conducción', 'Sí, pero de 15 minutos', 'Sí, tras 11 horas de conducción'],
  'El conductor sigue limitado a 11 horas de conducción, pero la pausa de 30 minutos no se le aplica.', "hos", '49 CFR 395.1(e)(1)')
q('cdl-limites', '¿Qué dispositivo debe usar la mayoría de los conductores obligados a llevar registro de horas de servicio?',
  'Un dispositivo de registro electrónico (ELD)', ['Un tacógrafo analógico de disco', 'Una libreta manuscrita, siempre', 'Cualquier aplicación de navegación GPS'],
  'La mayoría de los conductores obligados a llevar registro de horas deben usar un ELD. Los movimientos dentro del patio se anotan como servicio sin conducción.', "hos", '49 CFR Parte 395')
q('cdl-limites', '¿Cuándo cuenta el uso personal de un vehículo comercial como tiempo fuera de servicio?',
  'Cuando la empresa ha liberado al conductor de todo trabajo y de toda responsabilidad de trabajar', ['Siempre que el camión vaya vacío', 'Siempre que el conductor lo decida él solo', 'Siempre que no supere las 11 horas de conducción'],
  'Solo cuenta como tiempo fuera de servicio si el conductor está liberado de todo trabajo y de toda responsabilidad de trabajar por parte de la empresa de transporte.', "hos", '49 CFR Parte 395')


# ------------------------------------------------------------------ Permiso B (España): primer test de normas
q('permiso-b-velocidad', 'En una calle con un único carril por sentido y sin ninguna señal que cambie el límite, ¿cuál es la velocidad máxima genérica?',
  '30 km/h', ['20 km/h', '40 km/h', '50 km/h'],
  'Desde la reforma del artículo 50 del Reglamento General de Circulación, el límite genérico es de 30 km/h en las vías urbanas con un único carril por sentido.', "rd970", 'art. 50 RGC')
q('permiso-b-velocidad', '¿Cuál es el límite genérico de velocidad en una vía urbana con dos o más carriles por sentido?',
  '50 km/h', ['30 km/h', '40 km/h', '60 km/h'],
  'En las vías urbanas con dos o más carriles por sentido de circulación, el límite genérico es de 50 km/h.', "rd970", 'art. 50 RGC')
q('permiso-b-velocidad', '¿Cuál es el límite genérico en una calle de plataforma única, donde calzada y acera están a la misma altura y sin separación?',
  '20 km/h', ['10 km/h', '30 km/h', '40 km/h'],
  'Las vías con plataforma única de calzada y acera tienen un límite genérico de 20 km/h.', "rd970", 'art. 50 RGC')
q('permiso-b-velocidad', 'Para saber si una calle es de 30 o de 50 km/h, ¿se cuentan los carriles reservados al transporte público?',
  'No, esos carriles no se cuentan', ['Sí, todos los carriles cuentan por igual', 'Solo se cuentan si el autobús pasa a menudo', 'Solo se cuentan en las calles de más de 4 carriles'],
  'La norma excluye del cómputo los carriles reservados para determinados usuarios o para el transporte público. Por eso una calle de un carril general y un carril bus se trata como de un único carril por sentido.', "rd970", 'art. 50 RGC')
q('permiso-b-velocidad', '¿Puede un ayuntamiento fijar en una calle un límite distinto del genérico?',
  'Sí, con la señalización específica', ['No, el límite urbano es el mismo en toda España', 'Sí, sin necesidad de señalizarlo', 'Solo la DGT puede cambiarlo'],
  'Los municipios pueden rebajar los límites genéricos con señalización específica. En las vías con un carril por sentido también pueden subirlos hasta 50 km/h, siempre señalizándolo.', "rd970", 'art. 50 RGC')
q('permiso-b-velocidad', 'Sin señales que digan otra cosa, ¿cuál es la velocidad máxima de un turismo en autopista o autovía?',
  '120 km/h', ['100 km/h', '110 km/h', '130 km/h'],
  'En autopistas y autovías el límite genérico para turismos es de 120 km/h.', "dgtvel", 'abr. 2019')
q('permiso-b-velocidad', 'Sin señales que digan otra cosa, ¿cuál es la velocidad máxima de un turismo en una carretera convencional?',
  '90 km/h', ['80 km/h', '100 km/h', '110 km/h'],
  'El límite genérico en carretera convencional es de 90 km/h para turismos. El titular de la vía puede fijar un límite distinto con señalización.', "dgtvel", 'abr. 2019')

q('permiso-b-alcohol', 'Con carácter general, ¿a partir de qué tasa de alcohol en aire espirado se supera el límite?',
  'Más de 0,25 mg/l', ['Más de 0,15 mg/l', 'Más de 0,35 mg/l', 'Más de 0,50 mg/l'],
  'La tasa general máxima es de 0,25 mg/l en aire espirado y de 0,5 g/l en sangre.', "alc", 'art. 20 RGC')
q('permiso-b-alcohol', 'Con carácter general, ¿a partir de qué tasa de alcohol en sangre se supera el límite?',
  'Más de 0,5 g/l', ['Más de 0,3 g/l', 'Más de 0,8 g/l', 'Más de 1,0 g/l'],
  'Para el conductor en general, la tasa en sangre no puede superar 0,5 g/l.', "alc", 'art. 20 RGC')
q('permiso-b-alcohol', 'Para los conductores noveles y profesionales, ¿cuál es el límite en aire espirado?',
  'Más de 0,15 mg/l', ['Más de 0,25 mg/l', 'Más de 0,05 mg/l', 'Más de 0,30 mg/l'],
  'Los noveles y los profesionales tienen un límite más bajo: 0,15 mg/l en aire espirado y 0,3 g/l en sangre.', "alc", 'art. 20 RGC')
q('permiso-b-alcohol', 'Para los conductores noveles y profesionales, ¿cuál es el límite en sangre?',
  'Más de 0,3 g/l', ['Más de 0,5 g/l', 'Más de 0,1 g/l', 'Más de 0,2 g/l'],
  'Los noveles y los profesionales no pueden superar 0,3 g/l en sangre, frente a 0,5 g/l del conductor en general.', "alc", 'art. 20 RGC')
q('permiso-b-alcohol', '¿Con cuántos puntos parte, en general, un permiso de conducir?',
  '12 puntos', ['8 puntos', '10 puntos', '15 puntos'],
  'En general se parte con un saldo de 12 puntos.', "pxp", 'saldo inicial')
q('permiso-b-alcohol', '¿Con cuántos puntos parte un conductor novel?',
  '8 puntos', ['12 puntos', '10 puntos', '6 puntos'],
  'Los noveles parten de 8 puntos y pasan a tener 12 tras 2 años sin cometer infracciones que conlleven pérdida de puntos.', "pxp", 'conductores noveles')
q('permiso-b-alcohol', 'Un conductor con el saldo inicial de 12 puntos pasa 3 años sin perder puntos. ¿Cuántos puntos tiene entonces?',
  '14 puntos', ['12 puntos', '13 puntos', '15 puntos'],
  'A los 3 años sin infracciones que resten puntos se suman 2 puntos al saldo inicial, hasta 14.', "pxp", 'bonificación a los 3 años')
q('permiso-b-alcohol', '¿Cuál es el máximo de puntos que puede llegar a tener un conductor?',
  '15 puntos', ['12 puntos', '14 puntos', '20 puntos'],
  'Tras otros 3 años sin infracciones se suma un punto más, y el total llega a 15, que es el máximo.', "pxp", 'saldo máximo')

q('permiso-b-averias', '¿Desde qué fecha es obligatoria la baliza V-16 conectada?',
  'Desde el 1 de enero de 2026', ['Desde el 1 de enero de 2024', 'Desde el 1 de julio de 2025', 'Desde el 1 de enero de 2027'],
  'La V-16 conectada es obligatoria desde el 1 de enero de 2026.', "v16", 'nota de prensa, nov. 2025')
q('permiso-b-averias', '¿Qué señal sustituye a los triángulos de preseñalización?',
  'La baliza V-16 conectada', ['El chaleco reflectante colocado en la calzada', 'Solo las luces de emergencia del vehículo', 'Una linterna naranja a mano'],
  'La V-16 conectada es el único medio legal de señalizar un vehículo inmovilizado. Los triángulos dejaron de ser el medio de señalización.', "v16", 'nota de prensa, nov. 2025')
q('permiso-b-averias', '¿Dónde debe colocarse la V-16?',
  'En la parte más alta posible del vehículo', ['A 50 metros del vehículo, sobre la calzada', 'Dentro del habitáculo, en el salpicadero', 'En el suelo, junto a una rueda'],
  'Debe colocarse en la parte más alta posible del vehículo. Si no es posible, como en autobuses y camiones, puede ponerse en la puerta del conductor.', "v16", 'nota de prensa, nov. 2025')
q('permiso-b-averias', 'No llevar la V-16 es una infracción. ¿De qué tipo es y cuánto se sanciona?',
  'Leve, con 80 euros', ['Grave, con 200 euros', 'Grave, con 500 euros', 'Muy grave, con 1.000 euros'],
  'No llevar la V-16 es una infracción leve que se sanciona con 80 euros, la misma cantidad que por no llevar los triángulos.', "v16", 'nota de prensa, nov. 2025')


# ------------------------------------------------------------------ Permiso B: ampliación (prioridad, señales, multas e ITV)
q('permiso-b-prioridad', 'En un cruce sin señalizar, ¿a quién debes ceder el paso con carácter general?',
  'A quien llega por tu derecha', ['A quien llega por tu izquierda', 'Al vehículo de mayor tamaño', 'A quien circula por la vía más ancha'],
  'La regla general en un cruce sin señalizar es ceder el paso a los vehículos que se aproximan por la derecha.', "dgtint", 'cruce sin señalizar')
q('permiso-b-prioridad', 'Dentro de una glorieta, sin ninguna señal que diga otra cosa, ¿quién tiene la prioridad?',
  'Quienes ya circulan por ella', ['Quienes se incorporan por la derecha', 'Quien llegue antes a la entrada', 'El vehículo más grande'],
  'La prioridad es de los que ya están dentro de la glorieta. Quien se incorpora debe cederles el paso, incluso deteniéndose si hace falta. En la glorieta no rige la regla de prioridad a la derecha.', "dgtglor", 'prioridad')
q('permiso-b-prioridad', 'Para entrar en una glorieta, ¿por qué carril se accede, siempre que esté libre y sea posible?',
  'Por el carril derecho', ['Por el carril izquierdo', 'Por el carril central', 'Por el que prefiera el conductor'],
  'Para acceder a una glorieta es obligatorio hacerlo por el carril derecho siempre que esté libre y sea posible.', "dgtglor", 'carril de entrada')
q('permiso-b-prioridad', 'Como norma general, ¿por qué carril se sale de una glorieta?',
  'Por el carril exterior derecho', ['Por el carril interior', 'Por el carril que esté más libre', 'Por el más cercano a la salida, sea cual sea'],
  'La norma obliga a salir por el carril exterior derecho, para evitar la maniobra de cruzar desde un carril interior. Hay que señalizar la salida.', "dgtglor", 'carril de salida')

q('permiso-b-senales', 'Un agente de tráfico te hace una indicación que contradice lo que marca un semáforo. ¿A quién obedeces?',
  'Al agente', ['Al semáforo', 'A la señal vertical más cercana', 'A lo que hagan los demás vehículos'],
  'Las órdenes de los agentes de la circulación van primero y se obedecen inmediatamente. Después van las señales circunstanciales y de balizamiento, los semáforos, las señales verticales y las marcas viales.', "dgtsen", 'orden de prevalencia')
q('permiso-b-senales', 'Una señal vertical y una marca vial se contradicen. ¿Cuál prevalece?',
  'La señal vertical', ['La marca vial', 'La que lleve menos tiempo instalada', 'La que permita mayor velocidad'],
  'En el orden de prevalencia las señales verticales van antes que las marcas viales.', "dgtsen", 'orden de prevalencia')
q('permiso-b-senales', 'Dos señales del mismo grupo se contradicen. ¿Cuál debes obedecer?',
  'La más restrictiva', ['La más permisiva', 'La que esté a la derecha', 'La de mayor tamaño'],
  'Cuando dos señales del mismo grupo se contradicen, hay que obedecer siempre la más restrictiva.', "dgtsen", 'orden de prevalencia')
q('permiso-b-senales', 'En un tramo de obras, ¿de qué color es el fondo de las señales verticales provisionales?',
  'Amarillo', ['Naranja', 'Blanco', 'Rojo'],
  'En la señalización de obras las señales verticales provisionales tienen el fondo amarillo, y las marcas viales se pintan también de amarillo.', "man1", 'apartado 8, señalización de obras')
q('permiso-b-senales', 'En una autovía, ¿de qué color son el fondo y las letras de los carteles de destino?',
  'Fondo azul y letras blancas', ['Fondo verde y letras blancas', 'Fondo blanco y letras negras', 'Fondo amarillo y letras negras'],
  'En autopistas y autovías los carteles tienen fondo azul y caracteres blancos.', "man1", 'apartado 1.2.4.2')
q('permiso-b-senales', 'En una carretera convencional, ¿de qué color son el fondo y las letras de los carteles de destino?',
  'Fondo blanco y letras negras', ['Fondo azul y letras blancas', 'Fondo verde y letras blancas', 'Fondo amarillo y letras negras'],
  'En las carreteras convencionales los carteles tienen fondo blanco y caracteres negros.', "man1", 'apartado 1.2.4.2')

q('permiso-b-sanciones', 'En términos generales, ¿cuánto se multa una infracción grave?',
  '200 euros', ['100 euros', '300 euros', '500 euros'],
  'Según la DGT, las infracciones graves se sancionan con 200 euros y algunas suponen pérdida de puntos.', "dgtmul", 'tipos de infracciones')
q('permiso-b-sanciones', 'En términos generales, ¿cuánto se multa una infracción muy grave?',
  '500 euros', ['200 euros', '300 euros', '100 euros'],
  'Según la DGT, las infracciones muy graves se sancionan con 500 euros y siempre suponen pérdida de puntos.', "dgtmul", 'tipos de infracciones')
q('permiso-b-sanciones', '¿Las infracciones leves restan puntos?',
  'No, y se multan con hasta 100 euros', ['Sí, 1 punto', 'Sí, 2 puntos', 'Solo si te multan dos veces en un año'],
  'Las infracciones leves se multan con hasta 100 euros y no suponen pérdida de puntos.', "dgtmul", 'tipos de infracciones')
q('permiso-b-sanciones', '¿Cuánto cuesta usar el móvil al volante?',
  '200 euros', ['100 euros', '500 euros', '1.000 euros'],
  'Usar el móvil al volante se sanciona con 200 euros y entre 3 y 6 puntos.', "dgtmul", 'móvil al volante')
q('permiso-b-sanciones', '¿Cuántos puntos se pueden perder por usar el móvil al volante?',
  'De 3 a 6 puntos, según el caso', ['Ninguno: es una infracción leve', 'Siempre 2 puntos', 'De 8 a 10 puntos'],
  'Además de los 200 euros de multa, el uso del móvil resta entre 3 y 6 puntos.', "dgtmul", 'móvil al volante')
q('permiso-b-sanciones', '¿Cuántos puntos se pierden por no usar el cinturón de seguridad o el sistema de retención infantil?',
  '4 puntos', ['2 puntos', '3 puntos', '6 puntos'],
  'No usar el cinturón o los sistemas de retención infantil se sanciona con 200 euros y 4 puntos.', "dgtmul", 'cinturón y SRI')
q('permiso-b-sanciones', '¿A los cuántos años de su matriculación debe pasar un turismo la primera ITV?',
  'A los 4 años', ['A los 2 años', 'A los 3 años', 'A los 5 años'],
  'La primera inspección de un turismo es a los 4 años de la matriculación.', "itv", 'RD 920/2017')
q('permiso-b-sanciones', 'Un turismo de entre 4 y 10 años de antigüedad, ¿cada cuánto pasa la ITV?',
  'Cada 2 años', ['Cada año', 'Cada 3 años', 'Cada 4 años'],
  'Hasta los 10 años de antigüedad, la ITV de un turismo se pasa cada 2 años.', "itv", 'RD 920/2017')
q('permiso-b-sanciones', 'Un turismo de más de 10 años, ¿cada cuánto pasa la ITV?',
  'Cada año', ['Cada 2 años', 'Cada 6 meses', 'Cada 3 años'],
  'A partir de los 10 años de antigüedad, la ITV de un turismo es anual.', "itv", 'RD 920/2017')
