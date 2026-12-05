(()=>{"use strict";
const $=s=>document.querySelector(s); const theme=$('#theme');
try{const t=localStorage.getItem('cl_theme');if(t)document.documentElement.dataset.theme=t}catch{}
theme?.addEventListener('click',()=>{let t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('cl_theme',t)}catch{}});
for(const sel of document.querySelectorAll('select[data-nav]'))sel.addEventListener('change',()=>{if(sel.value)location.href=sel.value});
const data=$('#quiz-data');if(!data)return;
const {questions,t,code}=JSON.parse(data.textContent);let filter='all',list=[],index=0,score=0,answered=false;const icons={car:'▱',moto:'◉',truck:'▰',bus:'▣',all:'◇'};
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const eligible=f=>questions.filter(q=>f==='all'||q.vehicle==='all'||q.vehicle.split(',').includes(f));
const setText=(s,v)=>{$(s).textContent=v}; const setHidden=(s,v)=>{$(s).hidden=v};
function draw(q){const sign=$('#scene-label');sign.textContent=q.kind==='stop'?'STOP':q.kind==='round_in'||q.kind==='gb_round'?'↻':q.kind==='left'?'↔':q.kind.includes('speed')||q.kind.includes('urban')||q.kind.includes('rural')?'!':q.kind.includes('license')?'ID':'?';$('#scene-car').textContent=icons[filter];$('#scene-country').textContent=code;}
function begin(){list=shuffle(eligible(filter));index=0;score=0;setHidden('#result',true);setHidden('#stage',false);render()}
function render(){if(index>=list.length){setHidden('#stage',true);setHidden('#result',false);setText('#result-score',score+' / '+list.length+' · '+Math.round(score/list.length*100)+'%');$('#progress-bar').style.width='100%';setText('#progress-text',list.length+' / '+list.length);$('#result').focus();return}
answered=false;const q=list[index];setText('#progress-text',(index+1)+' / '+list.length);$('#progress-bar').style.width=(index/list.length*100)+'%';setText('#question',q.prompt);draw(q);setHidden('#feedback',true);setHidden('#next',true);const box=$('#options');box.replaceChildren();
for(const option of shuffle(q.options)){const b=document.createElement('button');b.textContent=option;b.type='button';b.addEventListener('click',()=>answer(q,option,b));box.append(b)}$('#question').focus({preventScroll:true});}
function answer(q,option,b){if(answered)return;answered=true;let correct=option===q.correct;if(correct)score++;for(const el of $('#options').children){el.disabled=true;if(el.textContent===q.correct)el.classList.add('right')}if(!correct)b.classList.add('wrong');setText('#verdict',correct?t.correct:t.incorrect);setText('#answer',t.answer+': '+q.correct);let a=$('#question-source');a.href=q.source;a.textContent=t.source+(q.ref?' · '+q.ref:'');setHidden('#feedback',false);setHidden('#next',false);$('#next').focus({preventScroll:true});}
function selectPermit(value){filter=value;for(const b of document.querySelectorAll('[data-filter]'))b.setAttribute('aria-pressed',String(b.dataset.filter===value));for(const sel of [$('#permit'),$('#permit-main')])if(sel)sel.value=value;begin()}
for(const el of document.querySelectorAll('[data-filter]'))el.addEventListener('click',()=>selectPermit(el.dataset.filter));
for(const sel of [$('#permit'),$('#permit-main')])sel?.addEventListener('change',()=>selectPermit(sel.value));
$('#next').addEventListener('click',()=>{if(answered){index++;render()}});$('#again').addEventListener('click',begin);begin();
})();
