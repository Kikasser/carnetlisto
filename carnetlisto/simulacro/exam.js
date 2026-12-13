(() => {
'use strict';
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function diagram(q) {
    var match = /^es-b-rgc-visual-(\d+)-/.exec(q.id);
    if (!match) return "";
    var code = match[1], red = "#c31128";
    var circle = '<circle cx="60" cy="60" r="52" stroke="'+red+'" stroke-width="12" fill="white"/>';
    var diamond = '<path d="M60 2L118 60 60 118 2 60Z" fill="white" stroke="#191919"/><path d="M60 15L105 60 60 105 15 60Z" fill="#ffcf19" stroke="#191919"/>';
    var bar = '<path d="M20 100L100 20" stroke="#171717" stroke-width="9"/>';
    var signs = {
      1: ['Triángulo invertido blanco con borde rojo','<path d="M9 15H111L60 105Z" fill="white" stroke="'+red+'" stroke-width="12" stroke-linejoin="round"/>'],
      2: ['Octógono rojo con la palabra STOP','<path d="M37 5H83L115 37V83L83 115H37L5 83V37Z" stroke="white" stroke-width="5" fill="'+red+'"/><text x="60" y="71" font-size="32" fill="white">STOP</text>'],
      3: ['Rombo amarillo con borde blanco',diamond],
      4: ['Rombo amarillo con borde blanco y franja diagonal negra',diamond+bar],
      100: ['Disco blanco con borde rojo',circle],
      101: ['Disco rojo con barra horizontal blanca','<circle cx="60" cy="60" r="57" fill="'+red+'"/><path stroke="white" stroke-width="19" d="M20 60H100"/>'],
      201: ['Disco de borde rojo con inscripción 2,5 t',circle+'<text x="60" y="70">2,5 t</text>'],
      204: ['Disco de borde rojo con inscripción 2 m',circle+'<text x="60" y="70">2 m</text>'],
      205: ['Disco de borde rojo con inscripción 2,5 m entre dos triángulos verticales',circle+'<path d="M49 14H71L60 32Z M49 106H71L60 88Z"/><text x="60" y="69" font-size="28">2,5 m</text>']
    };
    var s = signs[code];
    return s ? '<svg role="img" aria-label="'+esc(s[0])+'" viewBox="0 0 120 120" width="116" height="116" style="display:block;margin:12px auto;filter:drop-shadow(0 2px 3px #0003)" fill="#111" font-family="Arial,sans-serif" font-size="30" font-weight="bold" text-anchor="middle">'+s[1]+'</svg>' : '';
  }
const permit = $('permit');
let extra, pool, size, items, pos, deadline, timer, full=false, part=0, minutes;
const shuffle = list => {
  const copy = [...list];
  for(let i=copy.length-1;i>0;i--){
    const j = Math.floor(Math.random()*(i+1));
    [copy[i],copy[j]]=[copy[j],copy[i]];
  }
  return copy;
};
function setup(){
  const p = permit.value;
  size = p==='B' ? 30 : p==='ADR' ? 25 : 20;
  $('start').disabled=true;
  history.replaceState(null,'','#'+p);
  if(p==='B'){
    const data=window.CL_DATA;
    const blocks=new Set(data.blocks.filter(b=>b.cert==='pb').map(b=>b.id));
    pool=data.questions.filter(q=>blocks.has(q.b)).map(q=>({...q,url:data.src[q.sk]?.u}));
  }else if(extra){
    pool=extra.filter(q=>q.permits.includes(p)).map(q=>({...q,a:0}));
  }else{
    $('info').textContent='No se ha podido cargar el banco específico. Recarga la página.';
    return;
  }
  if(p==='B' && extra)pool.push(...extra.filter(q=>q.permits.includes(p)).map(q=>({...q,a:0})));
  if(part){
    const extension=pool.filter(q=>q.extension);
    const n=Math.ceil(extension.length/20);
    if(part<=n){
      pool=extension.slice(Math.floor((part-1)*extension.length/n),Math.floor(part*extension.length/n));
      full=true;
    }else part=0;
  }else if(full)pool=pool.filter(q=>!q.extension);
  if(full)size=pool.length;
  minutes=size*(p==='ADR'?2:1);
  $('quantity').textContent=size;
  $('minutes').textContent=minutes;
  $('limit').textContent=Math.ceil(size/10);
  if(full)history.replaceState(null,'','#'+p+(part?'-casos-'+part:'-serie-1'));
  $('info').textContent=pool.length+' preguntas disponibles · Se da prioridad a las menos vistas.';
  $('start').disabled=pool.length<size;
  $('start').textContent=(full?'Test '+(part||1)+' · '+(part?'Casos prácticos':'Serie completa')+' · ':'Empezar test · ')+p;
  if(full)$('info').textContent='Serie completa en orden. Corrección al final con umbral orientativo.';
  if(p==='ADR')$('info').textContent+=' ADR · Autorización, trámites y velocidad. No cubre el temario completo.';
}
function sample(){
  const key='cl-mixed-1-'+permit.value;
  let visits={};
  try{visits=JSON.parse(localStorage.getItem(key))||{}}catch{}
  const count=q=>Number(visits[q.q])||0;
  const candidates=full?[...pool]:shuffle(pool).sort((a,b)=>count(a)-count(b));
  if(!full){
    // Avoid a run dominated by comparisons between pairs of vehicles.
    const pairs=candidates.filter(q=>q.b==='Estrechamientos');
    for(const q of pairs.slice(2)) candidates.splice(candidates.indexOf(q),1);
  }
  const selected=[], topics=new Map();
  while(selected.length<size){
    const floor=count(candidates[0]);
    let pick=0;
    for(let i=1;!full && i<candidates.length && count(candidates[i])===floor;i++){
      if((topics.get(candidates[i].b)||0)<(topics.get(candidates[pick].b)||0))pick=i;
    }
    const [q]=candidates.splice(pick,1);
    topics.set(q.b,(topics.get(q.b)||0)+1);
    const wrong=shuffle(q.o.filter((_,i)=>i!==q.a)).slice(0,2);
    selected.push({q,choices:shuffle([q.o[q.a],...wrong]),answer:null,flag:false,seen:false,key,visits});
  }
  return full?selected:shuffle(selected);
}
function start(){
  items=sample();
  $('intro').hidden=$('result').hidden=true;
  $('exam').hidden=false;
  deadline=Date.now()+minutes*60000;
  timer=setInterval(tick,250);
  tick();
  show(0);
}
function tick(){
  const left=Math.max(0,Math.ceil((deadline-Date.now())/1000));
  $('clock').textContent=[Math.floor(left/60),left%60].map(n=>String(n).padStart(2,'0')).join(':');
  $('clock').classList.toggle('urgent',left<=120);
  if(!left)finish();
}
function pending(){
  const blank=items.filter(x=>x.answer===null).length;
  $('progress').textContent=(size-blank)+' de '+size+' contestadas';
  return blank+' en blanco · '+items.filter(x=>x.flag).length+' con duda';
}
function paint(){
  const x=items[pos];
  [...$('answers').children].forEach((el,i)=>el.setAttribute('aria-pressed',String(x.answer===x.choices[i])));
  $('flag').textContent=x.flag?'Quitar duda':'Marcar duda';
  $('flag').setAttribute('aria-pressed',String(x.flag));
  $('blank').textContent=pending();
  $('map').replaceChildren(...items.map((it,i)=>{
    const b=document.createElement('button');
    b.className='button'+(it.answer!==null?' answered':'')+(it.flag?' flagged':'')+(pos===i?' current':'');
    b.textContent=i+1;
    b.setAttribute('aria-current',i===pos?'step':'false');
    b.setAttribute('aria-label','Pregunta '+(i+1)+(it.answer===null?', en blanco':', contestada')+(it.flag?', con duda':''));
    b.onclick=()=>show(i);
    return b;
  }));
}
function show(i){
  if(Date.now()>=deadline)return finish();
  pos=i;
  const it=items[pos];
  if(!it.seen){
    it.seen=true;
    it.visits[it.q.q]=(Number(it.visits[it.q.q])||0)+1;
    try{localStorage.setItem(it.key,JSON.stringify(it.visits))}catch{}
  }
  $('counter').textContent=permit.value+' · Pregunta '+(pos+1)+' de '+size;
  $('prompt').textContent=it.q.q;
  $('image').innerHTML=diagram(it.q);
  $('answers').replaceChildren(...it.choices.map((choice,j)=>{
    const b=document.createElement('button');
    b.className='button';
    b.dataset.letter='ABC'[j];
    b.textContent=choice;
    b.onclick=()=>{
      if(Date.now()>=deadline)return finish();
      it.answer=it.answer===choice?null:choice;
      paint();
    };
    return b;
  }));
  $('prev').disabled=!pos;
  $('next').textContent=pos===size-1?'Finalizar':'Siguiente →';
  paint();
  $('prompt').focus({preventScroll:true});
  window.scrollTo(0,0);
}
function confirmEnd(){
  $('pending').textContent=pending()+'. Tras entregar no podrás cambiar las respuestas.';
  $('confirm').showModal();
}
const hit=it=>it.answer===it.q.o[it.q.a];
function finish(){
  if($('exam').hidden)return;
  clearInterval(timer);
  $('confirm').close();
  $('exam').hidden=true;
  $('result').hidden=false;
  const ok=items.filter(hit).length, blank=items.filter(it=>it.answer===null).length;
  $('score').textContent=(size-ok<=Math.ceil(size/10)?'Apto':'No apto')+' · '+permit.value;
  $('stats').textContent=(Date.now()>=deadline?'Tiempo agotado. ':'')+ok+' aciertos · '+(size-ok-blank)+' incorrectas · '+blank+' en blanco · '+(size-ok)+' fallos en total';
  $('only').checked=false;
  review();
  $('score').focus();
  window.scrollTo(0,0);
}
function review(){
  $('review').replaceChildren();
  items.forEach((it,i)=>{
    const q=it.q;
    if($('only').checked && hit(it))return;
    const detail=document.createElement('details');
    detail.open=!hit(it);
    detail.innerHTML='<summary>'+(i+1)+' · '+(hit(it)?'Correcta':it.answer===null?'En blanco':'Incorrecta')+(it.flag?' · Duda':'')+' — '+esc(q.q)+'</summary>'+diagram(q)+
      '<p>Tu respuesta · '+esc(it.answer??'Sin contestar')+'</p><strong>Solución · '+esc(q.o[q.a])+'</strong><p>'+esc(q.e||'')+'</p>'+
      (q.url?'<a target="_blank" rel="noopener" href="'+esc(q.url)+'">Consultar fuente ↗</a>':'');
    $('review').append(detail);
  });
}
$('only').onchange=review;
$('again').onclick=$('start').onclick=start;
$('change').onclick=()=>{$('result').hidden=true;$('intro').hidden=false;permit.focus()};
$('prev').onclick=()=>show(pos-1);
$('next').onclick=()=>pos===size-1?confirmEnd():show(pos+1);
$('flag').onclick=()=>{items[pos].flag=!items[pos].flag;paint()};
$('submit').onclick=confirmEnd;
$('finish').onclick=finish;
$('cancel').onclick=()=>$('confirm').close();
const route=location.hash.slice(1);
const initial=route.replace(/-(serie-1|casos-\d+)$/, '');
part=Number(route.match(/-casos-(\d+)$/)?.[1])||0;
full=location.hash.endsWith('-serie-1') && !['B','A1','A2'].includes(initial) && [...permit.options].some(o=>o.value===initial);
if([...permit.options].some(o=>o.value===initial))permit.value=initial;
permit.onchange=()=>{part=0;full=false;setup()};
fetch('/simulacro/bank.json?v=2').then(r=>r.json()).then(data=>{extra=data}).catch(()=>{}).finally(setup);
})();
