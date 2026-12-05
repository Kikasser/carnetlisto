# -*- coding: utf-8 -*-
"""Guías ilustradas de CarnetListo. Solo datos contrastados con las fuentes (dic. 2026).

Marcadores: [[u:pagina]] -> URL de la página · [[t:bloque]] -> URL del test.
"""

def table(head, rows, keep=True, cls=""):
    h = "".join("<th>%s</th>" % c for c in head)
    r = "".join("<tr>" + "".join("<td>%s</td>" % c for c in row) + "</tr>" for row in rows)
    return '<div class="tbl-wrap"><table class="tbl keep %s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, h, r)

def faq(items):
    return "".join("<details><summary>%s</summary><p>%s</p></details>" % (q, a) for q, a in items)

def svg_day():
    s, x0 = 30, 20
    X = lambda h: x0 + h * s
    segs = [(0, 4.5, "cap", "Conducción", "4 h 30"), (4.5, 5.25, "yel", "Pausa", "45 min"), (5.25, 9.75, "cap", "Conducción", "4 h 30"),
            (9.75, 13, "gray", "Otras tareas", "hasta 3 h 15"), (13, 24, "rest", "Descanso diario", "11 h")]
    out = ['<svg class="fig-svg" viewBox="0 0 760 170" role="img" aria-label="Esquema de un día: conducción 4 horas 30, pausa de 45 minutos, conducción 4 horas 30, otras tareas y descanso diario de 11 horas">']
    for a, b, c, name, dur in segs:
        out.append('<rect class="f-%s" x="%.1f" y="52" width="%.1f" height="44"/>' % (c, X(a), (b - a) * s))
        cx = X((a + b) / 2)
        out.append('<text class="t-name" x="%.1f" y="40" text-anchor="middle">%s</text>' % (cx, name))
        out.append('<text class="t-dur" x="%.1f" y="118" text-anchor="middle">%s</text>' % (cx, dur))
    out.append('<line class="axis" x1="%d" y1="130" x2="%d" y2="130"/>' % (X(0), X(24)))
    for h in range(0, 25, 3):
        out.append('<line class="axis" x1="%d" y1="126" x2="%d" y2="134"/><text class="t-ax" x="%d" y="152" text-anchor="middle">%d h</text>' % (X(h), X(h), X(h), h))
    out.append("</svg>")
    return "".join(out)

