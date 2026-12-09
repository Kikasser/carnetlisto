# CarnetListo: sitio estático para Cloudflare Pages

Simulador de tests con la norma delante, en español: CAP de conductores (España y UE), REBT de baja tensión (España), CDL de EE. UU. (horas de servicio) y un primer test del permiso B de España (normas de circulación). HTML, CSS y JavaScript sin dependencias, sin servidor y sin APIs de pago. 102 preguntas originales, cada una con explicación, fuente, artículo y fecha de comprobación (dic. 2026), y 6 guías ilustradas.

El nombre «CarnetListo» es provisional y no se ha comprobado como marca ni como dominio.

## Qué hay en esta carpeta

| Carpeta | Para qué |
|---|---|
| `carnetlisto/` | El sitio ya generado. Es lo que se sube a Cloudflare Pages. |
| `carnetlisto-fuente/` | El generador (`build.py`), las preguntas (`preguntas.py`), el catálogo de países (`catalogo.py`), las guías (`guias.py`) y los recursos (`static/`). |

## Publicar en Cloudflare Pages

1. Genera el sitio con tu dominio (necesita Python 3, sin instalar nada más):
   `cd carnetlisto-fuente && python3 build.py --mode prod --domain https://TU-DOMINIO.es --out ../carnetlisto`
2. En Cloudflare Pages crea un proyecto con «Direct Upload» y sube la carpeta `carnetlisto/`. También sirve conectarlo a un repositorio de Git con esa carpeta como directorio de salida y sin comando de build.
3. Conecta tu dominio propio al proyecto. Las URLs son sin extensión (`/cap`, `/rebt`, `/cdl`).

Límites del plan gratuito de Pages: 20.000 archivos y 25 MiB por archivo. El sitio ocupa menos de 1 MB.

## Países, carnets y perfiles

