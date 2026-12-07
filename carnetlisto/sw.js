const V="global-bank-2370d3adc950";
const CORE=["/", "/cap", "/cdl", "/permiso-b", "/rebt", "/cap-conduccion", "/cap-tacografo", "/cap-formacion", "/rebt-circuitos", "/rebt-conductores", "/rebt-banos", "/cdl-horas", "/cdl-limites", "/permiso-b-velocidad", "/permiso-b-alcohol", "/permiso-b-averias", "/permiso-b-prioridad", "/permiso-b-senales", "/permiso-b-sanciones", "/guia-tiempos-conduccion-descansos", "/guia-circuitos-vivienda-rebt", "/guia-colores-conductores-rebt", "/guia-volumenes-bano-rebt", "/guia-formacion-continua-cap", "/guia-tacografo-tarjetas", "/guias", "/test", "/perfil", "/progreso", "/calculadora-pausas", "/normativa", "/paises", "/convocatorias", "/metodologia", "/contacto", "/aviso-legal", "/privacidad", "/cookies", "/blog", "/blog-plan-estudio", "/blog-repaso-inteligente", "/blog-simulacro", "/blog-fuentes-oficiales", "/blog-errores-frecuentes", "/sobre-nosotros", "/terminos", "/descargo", "/css/style.css?v=f0862f00", "/config/config.js?v=f0862f00", "/config/ads-config.js?v=f0862f00", "/js/preguntas.js?v=f0862f00", "/js/app.js?v=f0862f00", "/js/engine.js?v=f0862f00", "/js/inicio.js?v=f0862f00", "/fonts/cl-display.woff", "/fonts/cl-text.woff", "/fonts/cl-text-bold.woff", "/img/favicon.svg"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const r=e.request; if(r.method!=="GET")return;
  const u=new URL(r.url); if(u.origin!==location.origin)return;
  if(r.mode==="navigate"){
    e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));return res}).catch(()=>caches.match(r).then(m=>m||caches.match((new URL(r.url).pathname.match(/^\/(en|de|fr|nl|sv|no|da|fi|ja)(?:\/|$)/)||[])[1] ? "/"+(new URL(r.url).pathname.split("/")[1])+"/" : "/"))));
    return;
  }
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{const cp=res.clone();caches.open(V).then(c=>c.put(r,cp));return res})));
});