def svg_volumes():
    m, ox, oy = 60, 29, 20
    W, H = int(7.7 * m), int(6.7 * m)
    v2x, v2y = ox + int(2.4 * m), oy + int(2.4 * m)
    v2w, v2h = W - 2 * int(2.4 * m), H - 2 * int(2.4 * m)
    bx, by = v2x + int(0.6 * m), v2y + int(0.6 * m)
    bw, bh = int(1.7 * m), int(0.7 * m)
    y = by + bh // 2
    o = ['<svg class="fig-svg" viewBox="0 0 520 450" role="img" aria-label="Planta de un baño con los volúmenes 0, 1, 2 y 3 alrededor de la bañera: el volumen 2 es una franja de 0,6 metros y el 3 una franja de 2,4 metros">']
    o.append('<rect class="v3" x="%d" y="%d" width="%d" height="%d" rx="6"/>' % (ox, oy, W, H))
    o.append('<rect class="v2" x="%d" y="%d" width="%d" height="%d" rx="4"/>' % (v2x, v2y, v2w, v2h))
    o.append('<rect class="v1" x="%d" y="%d" width="%d" height="%d" rx="3"/>' % (bx, by, bw, bh))
    o.append('<rect class="v0" x="%d" y="%d" width="%d" height="%d" rx="2"/>' % (bx + 4, by + 4, bw - 8, bh - 8))
    o.append('<text class="t-big" x="%d" y="%d" text-anchor="middle">0</text>' % (bx + bw // 2, by + bh // 2 + 6))
    o.append('<text class="t-big" x="%d" y="%d" text-anchor="middle">2</text>' % (v2x + v2w // 2, v2y + 24))
    o.append('<text class="t-big" x="%d" y="%d" text-anchor="middle">3</text>' % (ox + W // 2, oy + 60))
    # cotas
    o.append('<line class="dim" x1="%d" y1="%d" x2="%d" y2="%d"/>' % (ox, y, bx, y))
    for x in (ox, v2x, bx):
        o.append('<line class="dim" x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x, y - 6, x, y + 6))
    o.append('<text class="t-dim" x="%d" y="%d" text-anchor="middle">2,4 m</text>' % ((ox + v2x) // 2, y - 8))
    o.append('<text class="t-dim" x="%d" y="%d" text-anchor="middle">0,6 m</text>' % ((v2x + bx) // 2, y + 20))
    o.append('<text class="t-dim" x="%d" y="%d" text-anchor="middle">Bañera 1,7 × 0,7 m (ejemplo)</text>' % (bx + bw // 2, by + bh + 22))
    o.append("</svg>")
    return "".join(o)

def svg_cap():
    o = ['<svg class="fig-svg" viewBox="0 0 760 140" role="img" aria-label="Ejemplo de reparto de 35 horas de formación continua en cinco bloques de 7 horas, uno por año">']
    o.append('<path class="brace" d="M20 30 V20 H740 V30"/><text class="t-name" x="380" y="14" text-anchor="middle">35 horas en 5 años</text>')
    for i in range(5):
        x = 20 + i * 148
        o.append('<rect class="f-yel" x="%d" y="44" width="136" height="48" rx="6"/><text class="t-big" x="%d" y="76" text-anchor="middle">7 h</text><text class="t-dur" x="%d" y="116" text-anchor="middle">Año %d</text>' % (x, x + 68, x + 68, i + 1))
    o.append("</svg>")
    return "".join(o)

SWATCH = ('<ul class="swatches">'
          '<li><span class="swc sw-blue"></span><b>Neutro</b><span>Azul claro</span></li>'
          '<li><span class="swc sw-gy"></span><b>Protección</b><span>Verde-amarillo</span></li>'
          '<li><span class="swc sw-brown"></span><b>Fase</b><span>Marrón</span></li>'
          '<li><span class="swc sw-black"></span><b>Fase</b><span>Negro</span></li>'
          '<li><span class="swc sw-grey"></span><b>Tercera fase</b><span>Gris</span></li></ul>')

DAY_CAPTION = ("Ejemplo orientativo con un descanso diario de 11 horas: quedan hasta 13 horas entre descansos para conducir, hacer pausas y otras tareas. "
               "Solo la conducción cuenta para los límites de 9 o 10 horas.")

GUIDES = []

GUIDES.append(dict(
    slug="guia-tiempos-conduccion-descansos", cert="cap", test="cap-conduccion", sources=["561"],
    related=["guia-tacografo-tarjetas", "guia-formacion-continua-cap"],
    h1="Tiempos de conducción y descansos: tabla resumen",
    ttl="Tiempos de conducción y descansos: tabla resumen del Reglamento 561/2006",
    desc="Tabla con los límites de conducción diaria, semanal y bisemanal, las pausas y los descansos, con un esquema de un día y el artículo de cada regla.",
    lead="Los límites del Reglamento (CE) 561/2006 en una sola página: cuánto se puede conducir, cuándo parar y cuánto descansar.",
    body="<h2>Los límites de un vistazo</h2>" + table(
        ["Regla", "Valor", "Detalle", "Artículo"],
        [["Conducción diaria", "9 horas", "Ampliable a 10 horas, como máximo dos veces por semana", "art. 6"],
         ["Conducción semanal", "56 horas", "Máximo en una semana", "art. 6"],
         ["Conducción en dos semanas", "90 horas", "En dos semanas consecutivas. No es el doble del límite semanal", "art. 6"],
         ["Pausa", "45 minutos", "Tras 4,5 horas de conducción", "art. 7"],
         ["Pausa fraccionada", "15 + 30 minutos", "Primero 15 y después 30, en ese orden", "art. 7"],
         ["Descanso diario normal", "11 horas", "Consecutivas", "art. 8"],
         ["Descanso diario reducido", "9 horas", "Hasta tres veces entre dos descansos semanales", "art. 8"],
         ["Descanso diario fraccionado", "3 h + 9 h", "Suma al menos 12 horas", "art. 8"],
         ["Descanso semanal normal", "45 horas", "No puede tomarse en la cabina del vehículo", "art. 8"],
         ["Descanso semanal reducido", "24 horas", "Se compensa antes del final de la tercera semana, unido a otro descanso de al menos 9 horas", "art. 8"],
         ["Inicio del descanso semanal", "Seis períodos de 24 h", "Como máximo, contados desde el final del descanso semanal anterior", "art. 8"]]) +
    '<h2>Un día de ejemplo</h2><figure class="fig">' + svg_day() + '<figcaption>' + DAY_CAPTION + '</figcaption></figure>' +
    "<h2>Dudas frecuentes</h2>" + faq([
        ("¿Puede dividirse la pausa de 45 minutos?", "Sí. Se hace una primera parte de al menos 15 minutos y una segunda de al menos 30. El orden contrario no vale."),
        ("¿El límite de 90 horas es la suma de dos semanas de 56?", "No. En dos semanas consecutivas el máximo es de 90 horas, que es menos que el doble de 56."),
        ("¿Dónde se toma el descanso semanal normal?", "No en la cabina. Debe hacerse en un alojamiento adecuado, con instalaciones para dormir y sanitarias, que paga la empresa."),
        ("¿Qué es un descanso semanal reducido?", "Uno de al menos 24 horas, en lugar de 45. La diferencia se compensa con un descanso equivalente antes del final de la tercera semana, unido a otro de al menos 9 horas."),
        ("¿Cuánto me queda antes de parar?", "Usa la <a href=\"[[u:calculadora-pausas]]\">calculadora de pausas y conducción diaria</a>.")]) +
    '<p class="small">Fuente: resumen oficial de la UE sobre tiempos de conducción y descanso, que explica el Reglamento (CE) 561/2006. Comprobado en dic. 2026.</p>'))

GUIDES.append(dict(
    slug="guia-circuitos-vivienda-rebt", cert="rebt", test="rebt-circuitos", sources=["rebt"],
    related=["guia-colores-conductores-rebt", "guia-volumenes-bano-rebt"],
    h1="Circuitos de una vivienda según el REBT: tabla C1 a C13",
    ttl="Circuitos de una vivienda según el REBT: tabla C1 a C13 con secciones y calibres",
    desc="Tabla de la ITC-BT-25 con la potencia, el interruptor automático, la sección y el tubo de cada circuito, y una calculadora de los circuitos que necesita tu vivienda.",
    lead="Qué circuitos lleva una vivienda, con qué sección de cable y qué automático. Con la tabla de la ITC-BT-25 y una calculadora orientativa.",
    body="<h2>Tabla de circuitos</h2>" + table(
        ["Circuito", "Destino", "Potencia por toma", "Automático", "Sección mínima", "Tubo", "Máximo"],
        [["C1", "Iluminación", "200 W por punto de luz", "10 A", "1,5 mm²", "16 mm", "30 puntos de luz"],
         ["C2", "Tomas de uso general", "3.450 W", "16 A", "2,5 mm²", "20 mm", "20 tomas"],
         ["C3", "Cocina y horno", "5.400 W", "25 A", "6 mm²", "25 mm", "2 tomas"],
         ["C4", "Lavadora, lavavajillas y termo", "3.450 W", "20 A", "4 mm² (1)", "20 mm", "3 tomas"],
         ["C5", "Baño y cuarto de cocina", "3.450 W", "16 A", "2,5 mm²", "20 mm", "6 tomas"],
         ["C8", "Calefacción", "Hasta 5.750 W por circuito", "25 A", "6 mm²", "25 mm", "—"],
         ["C9", "Aire acondicionado", "Hasta 5.750 W por circuito", "25 A", "6 mm²", "25 mm", "—"],
         ["C10", "Secadora", "3.450 W", "16 A", "2,5 mm²", "20 mm", "1 toma"],
         ["C11", "Automatización", "Hasta 2.300 W por circuito", "10 A", "1,5 mm²", "16 mm", "—"],
         ["C13", "Recarga de vehículo eléctrico", "Según ITC-BT-52", "Según ITC-BT-52", "2,5 mm²", "20 mm", "3 tomas"]]) +
    '<p class="small">Tensión de referencia de 230 V. La sección corresponde a dos conductores más tierra, con aislamiento de PVC bajo tubo empotrado. Otros cables o formas de instalación pueden exigir otras secciones.<br>(1) En C4 cada toma puede conectarse con 2,5 mm² derivado de una caja con 4 mm².<br>C6, C7 y C12 no tienen fila propia: son circuitos adicionales de tipo C1, C2 y C3, C4 o C5.</p>'
    "<h2>Electrificación básica o elevada</h2>"
    "<p>La básica lleva los circuitos C1 a C5 y se prevé para una potencia no inferior a 5.750 W. La elevada se prevé para una potencia no inferior a 9.200 W y añade los circuitos que correspondan. Se aplica la elevada, entre otros casos, con una superficie útil superior a 160 m², con calefacción eléctrica o aire acondicionado, con automatización, con recarga de vehículo eléctrico en una vivienda unifamiliar o con una previsión importante de electrodomésticos.</p>"
    "<h2>Calcula los circuitos de tu vivienda</h2>"
    '<form class="tool" id="circ-tool" novalidate><div class="fields">'
    '<div><label for="c-sup">Superficie útil (m²)</label><input id="c-sup" type="number" min="20" max="500" value="90" inputmode="numeric"></div>'
    '<div><label for="c-luz">Puntos de luz</label><input id="c-luz" type="number" min="1" max="200" value="25" inputmode="numeric"></div>'
    '<div><label for="c-tom">Tomas de uso general</label><input id="c-tom" type="number" min="1" max="200" value="12" inputmode="numeric"></div></div>'
    '<fieldset class="checks"><legend>¿Tienes o prevés…?</legend>'
    '<label class="chk"><input type="checkbox" id="c-cal"> Calefacción eléctrica</label>'
    '<label class="chk"><input type="checkbox" id="c-aire"> Aire acondicionado</label>'
    '<label class="chk"><input type="checkbox" id="c-sec"> Secadora independiente</label>'
    '<label class="chk"><input type="checkbox" id="c-aut"> Automatización</label>'
    '<label class="chk"><input type="checkbox" id="c-ve"> Recarga de vehículo eléctrico</label></fieldset>'
    '<div class="out" id="circ-out" aria-live="polite"></div></form>'
    '<div class="note warn"><strong>Resultado orientativo.</strong> No sustituye a la memoria técnica ni al proyecto de un instalador o técnico competente.</div>'
    "<h2>Diferenciales</h2>"
    "<p>El diferencial de una vivienda es de alta sensibilidad: 30 mA como máximo. Se instala como mínimo uno por cada cinco circuitos.</p>"
    "<h2>Dudas frecuentes</h2>" + faq([
        ("¿Qué son C6, C7 y C12?", "Circuitos adicionales. C6 es de tipo C1 y se prevé por cada 30 puntos de luz. C7 es de tipo C2 y se prevé por cada 20 tomas de uso general o con más de 160 m² de superficie útil. C12 es de tipo C3, C4 o C5 cuando se prevén circuitos adicionales de esos usos."),
        ("¿Por qué C4 pide 4 mm² y un automático de 20 A?", "Porque alimenta a la vez lavadora, lavavajillas y termo. Cada toma puede conectarse con 2,5 mm² si se deriva de una caja con conductor de 4 mm²."),
        ("¿Dónde está la recarga del vehículo eléctrico?", "En C13, que remite a la ITC-BT-52 para la potencia, el tipo de base y el calibre del automático.")]) +
    '<p class="small">Fuente: ITC-BT-25 (tabla 1) e ITC-BT-10 del Real Decreto 842/2002. Valores contrastados en dic. 2026 con una reproducción del texto.</p>'))

GUIDES.append(dict(
    slug="guia-colores-conductores-rebt", cert="rebt", test="rebt-conductores", sources=["rebt"],
    related=["guia-circuitos-vivienda-rebt", "guia-volumenes-bano-rebt"],
    h1="Colores de los conductores y sección del conductor de protección",
    ttl="Colores de los conductores y sección del conductor de protección (REBT)",
    desc="Colores de neutro, protección y fases según la ITC-BT-19, tabla de la sección del conductor de protección y una calculadora rápida.",
    lead="Neutro, protección y fases se distinguen por el color. Y el conductor de protección tiene su propia regla de sección.",
    body="<h2>Colores de identificación</h2>" + SWATCH +
    "<p>El neutro es azul claro, el conductor de protección verde-amarillo y las fases marrón o negro. El gris puede usarse para identificar una tercera fase.</p>"
    "<h2>Sección del conductor de protección</h2>" + table(
        ["Sección de las fases (S)", "Sección del conductor de protección"],
        [["S de hasta 16 mm²", "Igual que la fase (S)"], ["S entre 16 y 35 mm²", "16 mm²"], ["S de más de 35 mm²", "La mitad de la fase (S/2)"]]) +
    "<p>Un conductor de protección independiente, que no forma parte de la canalización de alimentación, tiene como mínimo 2,5 mm² si lleva protección mecánica y 4 mm² si no la lleva.</p>"
    "<h2>Calcula la sección del conductor de protección</h2>"
    '<form class="tool" id="pe-tool" novalidate><div class="fields"><div><label for="pe-s">Sección de las fases</label><select id="pe-s">'
    + "".join('<option value="%s"%s>%s mm²</option>' % (v, " selected" if v == "25" else "", t) for v, t in
              [("1.5", "1,5"), ("2.5", "2,5"), ("4", "4"), ("6", "6"), ("10", "10"), ("16", "16"), ("25", "25"), ("35", "35"), ("50", "50")]) +
    '</select></div></div><div class="out" id="pe-out" aria-live="polite"></div></form>'
    "<h2>Otras cifras de la ITC-BT-19</h2>"
    "<ul><li>Caída de tensión en cualquier circuito interior de una vivienda: menos del 3 % de la tensión nominal.</li>"
    "<li>Resistencia de aislamiento en circuitos de hasta 500 V (salvo muy baja tensión de seguridad): al menos 0,5 MΩ, con una tensión de ensayo de 500 V en corriente continua.</li>"
    "<li>Sección del neutro: como mínimo, la de las fases, salvo que se justifique otra por cálculo.</li></ul>"
    "<h2>Dudas frecuentes</h2>" + faq([
        ("¿Se puede usar el azul claro para otra cosa?", "Esta guía recoge solo su uso como neutro. Si dudas en una instalación concreta, consulta la ITC-BT-19 completa."),
        ("¿Y si las fases son de 35 mm²?", "Entra en el tramo entre 16 y 35 mm²: el conductor de protección es de 16 mm²."),
        ("¿Y con 50 mm²?", "Más de 35 mm²: la mitad de la fase, es decir, 25 mm².")]) +
    '<p class="small">Fuente: ITC-BT-19 del Real Decreto 842/2002 (apdos. 2.2 y 2.3 y tablas 2 y 3). Valores contrastados en dic. 2026 con una reproducción del texto.</p>'))

GUIDES.append(dict(
    slug="guia-volumenes-bano-rebt", cert="rebt", test="rebt-banos", sources=["rebt"],
    related=["guia-circuitos-vivienda-rebt", "guia-colores-conductores-rebt"],
    h1="Volúmenes del cuarto de baño: qué se puede instalar en cada uno",
    ttl="Volúmenes del cuarto de baño según el REBT: qué instalar en cada uno",
    desc="Esquema en planta de los volúmenes 0, 1, 2 y 3 de un baño y tabla de la ITC-BT-27 con el grado IP, los mecanismos y los aparatos admitidos en cada uno.",
    lead="El REBT divide el baño en cuatro volúmenes alrededor de la bañera o la ducha. Cuanto más cerca del agua, más restricciones.",
    body="<h2>Los cuatro volúmenes en planta</h2><figure class=\"fig\">" + svg_volumes() + "</figure>"
    '<ul class="vol-legend"><li><span class="vsw s0"></span><b>Volumen 0.</b> Interior de la bañera o ducha.</li>'
    '<li><span class="vsw s1"></span><b>Volumen 1.</b> Sobre el volumen 0 y alrededor de la bañera o ducha, hasta 2,25 m de altura.</li>'
    '<li><span class="vsw s2"></span><b>Volumen 2.</b> Franja de 0,6 m fuera del volumen 1, hasta 2,25 m de altura.</li>'
    '<li><span class="vsw s3"></span><b>Volumen 3.</b> Franja de 2,4 m fuera del volumen 2, hasta 2,25 m de altura.</li></ul>'
    "<p>Si el techo es más alto que 2,25 m, el espacio sobre los volúmenes 2 y 3 hasta el techo, o hasta 3 m si es menor, cuenta como volumen 2 y 3 respectivamente. Los falsos techos y las mamparas no se consideran barreras para separar volúmenes.</p>"
    "<h2>Qué se admite en cada volumen</h2>" + table(
        ["Volumen", "Grado IP", "Mecanismos", "Otros aparatos fijos"],
        [["0", "IPX7", "No permitidos", "Solo los concebidos para ese volumen. El cableado se limita a alimentarlos"],
         ["1", "IPX4 (IPX2 por encima del nivel más alto de un difusor fijo)", "Solo interruptores MBTS a 12 V ca o 30 V cc, con la fuente fuera de los volúmenes 0, 1 y 2",
          "Aparatos MBTS de hasta 12 V ca o 30 V cc. Calentadores de agua, bombas de ducha y equipos de hidromasaje con diferencial de 30 mA o menos"],
         ["2", "IPX4 (IPX2 por encima del nivel más alto de un difusor fijo)", "Interruptores o bases MBTS con la fuente fuera de los volúmenes 0, 1 y 2, y bloques de alimentación de afeitadoras",
          "Lo del volumen 1 y, además, luminarias, ventiladores y calefactores con diferencial de 30 mA o menos"],
         ["3", "IPX5 en baños comunes donde pueda haber chorros de limpieza", "Bases protegidas por transformador de aislamiento, MBTS o automático con diferencial de 30 mA o menos",
          "Aparatos con esas mismas protecciones"]]) +
    '<p class="small">En baños comunes donde puedan producirse chorros durante la limpieza se exige IPX5 en los volúmenes 1, 2 y 3. En el volumen 1, también en los equipos de bañeras de hidromasaje.</p>'
    "<h2>Ducha sin plato</h2>"
    "<p>El volumen 0 queda limitado por el suelo y un plano horizontal a 0,05 m sobre él. Con difusor móvil, llega a 1,2 m de radio de la toma de agua de la pared. Con difusor fijo, a 0,6 m de radio alrededor del difusor.</p>"
    "<h2>Conexión equipotencial</h2>"
    "<p>Debe haber una conexión equipotencial local suplementaria que una el conductor de protección con las partes conductoras accesibles de los equipos de clase I y con las canalizaciones metálicas. Una bañera o ducha metálica se considera parte conductora externa salvo que esté aislada, lo que se acepta con una resistencia de aislamiento de al menos 100 kΩ.</p>"
    "<h2>Dudas frecuentes</h2>" + faq([
        ("¿Puedo poner un enchufe en el baño?", "En los volúmenes 0, 1 y 2 no, salvo bases MBTS o bloques de afeitadoras en el volumen 2. En el volumen 3 sí, con transformador de aislamiento, MBTS o automático con diferencial de 30 mA o menos."),
        ("¿Qué es MBTS?", "Muy baja tensión de seguridad. En el volumen 1 se admite a 12 V en corriente alterna o 30 V en corriente continua."),
        ("¿La mampara separa los volúmenes?", "No. El REBT indica que los falsos techos y las mamparas no se consideran barreras para separar volúmenes.")]) +
    '<p class="small">Fuente: ITC-BT-27 del Real Decreto 842/2002 (apdos. 2.1, 2.2 y 2.3, tabla 1). Valores contrastados en dic. 2026 con una reproducción del texto. Las medidas de bañeras con pared o mampara están en las figuras de la norma, que no se reproducen aquí.</p>'))

GUIDES.append(dict(
    slug="guia-formacion-continua-cap", cert="cap", test="cap-formacion", sources=["284"],
    related=["guia-tiempos-conduccion-descansos", "guia-tacografo-tarjetas"],
    h1="CAP: cualificación inicial, formación continua y tarjeta",
    ttl="CAP: cualificación inicial, formación continua y tarjeta (Real Decreto 284/2021)",
    desc="Horas de la cualificación inicial, cuándo hay que hacer la formación continua de 35 horas, vigencia de la tarjeta y a quién exime la norma.",
    lead="Cuántas horas, cada cuánto y a quién afecta: lo esencial del Real Decreto 284/2021 sobre el CAP.",
    body="<h2>Lo esencial de un vistazo</h2>" + table(
        ["Concepto", "Valor", "Artículo"],
        [["Cualificación inicial ordinaria", "280 horas de curso, más el examen", "art. 5.1"],
         ["Cualificación inicial acelerada", "140 horas de curso, más el examen", "art. 6.1"],
         ["Plazo para superar el examen", "Un año desde que termina el curso", "art. 16.1"],
         ["Formación continua", "35 horas, al menos cada cinco años", "art. 7"],
         ["Fraccionamiento de la formación continua", "Períodos de al menos 7 horas dentro del mismo año natural", "art. 7.2"],
         ["Validez del certificado", "Sin plazo fijo, pero depende de hacer la formación continua", "art. 3.1"],
         ["Vigencia de la tarjeta de cualificación", "Cinco años", "art. 20.1"]]) +
    "<h2>Un reparto posible de la formación continua</h2><figure class=\"fig\">" + svg_cap() +
    "<figcaption>Ejemplo: cinco bloques de 7 horas, uno por año natural. La norma exige 35 horas cada cinco años y permite fraccionarlas en períodos de al menos 7 horas dentro del mismo año.</figcaption></figure>"
    "<h2>Quién está exento de la cualificación inicial</h2>"
    "<ul><li>Permisos C, C+E, C1 y C1+E expedidos antes del 11 de septiembre de 2009.</li><li>Permisos D, D+E, D1 y D1+E expedidos antes del 11 de septiembre de 2008.</li></ul>"
    "<p>La exención es de la cualificación inicial. Quien no tenga una tarjeta vigente debe hacer la formación continua.</p>"
    '<div class="note"><strong>Reforma reciente.</strong> El Real Decreto 487/2026, publicado en el BOE el 18 de junio de 2026, modifica el 284/2021: permite impartir parte de la cualificación inicial por aula virtual y endurece el control de asistencia. Consulta el texto para la fecha de entrada en vigor. <a href="[[u:normativa]]">Ver normativa y fuentes</a></div>'
    "<h2>Dudas frecuentes</h2>" + faq([
        ("¿Caduca el CAP?", "El certificado no tiene un plazo fijo, pero solo se mantiene si haces la formación continua. La que caduca a los cinco años es la tarjeta de cualificación."),
        ("¿Puedo hacer las 35 horas de una vez?", "Sí. También puedes repartirlas en períodos de al menos 7 horas dentro del mismo año natural."),
        ("¿Cuánto tiempo tengo para aprobar el examen?", "Un año desde que terminas el curso de cualificación inicial.")]) +
    '<p class="small">Fuente: Real Decreto 284/2021 (arts. 3, 5, 6, 7, 16 y 20). Comprobado en dic. 2026. Las fechas de convocatoria y los exámenes los gestiona cada comunidad autónoma: consulta <a href="[[u:convocatorias]]">dónde mirar las convocatorias</a>.</p>'))

GUIDES.append(dict(
    slug="guia-tacografo-tarjetas", cert="cap", test="cap-tacografo", sources=["165"],
    related=["guia-tiempos-conduccion-descansos", "guia-formacion-continua-cap"],
    h1="Tacógrafo: tarjetas, validez e inspecciones",
    ttl="Tacógrafo: tarjetas, validez e inspecciones (Reglamento 165/2014)",
    desc="Los cuatro tipos de tarjeta del tacógrafo, validez de la del conductor, tarjeta temporal, inspecciones periódicas y conservación de registros.",
    lead="Qué tarjetas existen, cuánto duran y cada cuánto se inspecciona el aparato, según el Reglamento (UE) 165/2014.",
    body="<h2>Las cuatro tarjetas</h2>" + table(
        ["Tarjeta", "Para qué sirve"],
        [["Conductor", "Identifica al conductor y guarda los datos de su actividad"],
         ["Control", "Identifica al agente de control y le da acceso a los datos"],
         ["Empresa", "Identifica a la empresa de transporte y le da acceso a los datos de sus vehículos"],
         ["Taller", "Identifica al personal del taller autorizado para comprobar, calibrar y activar el tacógrafo"]]) +
    "<h2>Plazos y cifras</h2>" + table(
        ["Concepto", "Valor", "Artículo"],
        [["Validez de la tarjeta de conductor", "Cinco años como máximo", "art. 26.6"],
         ["Tarjeta de conductor temporal", "Hasta 185 días", "art. 26.4"],
         ["Inspecciones periódicas del tacógrafo", "Al menos una vez cada dos años", "art. 23.1"],
         ["Conservación de registros por la empresa", "Al menos un año después de su uso", "art. 33.2"]]) +
    "<h2>Dudas frecuentes</h2>" + faq([
        ("¿Quién hace las inspecciones periódicas?", "Talleres autorizados, al menos una vez cada dos años."),
        ("¿Existe una tarjeta de pasajero?", "No. Las tarjetas del tacógrafo son cuatro: conductor, control, empresa y taller."),
        ("¿Y qué tiempos registra el tacógrafo?", "Los de conducción y descanso que fija el Reglamento (CE) 561/2006. Mira la <a href=\"[[u:guia-tiempos-conduccion-descansos]]\">tabla resumen</a>.")]) +
    '<p class="small">Fuente: Reglamento (UE) 165/2014, texto original de 2014. Parte de su articulado se ha modificado después: usamos solo los datos que seguimos viendo vigentes y conviene contrastarlos con la versión consolidada. Comprobado en dic. 2026.</p>'))

BY_SLUG = {g["slug"]: g for g in GUIDES}