- La portada pide el país y el carnet. Se guardan en el navegador, en un **perfil local**. Cada perfil tiene su propio progreso, racha y fecha de examen. Se pueden crear hasta 6 (`/perfil`) y pasar a otro dispositivo con una copia descargable. **No hay cuentas ni servidor**: una cuenta con sincronización necesitaría un backend (por ejemplo, Cloudflare Workers con D1), una revisión del RGPD y de la política de privacidad, y no está hecha.
- Cada norma tiene un ámbito: `UE` (reglamentos 561/2006 y 165/2014), `ES` (RD 284/2021 y REBT) y `US` (49 CFR Parte 395). Cada país ve las preguntas de su ámbito. España ve ES y UE; «Otro país de la UE», solo UE; Estados Unidos, solo US. Un visitante sin perfil lo ve todo.
- Las páginas se generan siempre completas (para buscadores y sin JavaScript) y el navegador oculta lo que no aplica al perfil. Las páginas de un ámbito que no corresponde al perfil muestran un aviso.
- **Permisos de conducir**: el selector ofrece las categorías de cada país (`_EU_LICS`, `_ES_LICS` y `_US_LICS` en `catalogo.py`). España y «Otro país de la UE» usan las armonizadas de la UE (AM, A1, A2, A, B, B+E, C1, C1+E, C, C+E, D1, D1+E, D, D+E). EE. UU. tiene CDL y «Licencia no comercial» (las clases A, B y C del CDL dependen del peso y no se detallan, porque no se han contrastado con 49 CFR 383.91). **Tests de permisos**: solo hay un primer test del **permiso B de España** (`/permiso-b`, 38 preguntas originales en 6 bloques: velocidad, prioridad y glorietas, señales (solo texto, sin imágenes), alcohol y puntos, multas e ITV, y baliza V-16; no es el examen teórico de la DGT) y el CAP para las categorías C y D. Del resto de permisos, nada todavía: se guardan en el perfil y la portada ofrece «Pedir este test» (`contacto#pedir=ES-A`). Para añadir otro test de permiso: crea sus bloques y preguntas con una fuente verificada (`BLOCKS`, `preguntas.py`), declara el carnet en `CERTS`, `CERT_INFO` y, si su URL difiere, en `CERT_PAGE`, y pon su clave en `cert=` de `_lic(...)`. Las categorías de Latinoamérica no se han incluido porque no se han verificado.
- **Permiso B, fuentes (comprobadas en dic. 2026)**: límites urbanos 20/30/50 (RD 970/2020, art. 50 RGC), 120 y 90 km/h (DGT, abr. 2019), tasas de alcohol (art. 20 RGC, según el argumentario de la DGT de dic. 2023), puntos (12, 8 para noveles, máximo 15; página de la DGT) y V-16 obligatoria desde el 1-1-2026 (nota de prensa de la DGT de nov. 2025); prioridad y glorietas, orden de prevalencia de señales, multas, móvil y cinturón (páginas de la DGT) y colores de señales de obras y carteles (DGT, Manual I de 2024); periodicidad de la ITV (RD 920/2017, según la revista de la DGT). Los datos de velocidad en carretera proceden de artículos de la DGT de 2018 y 2019 y no se han contrastado con el texto consolidado del BOE. Las normas de tráfico cambian a menudo: revísalas antes de ampliar o de cambiar de año.
- **Banco español de permiso B (RGC)**: `carnetlisto-fuente/international/permit_banks/es/b.tsv` tiene 250 preguntas de tres opciones, ligadas a un artículo del Reglamento General de Circulación y solo en español (no pasan por la traducción automática). Las últimas tandas (alcohol y drogas, semáforos, marcas viales, señales verticales, peatones, distancias, emergencias y ciclistas) se redactaron a partir de una copia no oficial del texto (papelea.com), porque el BOE bloquea la lectura automática, y de la reforma del Real Decreto 518/2026 (BOE-A-2026-13889, en vigor desde el 1-10-2026): **contrástalas con el BOE antes de publicar** y retira las que hayan cambiado. Esa reforma modificó muchos artículos (peatones, adelantamiento a ciclistas, cascos, patinetes, arcenes, túneles…); otros bancos del proyecto (`preguntas.py` y los datos del portal por país) pueden conservar contenido anterior a ella y conviene revisarlos. Para ampliarlo, añade filas al TSV (columnas `id`, `tema`, `articulo` numérico, `pregunta`, `correcta`, `alternativa1`, `alternativa2`, `explicacion`; el primer tema distinto crea un bloque nuevo y su primera palabra debe ser única) y ejecuta `tools/validate.py`.
- Los países sin contenido verificado (México, Argentina, Colombia, Chile, Perú y «Otro país») salen como «todavía no» y llevan a `contacto#pedir=XX`. No se generan páginas vacías: AdSense las trata como contenido de poco valor.
- **Añadir un país o un carnet**: 1) añade la norma en `SRC` (`build.py`) y su ámbito en `SCOPE_OF_SRC` (`catalogo.py`); 2) crea los bloques en `BLOCKS` y las preguntas en `preguntas.py`; 3) define el país (`live=True`, `scopes`) y el carnet (`CERT_INFO`, y `CERTS` en `build.py`); 4) añade el color en `style.css` (`--clave`, `.cert.clave`, `.pick.clave`). El selector y los perfiles se adaptan solos.
- **URLs si algún día hay varios mercados**: España en la raíz (`/cap`) y los demás países en subcarpetas (`/mx/…`), con `hreflang`. Hoy solo hay un mercado, así que no se ha añadido.
- **Consentimiento de anuncios**: el país que elige el usuario no sustituye a su ubicación real. El mensaje de consentimiento de Google depende de dónde se conecta. No uses el país elegido para decidir si pides consentimiento.

## RPM por país: lo que se sabe y lo que no

- No hay una cifra oficial y pública de RPM por país para webs. Las que circulan en blogs y agencias son anecdóticas y no citan fuente. Úsalas solo como orden de magnitud.
- El patrón se repite en todas: EE. UU., Reino Unido, Canadá, Australia, Alemania, Suiza y los países nórdicos pagan más; España, bastante menos; Latinoamérica, menos aún. El informe usaba índices propios (EE. UU. 0,90; Alemania y Suiza 0,80; Reino Unido 0,74; España 0,55; España y Latinoamérica 0,36). Son estimaciones, no mediciones: confirma con tus propios datos de AdSense.
- **Cubierto ahora**: España; «Otro país de la UE» (incluye países de RPM alto, pero en español); EE. UU. en español, con las horas de servicio de conductores de carga.
- **No cubierto**: Reino Unido, Alemania, Países Bajos, Irlanda, Suiza, países nórdicos, Canadá y Australia. Necesitan una edición en inglés o alemán y las normas de cada país. Las 22 preguntas de la UE se pueden traducir, porque los reglamentos son los mismos. Es el siguiente paso con más potencial.
- Latinoamérica sigue como «todavía no»: RPM bajo y normas propias sin verificar.

## Antes de publicar: campos pendientes

