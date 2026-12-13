'use strict';
const el = id => document.getElementById(id);
const kind = el('kind'), exam = el('exam'), lang = el('lang');
let topics=[], models, bank, rows, answers, pos, finished;
const letter = i => 'ABCD'[i];
const key = row => bank[row[1]][2];
function source(i,num){
  const [,links]=models[i];
  ['ca','es','key'].forEach((name,j)=>{ el(name).href=links[j]; });
  const date=links[1].split('/').pop().slice(0,8);
  el('origin').textContent=num?'Original del '+date.slice(6)+'/'+date.slice(4,6)+'/'+date.slice(0,4)+' · Modelo '+letter(i%2)+' · Pregunta '+num:'';
}
function show(move = true) {
  el('sources').hidden=finished && kind.selectedIndex>=4;
  const count = answers.filter(x => x !== null).length;
  const hits = rows.filter((row,i) => answers[i] === key(row)).length;
  const size = rows.length;
  el('progress').max = size;
  el('progress').value = count;
  el('status').textContent = count + '/' + size + ' contestadas · ' + hits + ' aciertos';
  el('options').replaceChildren();
  el('prev').disabled = !finished && pos === 0;
  el('retry').hidden = !finished || hits === size;
  const prompt = el('prompt');
  if (finished) {
    prompt.lang = 'es';
    prompt.textContent = 'Resultado · ' + hits + ' de ' + size;
    el('reply').textContent = (count - hits) + ' fallos · ' + (size - count) + ' en blanco';
    el('next').textContent = 'Repetir modelo';
  } else {
    const [num, index,model] = rows[pos];
    if(model!==undefined)source(model,num);
    const correct = key(rows[pos]), picked = answers[pos];
    const [title, ...opts] = bank[index][lang.selectedIndex];
    prompt.lang = el('options').lang = lang.selectedIndex ? 'ca' : 'es';
    prompt.textContent = (model===undefined?num:pos+1) + '. ' + title;
    opts.forEach((text,i) => {
      const button = document.createElement('button');
      button.className = 'button';
      button.dataset.letter = letter(i);
      button.textContent = text;
      button.setAttribute('aria-label',letter(i) + '. ' + text);
      if (picked !== null) {
        button.disabled = true;
        if (correct === i) button.classList.add('right');
        else if (picked === i) button.classList.add('wrong');
      }
      button.onclick = () => { answers[pos] = i; show(false); el('next').focus(); };
      el('options').append(button);
    });
    el('reply').textContent = picked === null ? '' :
      (picked === correct ? 'Correcto. ' : 'Incorrecto. ') + 'Solución de la plantilla · ' + letter(correct);
    el('next').textContent = pos === size - 1 ? 'Ver resultado' : picked === null ? 'Saltar →' : 'Siguiente →';
  }
  if (move) prompt.focus();
}
function begin(list, move) {
  rows = list;
  answers = rows.map(() => null);
  pos = 0;
  finished = false;
  show(move);
}
function choose(move = false) {
  if(kind.selectedIndex>=4){
    const topic=topics[kind.selectedIndex-4];
    history.replaceState(null,'','#'+exam.selectedOptions[0].dataset.slug);
    el('omitted').textContent='Selección temática de CarnetListo. Cada pregunta enlaza a su examen y plantilla originales.';
    begin(topic.sets[exam.selectedIndex],move);
    return;
  }
  source(Number(exam.value));
  const [id, links, list] = models[Number(exam.value)];

  el('omitted').textContent = ({'17_0':'14 (opciones repetidas)', '17_1':'1 (opciones repetidas)',
    '17_4':'85 (anulada)', '17_5':'84 (anulada)'})[id] || '';
  if (el('omitted').textContent) el('omitted').prepend('Pregunta excluida del test · ');
  history.replaceState(null,'','#' + exam.selectedOptions[0].dataset.slug);
  begin(list, move);
}
function populate(slug) {
  exam.replaceChildren();
  if(kind.selectedIndex>=4){
    const topic=topics[kind.selectedIndex-4];
    topic.sets.forEach((set,i)=>{
      const option=new Option('Test '+(i+1)+' · '+set.length+' preguntas', i);
      option.dataset.slug='tema-'+topic.slug+'-'+(i+1);
      exam.add(option);
      if(option.dataset.slug===slug)option.selected=true;
    });
    choose();
    return;
  }
  models.forEach(([id, links],i) => {
    const variant = Number(id.split('_')[1]);
    if (Math.floor(variant/2) !== kind.selectedIndex) return;
    const date = links[1].split('/').pop().slice(0,8);
    const option = new Option(date.slice(6) + '/' + date.slice(4,6) + '/' + date.slice(0,4) + ' · ' + letter(variant%2), i);
    option.dataset.slug = date + '-' + variant;
    exam.add(option);
    if (option.dataset.slug === slug) option.selected = true;
  });
  choose();
}
el('prev').onclick = () => { if (finished) finished = false; else pos--; show(); };
el('next').onclick = () => {
  if (finished) return choose(true);
  if (pos === rows.length-1) finished = true; else pos++;
  show();
};
el('retry').onclick = () => begin(rows.filter((row,i) => answers[i] !== key(row)), true);
lang.onchange = () => show(false);
kind.onchange = () => populate();
exam.onchange = () => choose();
Promise.all([
  fetch('/cap-oficial/exams.json').then(r=>r.json()),
  fetch('/cap-oficial/topics.json').then(r=>r.json()).catch(()=>[])
]).then(([data,groups]) => {
  topics=groups;
  const section=document.createElement('optgroup');
  section.label='Práctica por temas';
  for(const topic of topics)section.append(new Option(topic.name));
  kind.append(section);
  [models,bank] = data;
  const slug = location.hash.slice(1);
  if (/^\d{8}-[0-7]$/.test(slug)) kind.selectedIndex = Math.floor(Number(slug.slice(-1))/2);
  const current=topics.findIndex(t=>slug.startsWith('tema-'+t.slug+'-'));
  if(current!==-1)kind.selectedIndex=current+4;
  if(!topics.length && slug.startsWith('tema-'))throw Error('topics');
  populate(slug);
  el('loading').hidden = true;
  for (const id of ['controls','test','sources']) el(id).hidden = false;
}).catch(() => { el('loading').textContent = 'No se ha podido abrir el test. Recarga la página o consulta los originales de la Generalitat al pie.'; });
