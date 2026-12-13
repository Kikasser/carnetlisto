(()=>{"use strict";
const $=s=>document.querySelector(s); const theme=$('#theme');
try{const t=localStorage.getItem('cl_theme');if(t)document.documentElement.dataset.theme=t}catch{}
theme?.addEventListener('click',()=>{let t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('cl_theme',t)}catch{}});
for(const sel of document.querySelectorAll('select[data-nav]'))sel.addEventListener('change',()=>{if(sel.value)location.href=sel.value});
// A region only becomes selectable when its bank has a published route.
const territories = {
  US: {AL:'Alabama',AK:'Alaska',AZ:'Arizona',AR:'Arkansas',CA:'California',CO:'Colorado',CT:'Connecticut',DE:'Delaware',DC:'District of Columbia',FL:'Florida',GA:'Georgia',HI:'Hawaii',ID:'Idaho',IL:'Illinois',IN:'Indiana',IA:'Iowa',KS:'Kansas',KY:'Kentucky',LA:'Louisiana',ME:'Maine',MD:'Maryland',MA:'Massachusetts',MI:'Michigan',MN:'Minnesota',MS:'Mississippi',MO:'Missouri',MT:'Montana',NE:'Nebraska',NV:'Nevada',NH:'New Hampshire',NJ:'New Jersey',NM:'New Mexico',NY:'New York',NC:'North Carolina',ND:'North Dakota',OH:'Ohio',OK:'Oklahoma',OR:'Oregon',PA:'Pennsylvania',RI:'Rhode Island',SC:'South Carolina',SD:'South Dakota',TN:'Tennessee',TX:'Texas',UT:'Utah',VT:'Vermont',VA:'Virginia',WA:'Washington',WV:'West Virginia',WI:'Wisconsin',WY:'Wyoming'},
  CA: {AB:'Alberta',BC:'British Columbia',MB:'Manitoba',NB:'New Brunswick',NL:'Newfoundland and Labrador',NS:'Nova Scotia',NT:'Northwest Territories',NU:'Nunavut',ON:'Ontario',PE:'Prince Edward Island',QC:'Québec',SK:'Saskatchewan',YT:'Yukon'}
};
const countries = $('#jurisdiction');
if (countries && countries.querySelector('option[value*="/us-ny/"]')) {
  const names = new Intl.DisplayNames([document.documentElement.lang], {type:'region'});
  const routes = new Map();
  const selectedRoute = countries.value;
  const label = document.createElement('label');
  label.textContent = countries.dataset.region;
  const regions = document.createElement('select');
  label.append(regions);
  countries.closest('label').after(label);
  function populate(code, selected) {
    label.hidden = !territories[code];
    if (label.hidden) return;
    regions.replaceChildren(new Option('—', ''));
    for (const [state, name] of Object.entries(territories[code])) {
      const path = routes.get(code + '-' + state);
      const option = new Option(path ? name : name + ' (0)', path || '');
      option.disabled = !path;
      regions.add(option);
      if (path && path === selected) option.selected = true;
    }
  }
  let initial = '';
  for (const option of [...countries.options]) {
    const match = option.value.match(/\/drive\/(us|ca)-([a-z]{2})\/$/);
    if (!match) continue;
    const code = match[1].toUpperCase();
    if (![...countries.options].some(o => o.value === code))
      countries.insertBefore(new Option(names.of(code), code), option);
    routes.set(code + '-' + match[2].toUpperCase(), option.value);
    if (selectedRoute === option.value) initial = code;
    option.remove();
  }
  if (initial) countries.value = initial;
  populate(initial, selectedRoute);
  countries.addEventListener('change', e => {
    if (territories[countries.value]) {
      e.stopImmediatePropagation();
      populate(countries.value, '');
      regions.focus();
    }
  }, true);
  regions.addEventListener('change', () => { if (regions.value) location.assign(regions.value); });
}
const data=$('#quiz-data');if(!data)return;
const {questions,t,code,market}=JSON.parse(data.textContent);let filter='all',list=[],index=0,score=0,answered=false;const icons={car:'▱',moto:'◉',truck:'▰',bus:'▣',all:'◇'};
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const eligible=f=>questions.filter(q=>f==='all'||q.vehicle==='all'||q.vehicle.split(',').includes(f));
const setText=(s,v)=>{$(s).textContent=v}; const setHidden=(s,v)=>{$(s).hidden=v};
function draw(q){const sign=$('#scene-label');sign.textContent=q.kind==='stop'?'STOP':q.kind==='round_in'||q.kind==='gb_round'?'↻':q.kind==='left'?'↔':q.kind.includes('speed')||q.kind.includes('urban')||q.kind.includes('rural')?'!':q.kind.includes('license')?'ID':'?';$('#scene-car').textContent=icons[filter] || icons.all;$('#scene-country').textContent=code;}
const historyKey = 'cl-study-v1:' + (market || location.pathname.split('/').filter(Boolean).pop());
let history = {};
try { history = JSON.parse(localStorage.getItem(historyKey)) || {}; } catch {}
const mode = $('#mode');
const visitsKey = historyKey + ':exposures:'; 
let visits = {};
function readVisits() {
  try {
    const stored = JSON.parse(localStorage.getItem(visitsKey + filter));
    if (stored && typeof stored === 'object' && !Array.isArray(stored)) visits[filter] = stored;
  } catch {}
  return visits[filter] || (visits[filter] = {});
}
function updateStats() {
  if (!$('#study-count')) return;
  const pool = eligible(filter);
  setText('#study-count', t.studied + ': ' + pool.filter(q => typeof history[q.kind] === 'boolean').length + ' / ' + pool.length);
}
const again = $('#again');
const repeatLabel = again.textContent;
const modeLabel = value => mode.querySelector('option[value="' + value + '"]').textContent;
const retry = document.createElement('button');
retry.type = 'button';
retry.className = 'button retry';
again.after(retry);
const study = $('#study-count');
study.setAttribute('aria-live', 'polite');
function begin(){
const pool = eligible(filter);
if (mode?.value.startsWith('serie-')) {
  const block = Number(mode.value.slice(6)) - 1;
  list = pool.slice(block*20, block*20+20);
  return startRound();
}
const active = mode?.value || 'all';
list = shuffle(pool.filter(q => active === 'unseen' ? !(q.kind in history) : active === 'mistakes' ? history[q.kind] === false : true));
if (active === 'all' || active === 'quick') {
  const counts = readVisits();
  list.sort((a,b) => (counts[a.kind] || 0) - (counts[b.kind] || 0));
}
if (active === 'quick') list = list.slice(0, 10);
startRound();
}
function startRound(){
  updateStats();
  index = score = 0;
  setHidden('#result',true);
  setHidden('#stage',false);
  render();
}
retry.addEventListener('click', () => {
  list = shuffle(list.filter(q => history[q.kind] === false));
  startRound();
});
function render(){
  if(index >= list.length){
    setHidden('#stage',true);
    setHidden('#result',false);
    setText('#result-score',list.length ? score+' / '+list.length+' · '+Math.round(score/list.length*100)+'%' : t.empty);
    $('#progress-bar').style.width = list.length ? '100%' : '0%';
    setText('#progress-text',list.length+' / '+list.length);
    retry.hidden = score === list.length;
    retry.textContent = modeLabel('mistakes') + ' (' + (list.length - score) + ')';
    again.textContent = list.length ? repeatLabel : modeLabel('all');
    $('#result').focus();
    return;
  }
answered=false;const q=list[index];
if (!mode || ['all','quick'].includes(mode.value)) {
  const counts = readVisits();
  counts[q.kind] = (counts[q.kind] || 0) + 1;
  try {localStorage.setItem(visitsKey + filter, JSON.stringify(counts));} catch {}
}
setText('#progress-text',(index+1)+' / '+list.length);$('#progress-bar').style.width=(index/list.length*100)+'%';setText('#question',q.prompt);draw(q);setHidden('#feedback',true);setHidden('#next',true);const box=$('#options');box.replaceChildren();
for(const option of shuffle(q.options)){const b=document.createElement('button');b.dataset.letter=String.fromCharCode(65+box.childElementCount);b.textContent=option;b.type='button';b.addEventListener('click',()=>answer(q,option,b));box.append(b)}$('#question').focus({preventScroll:true});
if(index > 0) $('#question').scrollIntoView({block:'nearest'});}
function answer(q,option,b){if(answered)return;answered=true;let correct=option===q.correct;history[q.kind] = correct;
try { localStorage.setItem(historyKey, JSON.stringify(history)); } catch {}
updateStats();
if ($('#explanation')) setText('#explanation', q.explanation || '');
if(correct)score++;for(const el of $('#options').children){el.disabled=true;if(el.textContent===q.correct)el.classList.add('right')}if(!correct)b.classList.add('wrong');setText('#verdict',correct?t.correct:t.incorrect);setText('#answer',t.answer+': '+q.correct);let a=$('#question-source');a.href=q.source;a.textContent=t.source+(q.ref?' · '+q.ref:'');setHidden('#feedback',false);setHidden('#next',false);$('#progress-bar').style.width=((index+1)/list.length*100)+'%';
$('#next').focus({preventScroll:true});
$('#feedback').scrollIntoView({block:'nearest'});}
function selectPermit(value){
  if(mode?.value.startsWith('serie-')) mode.value='all';
  mode?.querySelector('option[value^="serie-"]')?.remove();
  filter=value;for(const b of document.querySelectorAll('[data-filter]'))b.setAttribute('aria-pressed',String(b.dataset.filter===value));for(const sel of [$('#permit'),$('#permit-main')])if(sel)sel.value=value;begin()}
for(const el of document.querySelectorAll('[data-filter]'))el.addEventListener('click',()=>selectPermit(el.dataset.filter));
for(const sel of [$('#permit'),$('#permit-main')])sel?.addEventListener('change',()=>selectPermit(sel.value));
$('#next').addEventListener('click',()=>{if(answered){index++;render()}});mode?.addEventListener('change',begin);again.addEventListener('click',()=>{if(!list.length)mode.value='all';begin()});
const series = location.hash.match(/^#serie-(?:(car|moto|truck|bus)-)?([1-9]\d*)$/);
if (series && mode && (market==='es' || market==='es-a1' || market==='es-a2')) {
  filter = series[1] || 'all';
  for(const button of document.querySelectorAll('[data-filter]')) button.setAttribute('aria-pressed',String(button.dataset.filter===filter));
  for(const select of [$('#permit'),$('#permit-main')])if(select)select.value=filter;
  if ((Number(series[2])-1)*20 < eligible(filter).length) {
    mode.add(new Option('Test '+series[2], 'serie-'+series[2],true,true));
  }
}
begin();
})();