- **Páginas legales** (`aviso-legal`, `privacidad`, `cookies`, `contacto`): al generar, añade `--titular "…" --nif "…" --domicilio "…" --email "…"`. Mientras falte alguno, verás campos amarillos y un aviso «Borrador». Revisa los textos con un profesional: son una plantilla, no asesoramiento jurídico.
- **Dominio**: se usa en `canonical`, `sitemap.xml`, `robots.txt` y la imagen para redes (`/img/og.png`) al generar con `--domain`.
- **Revisión de las preguntas**: están contrastadas con las fuentes, pero **no las ha revisado un formador acreditado**. Hazlo antes de ampliar el banco.

## AdSense: cómo dejarlo listo

El sitio sale **sin anuncios**. No se carga ningún script de Google hasta que lo actives.

1. Con dominio propio y las páginas legales completas, solicita el alta del sitio en AdSense.
2. Edita `ads.txt` (quita la almohadilla y pon tu ID `pub-…`).
3. En AdSense, activa «Privacidad y mensajes» (consentimiento para el EEE, Reino Unido y Suiza). El pie de página ya trae el botón «Preferencias de publicidad», que aparece cuando activas los anuncios.
4. Con el sitio aprobado, edita `config/ads-config.js`: `enabled: true`, tu `client` (`ca-pub-…`) y el ID numérico de cada bloque (`home`, `cert`, `block`, `results`, `tool`, `guide`). No hace falta regenerar.

Colocación ya resuelta, pensando en las políticas de AdSense:

- Los anuncios solo van en páginas con contenido propio (portada, certificaciones, bloques, guías, calculadora) y en el resultado del test, junto al desglose y las explicaciones.
- Nunca entre una pregunta y su respuesta, ni en la pantalla de preguntas.
- Cada hueco reserva su espacio (sin saltos de maquetación) y lleva la etiqueta «Publicidad».
- Si un hueco queda sin rellenar, se oculta.
- No hay anuncios en páginas sin contenido, ni en la 404.

## Antes de solicitar AdSense

El informe marcaba una puerta de decisión que sigue vigente: conviene tener unas **300 preguntas revisadas**, comprobar la demanda con Keyword Planner (≥50.000 búsquedas mensuales para el grupo de palabras) y revisar la competencia en el buscador. 102 preguntas y 6 guías son un banco inicial, todavía corto para una web de este tipo. Eso es una recomendación nuestra, no un requisito publicado por Google.

No hay cifras de ingresos ni de tráfico prometidas: en el informe, un sitio medio de este tipo daba cantidades pequeñas.

## Añadir preguntas

Edita `preguntas.py` con la función `q(bloque, enunciado, correcta, [3 incorrectas], explicación, clave_fuente, detalle)` y vuelve a generar. Las claves de fuente están en `SRC` (`build.py`). Las opciones se barajan solas.

## Lo que ya incluye

- Disco de dominio: cada pregunta es una muesca que crece según tu progreso.
- Repaso espaciado por cajas, simulacro con cronómetro, repaso de falladas, objetivo diario, racha y plan hasta la fecha de examen.
- 6 guías ilustradas (tiempos de conducción, tacógrafo, formación del CAP, circuitos de vivienda, colores de conductores y volúmenes del baño) y dos calculadoras: pausas y conducción diaria (561/2006) y planificador de circuitos del REBT.
- Selector de país y carnet, perfiles locales y copia de seguridad.
- Modo oscuro, teclado (1-4 o A-D, Intro) y funcionamiento sin conexión una vez cargado (service worker).
- `robots.txt`, `sitemap.xml`, `_headers`, `404.html`, `manifest.webmanifest`, datos estructurados (JSON-LD) e imagen para redes.

## Límites conocidos

- No incluye los supuestos prácticos del examen del CAP ni los exámenes de conocimientos del CDL, que administra cada estado.
- El CDL se basa en la guía de la FMCSA de abril de 2022 y trata solo vehículos de carga en el comercio interestatal. No se ha comprobado si la norma ha cambiado desde entonces: revisa el 49 CFR Parte 395 vigente antes de ampliar.
- El enlace del Reglamento 561/2006 es el resumen oficial de la UE, no el texto completo. El del 165/2014 es el texto original de 2014. Los valores de las ITC-BT se contrastaron con reproducciones del texto. Detalle en la página «Normativa y fuentes».
- El Real Decreto 487/2026 reforma el 284/2021 (junio de 2026). No se ha verificado su fecha de entrada en vigor.
- Los perfiles no se sincronizan entre dispositivos; si borras los datos del navegador sin copia, pierdes el progreso.
- Las páginas legales son un borrador.

