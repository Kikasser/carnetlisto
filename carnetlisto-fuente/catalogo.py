# -*- coding: utf-8 -*-
"""Catálogo país -> carnet de CarnetListo.

Idea: cada pregunta se apoya en una norma, y cada norma tiene un ÁMBITO:
  UE  -> reglamentos europeos: aplican en los Estados miembros.
  ES  -> normas españolas.
Un país ve las preguntas cuyo ámbito le corresponde. Para añadir un país con contenido propio:
  1) añade su ámbito en SCOPE_OF_SRC (por ejemplo "MX") y las fuentes en build.py (SRC);
  2) escribe las preguntas con esas fuentes (preguntas.py);
  3) pon live=True y sus scopes en COUNTRIES. El selector y los perfiles se adaptan solos.
Los países sin contenido verificado aparecen como «todavía no» y no generan páginas vacías.
"""

SCOPE_OF_SRC = {"561": "UE", "165": "UE", "284": "ES", "rebt": "ES", "hos": "US", "rd970": "ES", "dgtvel": "ES", "alc": "ES", "pxp": "ES", "v16": "ES", "dgtint": "ES", "dgtglor": "ES", "dgtsen": "ES", "man1": "ES", "dgtmul": "ES", "itv": "ES"}
SCOPE_LABEL = {"ES": "Solo España", "UE": "Norma UE", "US": "Solo EE. UU."}

# Permisos de conducir. Las categorías de España y de la UE están armonizadas (Directiva 2006/126/CE).
# id: sin signos, se usa en enlaces · name: cómo se escribe · cert: test relacionado (el CAP se apoya en los permisos C y D).
def _lic(id, name, desc, cert=None):
    return dict(id=id, name=name, desc=desc, cert=cert)

_EU_LICS = [
    _lic("AM", "AM", "Ciclomotores y cuadriciclos ligeros"),
    _lic("A1", "A1", "Motos de hasta 125 cm³ y 11 kW"),
    _lic("A2", "A2", "Motos de hasta 35 kW"),
    _lic("A", "A", "Motos sin límite de potencia"),
    _lic("B", "B", "Turismos de hasta 3.500 kg y 8 plazas más el conductor"),
    _lic("BE", "B+E", "Turismo con remolque de más de 750 kg"),
    _lic("C1", "C1", "Camiones de 3.500 a 7.500 kg", "cap"),
    _lic("C1E", "C1+E", "Camión C1 con remolque", "cap"),
    _lic("C", "C", "Camiones de más de 3.500 kg", "cap"),
    _lic("CE", "C+E", "Camión con remolque", "cap"),
    _lic("D1", "D1", "Autobuses de hasta 16 plazas más el conductor", "cap"),
    _lic("D1E", "D1+E", "Autobús D1 con remolque", "cap"),
    _lic("D", "D", "Autobuses de más de 8 plazas", "cap"),
    _lic("DE", "D+E", "Autobús con remolque", "cap"),
]
# En España el permiso B tiene un primer test (normas de circulación). En el resto de la UE todavía no.
_ES_LICS = [dict(l, cert="pb") if l["id"] == "B" else l for l in _EU_LICS]
_US_LICS = [
    _lic("CDL", "CDL (licencia comercial)", "Vehículos comerciales; sus clases A, B y C dependen del peso y del tipo de vehículo", "cdl"),
    _lic("NC", "Licencia no comercial", "La define cada estado"),
]

# code: código interno · badge: texto corto de la ficha · live: hay tests · scopes: ámbitos que ve
COUNTRIES = [
    dict(code="ES", badge="ES", name="España", live=True, scopes=["ES", "UE"], lics=_ES_LICS),
    dict(code="UE", badge="UE", name="Otro país de la UE", live=True, scopes=["UE"], lics=_EU_LICS),
    dict(code="US", badge="US", name="Estados Unidos (en español)", live=True, scopes=["US"], lics=_US_LICS),
    dict(code="MX", badge="MX", name="México", live=False, scopes=[]),
    dict(code="AR", badge="AR", name="Argentina", live=False, scopes=[]),
    dict(code="CO", badge="CO", name="Colombia", live=False, scopes=[]),
    dict(code="CL", badge="CL", name="Chile", live=False, scopes=[]),
    dict(code="PE", badge="PE", name="Perú", live=False, scopes=[]),
    dict(code="XX", badge="+", name="Otro país", live=False, scopes=[]),
]

# Cómo se llama y qué incluye cada carnet. «by_country» sustituye el texto en un país concreto.
CERT_INFO = {
    "cap": dict(name="CAP de conductores", desc="Conductores profesionales de mercancías y viajeros: conducción y descansos, tacógrafo y formación del CAP.",
                by_country={"UE": dict(name="Conductor profesional (normas UE)",
                                       desc="Tiempos de conducción, descansos y tacógrafo. La formación y los exámenes del CAP son nacionales y no están incluidos.")}),
    "cdl": dict(name="CDL de conductores de carga (EE. UU.)", desc="Horas de servicio de los conductores de vehículos de carga: conducción, ventana de 14 horas, pausas y límites de 60/70 horas.", by_country={}),
    "pb": dict(name="Permiso B: normas de circulación", desc="Test del permiso B con lo ya verificado: velocidad, prioridad y glorietas, señales, alcohol, puntos, multas, ITV y baliza V-16. No es el examen teórico completo.", by_country={}),
    "rebt": dict(name="REBT de baja tensión", desc="Instalador de baja tensión: circuitos de la vivienda, conductores y cuartos de baño.", by_country={}),
}