## Diseño: fichas por carnet y desplegables

- Cada carnet tiene un pictograma propio y un motivo en la cabecera de su ficha (anillos de disco de tacógrafo, trama de circuito, cuadrícula de registro de horas y línea discontinua de carretera). Están en `ICONS` de `build.py`; para un carnet nuevo, añade su pictograma y su clase `.cert.<clave>` en `style.css`.
- Los selectores (`select`) llevan una pestaña amarilla con flecha y los desplegables de preguntas frecuentes son fichas que se abren; el menú del móvil es una cuadrícula de dos columnas. Todo se ajusta al modo oscuro y respeta `prefers-reduced-motion`.

## Versión 3 (contenido, publicación y localización)

- La raíz conserva las URLs originales en español. Las traducciones estáticas se generan con el flujo de GitHub Actions en /en, /de, /fr, /nl, /sv, /no, /da, /fi y /ja. El flujo conserva un artefacto de revisión y no publica en producción. La publicación se realiza manualmente después de validar los diccionarios, rutas, referencias, preguntas y sintaxis. Las traducciones de contenido normativo requieren revisión editorial humana.
- El generador produce el blog, las páginas de presentación, términos, descargo y los textos de transparencia. La dirección de contacto se especifica en el comando de compilación. Completar NIF y domicilio reales antes de la solicitud de monetización; no inventarlos.
- ads.txt y la etiqueta de verificación de AdSense usan la cuenta de editor del proyecto. La publicidad permanece desactivada, no se solicita ninguna unidad de anuncio. Antes de activar los anuncios, configura el mensaje de consentimiento certificado desde AdSense y revisa la política de privacidad.

## Versión 4 — Route edition

- Diseño de carretera, identidad gráfica, iconos de vehículos, panel de progreso y test renovados.
- Diez idiomas estáticos, sin servicios de traducción por visita. Los diccionarios se conservan en `carnetlisto-fuente/translations`; la raíz en español no cambia de URL.
- Para regenerar: `python carnetlisto-fuente/build.py --mode prod --domain https://carnetlisto.pages.dev --out carnetlisto --ads-client ca-pub-2189538164956745`, después `python carnetlisto-fuente/tools/localize.py build --root carnetlisto --dicts carnetlisto-fuente/translations` y `python carnetlisto-fuente/tools/validate.py --root carnetlisto --all-languages`.
- Los diccionarios son traducciones automáticas con correcciones editoriales de términos e interfaz y comprobaciones estructurales. No equivalen a una revisión jurídica por especialista de cada país. La normativa original enlazada prevalece. El flujo de generación de borradores es manual y no publica.

## CarnetListo Global Drive

La portada es un selector independiente de legislación e idioma (12 jurisdicciones, 11 idiomas). Las páginas de cada país se generan estáticamente con preguntas y sus fuentes oficiales en `carnetlisto-fuente/international/data.py` y `strings.tsv`. California y Gran Bretaña tienen cobertura regional explícita. Rusia cuenta con 16 preguntas basadas en ПДД РФ y 196-ФЗ. La interfaz y las 123 preguntas Global Drive están en ruso, así como las páginas legales y contacto; el archivo anterior sigue en 10 idiomas. Los desplegables de permisos muestran cuatro categorías representativas con práctica disponible por jurisdicción, no un inventario completo de categorías y subcategorías. No son exámenes oficiales completos. El banco previo sigue en `/legacy` y las URLs anteriores siguen activas; el REBT queda como certificación técnica separada. Los bancos revisados se añaden como JSON en `carnetlisto-fuente/international/banks/<mercado>/` (fuente, referencia, fecha y una explicación en los 11 idiomas de `strings.tsv`); hasta ahora: Nueva York y Ontario, los tiempos de conducción y descanso de la UE (Reglamento (CE) 561/2006, camión y autobús en España, Alemania, Francia, Países Bajos, Suecia, Dinamarca y Finlandia) las horas de servicio de la FMCSA (49 CFR 395, California y Nueva York), las categorías de moto A1/A2/A de la Directiva 2006/126/CE (siete mercados de la UE), el equipamiento del motorista en Francia normas de moto en Suecia, la categoría B de la misma directiva (siete mercados de la UE) y los límites de velocidad de Dinamarca, Países Bajos y Suecia. `international/audit.py` regenera los CSV de cobertura.

Tras regenerar el sitio y localizarlo, ejecutar `python carnetlisto-fuente/international/build_portal.py --root carnetlisto` antes de validar.
