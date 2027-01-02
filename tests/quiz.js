// Every quiz flow, driven only by clicks on what's on the page.
const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(process.argv[2]||__dirname+'/../docs/index.html','utf8');
let fails=0,n=0;const ok=(c,m)=>{n++;if(!c){fails++;console.log('FAIL',m)}};
const KEY='ccaf_study_hub_v1';
function load(store={},{tab,date='2026-12-25T12:00:00Z',before}={}){
  const errs=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>{if(!/Not implemented/.test(e.message))errs.push(e.message+' '+(e.detail&&e.detail.stack||''))});
  const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://x.test/',virtualConsole:vc,beforeParse(w){
    const D=w.Date;w.__off=new D(date).getTime()-D.now();w.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+w.__off)}static now(){return D.now()+w.__off}};
    for(const k in store)w.localStorage.setItem(k,store[k]);if(tab)w.sessionStorage.setItem('ccaf_tab',tab);
    w.scrollTo=()=>{w.__scrolls=(w.__scrolls||0)+1};w.__confirms=[];w.confirm=m=>{w.__confirms.push(m);return w.__yes!==false};w.Element.prototype.scrollIntoView=()=>{};if(before)before(w)}});
  const w=dom.window,d=w.document;
  const vis=el=>{for(let x=el;x&&x!==d;x=x.parentNode){if(x.classList&&(x.classList.contains('hidden')||(x.classList.contains('tab-panel')&&!x.classList.contains('active'))))return false}return true};
  // A finger tap: pointer and touch events, the made-up mouse events, then click.
  const tap=el=>{if(typeof el==='string')el=d.querySelector(el);if(!el)throw new Error('nothing to tap '+new Error().stack.split('\n')[2]);if(!vis(el))throw new Error('hidden: '+el.outerHTML.slice(0,90));if(el.disabled)return false;
    for(const t of ['pointerdown','touchstart','pointerup','touchend','mousemove','mousedown','mouseup','click'])el.dispatchEvent(new w.MouseEvent(t,{bubbles:true,cancelable:true}));return true};
  const btn=t=>[...d.querySelectorAll('button')].filter(b=>vis(b)&&(t instanceof RegExp?t.test(b.textContent):b.textContent.trim()===t));
  const press=t=>{const b=btn(t);if(b.length!==1)throw new Error(b.length+' buttons for '+t);return tap(b[0])};
  const key=(k,o={})=>(d.activeElement||d.body).dispatchEvent(new w.KeyboardEvent('keydown',{key:k,code:k===' '?'Space':k,bubbles:true,cancelable:true,...o}));
  return {w,d,errs,ev:s=>w.eval(s),tap,btn,press,key,vis,save:()=>({[KEY]:w.localStorage.getItem(KEY)}),later:ms=>{w.__off+=ms}};
}
const cur=p=>p.ev('({...qById[activeQueue[currentCursor]]})');
const chk=p=>p.d.querySelector('[data-check]');
const text=p=>p.d.getElementById('quizContainer').textContent;
const noDupIds=p=>{const c={};p.d.querySelectorAll('[id]').forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)};
let p=load();
// -- the fault in the screenshot: no hover style outside a mouse-only block, and a picked answer says so
{const css=html.slice(0,html.indexOf('</style>'));let depth=0,inMouse=false,bad=[];const flat=css.replace(/\/\*[\s\S]*?\*\//g,'');
 const m=flat.indexOf('@media (hover: hover) and (pointer: fine)');let i=flat.indexOf('{',m)+1,dp=1;while(dp){if(flat[i]==='{')dp++;if(flat[i]==='}')dp--;i++}
 const rest=flat.slice(0,m)+flat.slice(i);ok(m>0&&!/:hover/.test(rest),'hover styles stick on a phone: '+(rest.match(/.*:hover.*/)||[''])[0]);}
// -- every set a day or button can start, from the page
const presets=['baseline5','day1',...p.ev('Object.keys(DATA.quizSets)')];
for(const pr of new Set(presets)){if(['mock30','mock60','paul60','uaExam1','uaExam2','uaExam3','uaExam4','uaExam5','uaExam6'].includes(pr))continue;
  p=load();p.ev(`openQuizWith({preset:${JSON.stringify(pr)}})`);const L=p.ev('activeQueue.length');ok(L>0,'empty set '+pr);
  for(let i=0;i<L;i++){const q=cur(p);ok(!p.d.querySelector('.opt-btn.selected,.opt-btn.correct,.opt-btn.wrong'),'clean start '+pr+i);
    ok(chk(p).disabled&&/^Pick (an answer|\d answers) first$/.test(chk(p).textContent.trim()),'says to pick first '+pr+i);ok(!noDupIds(p).length,'same id twice '+noDupIds(p)+' '+pr+i);
    const opts=Object.keys(q.options),other=opts.filter(o=>!q.answer.includes(o));
    const right=i%2===0;
    p.tap(`[data-opt="${other[0]}"]`);ok(p.d.querySelectorAll('.opt-btn.selected').length===1&&/Picked/.test(p.d.querySelector('.opt-btn.selected').textContent),'pick shows '+pr+i);
    p.tap('[data-flagq]');ok(p.ev('!!state.flaggedIds["'+q.id+'"]'),'flag');p.tap('[data-flagq]');ok(!p.ev('!!state.flaggedIds["'+q.id+'"]'),'unflag');
    p.tap('#toggleHintBtn');ok(p.d.querySelector('.hint-box').textContent.length>25,'hint '+q.id);p.tap('#toggleHintBtn');ok(!p.d.querySelector('.hint-box'),'hint closes');
    if(q.answer.length>1&&!right){p.tap(`[data-opt="${q.answer[0]}"]`)}
    if(right){if(q.answer.length>1)p.tap(`[data-opt="${other[0]}"]`);q.answer.forEach(a=>p.tap(`[data-opt="${a}"]`))}
    ok(!chk(p).disabled&&/^Check Answer/.test(chk(p).textContent.trim()),'can check '+pr+i+' '+chk(p).textContent);
    p.tap(chk(p));const box=p.d.querySelector('.exp-box');ok(box&&box.querySelector('strong').textContent.startsWith(right?'Correct':'Incorrect'),'verdict '+q.id);ok(box.textContent.length>120,'explanation '+q.id);
    ok(!chk(p),'check gone');ok([...p.d.querySelectorAll('.opt-btn.correct')].map(b=>b.dataset.opt).join()===[...q.answer].sort().join(),'marks the answer');
    ok(!noDupIds(p).length,'same id twice after check '+noDupIds(p)+' '+pr+i);
    if(i===1){p.press('← Previous');ok(p.d.querySelector('.exp-box'),'previous keeps the answer');p.press(/^Next Question/)}
    if(i<L-1)p.press(/^Next Question/);}
  p.press('Finish & See Scorecard');const right=Math.ceil(L/2);ok(new RegExp('Scorecard: '+right+' / '+L+' ').test(text(p)),'score '+pr+' '+text(p).trim().slice(0,60));
  ok(!noDupIds(p).length,'dup ids scorecard');const missed=L-right;ok(p.ev('Object.keys(state.missedIds).length')===missed,'missed kept');
  if(missed){p.tap('.miss-lessons button');ok(p.vis(p.d.getElementById('readerModal')),'lesson opens');p.tap('#closeReaderBtn');
    p.press(`Retry ${missed} Missed`);ok(p.ev('activeQueue.length')===missed,'retry');for(let i=0;i<missed;i++){cur(p).answer.forEach(a=>p.tap(`[data-opt="${a}"]`));p.tap(chk(p));if(i<missed-1)p.press(/^Next Question/)}
    p.press('Finish & See Scorecard');ok(/\(100%\)/.test(text(p)),'retry score');ok(p.ev('Object.keys(state.missedIds).length')===0,'missed cleared');}
  p.press('Review Questions');ok(p.d.querySelector('.exp-box'),'review');ok(!p.errs.length,'errors '+pr+' '+p.errs[0]);}
// -- skipped and unchecked answers at the end
p=load();p.ev('openQuizWith({preset:"day1",dayNum:1})');{const q=cur(p);p.tap(`[data-opt="${q.answer[0]}"]`);p.press(/^Next Question/);p.press(/^Next Question/);p.press(/^Next Question/);p.press(/^Next Question/);
 p.press('Finish & See Scorecard');ok(/1 \/ 5/.test(text(p))&&/4 of 5 not answered yet/.test(text(p)),'skipped ones named');ok(p.ev('state.masteredIds["'+q.id+'"]')===true,'unchecked pick counts');ok(p.ev('Object.keys(state.missedIds).length')===0,'skipped is not missed');
 p.press('Answer the 4 you skipped');ok(p.ev('currentCursor')===1,'goes to first skipped');}
// -- reload in the middle
p=load();p.ev('openQuizWith({preset:"day2",dayNum:2})');cur(p).answer.forEach(a=>p.tap(`[data-opt="${a}"]`));p.tap(chk(p));p.press(/^Next Question/);p.press(/^Next Question/);{const k=Object.keys(cur(p).options)[1];p.tap(`[data-opt="${k}"]`);const id=cur(p).id;
 for(const tab of ['tab-quiz',null]){const r=load(p.save(),{tab});if(!tab)r.tap('.nav-item[data-tab="tab-quiz"]');ok(cur(r).id===id&&r.ev('activeDayNum')===2,'back on the same question');ok(r.d.querySelector('.opt-btn.selected').dataset.opt===k,'pick kept');ok(/1\/10 checked/.test(text(r)),'progress kept '+text(r).slice(0,90));ok(!r.errs.length,'errs '+r.errs[0]);}}
// a scorecard survives a reload too
p=load();p.ev('openQuizWith({preset:"day1"})');for(let i=0;i<5;i++){cur(p).answer.forEach(a=>p.tap(`[data-opt="${a}"]`));p.tap(chk(p));if(i<4)p.press(/^Next Question/)}p.press('Finish & See Scorecard');{const r=load(p.save(),{tab:'tab-quiz'});ok(/5 \/ 5/.test(text(r)),'scorecard after reload')}
// -- timed exams
for(const [label,N,mins] of [['30-Q Mock (60m)',30,60],['60-Q Weighted (120m)',60,120],['60 New Qs, Jan 1 (120m)',60,120]]){p=load();p.tap('.nav-item[data-tab="tab-quiz"]');p.press(label);ok(p.ev('activeQueue.length')===N,'size '+label);ok(p.vis(p.d.getElementById('timerDisplay'))&&p.d.getElementById('timerDisplay').textContent===`${mins===60?'60':'120'}:00`,'clock '+p.d.getElementById('timerDisplay').textContent);
  ok(!chk(p),'no checking in an exam');let want=0;
  for(let i=0;i<N;i++){const q=cur(p);if(i%3!==2){const good=i%3===0;if(good)want++;(good?q.answer:Object.keys(q.options).filter(o=>!q.answer.includes(o)).slice(0,1)).forEach(a=>p.tap(`[data-opt="${a}"]`))}ok(!p.d.querySelector('.exp-box,.opt-btn.correct,.opt-btn.wrong'),'gives nothing away');
    if(i===10){p.later(600000);p.ev('tickExam()');const left=p.ev('timerSeconds');ok(Math.abs(left-(mins*60-600))<3,'clock runs by time '+left);
      p.ev('stopTimer();saveState()');const r=load(p.save(),{tab:'tab-quiz'});ok(/paused/.test(text(r))&&!r.ev('timerHandle'),'paused after reload');r.press('Resume the exam');ok(cur(r).id===q.id&&Math.abs(r.ev('timerSeconds')-left)<3&&!!r.ev('timerHandle'),'resumes');
      r.w.__yes=false;r.press('5-Q Baseline');ok(r.ev('activeQueue.length')===N&&r.w.__confirms.length===1,'asks before losing an exam');r.press('Reset');ok(r.ev('activeQueue.length')===N,'reset asks');r.ev('stopTimer()');p=r;p.w.__yes=true;p.ev('startTimer(timerSeconds)');}
    if(i<N-1)p.press(/^Next Question/)}
  const b=p.btn('Submit Timed Exam');ok(b.length===2,'two submit buttons');p.w.__yes=false;p.tap(b[1]);ok(!p.ev('examSubmitted'),'blank ones: can go back');p.w.__yes=true;p.tap(p.btn('Submit Timed Exam')[1]);
  const sum=p.d.getElementById('mockSummary');ok(p.vis(sum)&&sum.textContent.includes(`Exam Result: ${want} / ${N}`),'result '+sum.textContent.slice(0,60));ok(p.btn('Submit Timed Exam').length===0&&!p.vis(p.d.getElementById('timerDisplay')),'cannot submit twice');ok(p.ev('state.mockHistory.length')===1,'one history line');
  p.tap('[data-jump="0"]');ok(p.d.querySelector('.exp-box'),'review after exam');p.tap(`[data-jump="${N-1}"]`);p.press('Back to your result');sum.querySelector('[data-opendoc]')&&p.tap(sum.querySelector('[data-opendoc]'));ok(p.vis(p.d.getElementById('readerModal')),'missed lesson');p.tap('#closeReaderBtn');
  {const r=load(p.save(),{tab:'tab-quiz'});ok(r.vis(r.d.getElementById('mockSummary'))&&r.d.getElementById('mockSummary').textContent.includes(`${want} / ${N}`)&&!r.vis(r.d.getElementById('timerDisplay')),'result after reload');r.press(/^Missed/);ok(r.ev('activeQueue.length')===Number(r.d.getElementById('missedBadgeCount').textContent),'missed count is the set size '+r.ev('activeQueue.length')+' '+r.d.getElementById('missedBadgeCount').textContent)}
  p.tap('.nav-item[data-tab="tab-analytics"]');ok(/1 ?/.test(p.d.getElementById('analyticsMockHistory').textContent),'history');ok(!p.errs.length,'errs '+p.errs[0]);}
// time runs out
p=load();p.tap('.nav-item[data-tab="tab-quiz"]');p.press('30-Q Mock (60m)');p.later(3601000);p.ev('tickExam()');ok(p.ev('examSubmitted')&&/0 \/ 30/.test(p.d.getElementById('mockSummary').textContent),'time up');
// -- list view
p=load();p.ev('openQuizWith({preset:"day1"})');p.press('List View');ok(p.d.querySelectorAll('.q-card').length===5,'list');p.d.querySelectorAll('.q-card').forEach((_,i)=>{const c=p.d.querySelectorAll('.q-card')[i];p.ev(`qById["${c.dataset.qid}"].answer`).forEach(a=>p.tap(p.d.querySelectorAll('.q-card')[i].querySelector(`[data-opt="${a}"]`)));p.tap(p.d.querySelectorAll('.q-card')[i].querySelector('[data-check]'))});ok(p.d.querySelectorAll('.exp-box').length===5,'list check');p.press('Finish & See Scorecard');ok(/5 \/ 5/.test(text(p)),'list scorecard');
// -- filters start clean, and Reset works on them
p=load();p.tap('.nav-item[data-tab="tab-quiz"]');for(const v of ['d1','d2','d3','d4','d5','all','missed']){const s=p.d.getElementById('domainFilter');s.value=v;s.dispatchEvent(new p.w.Event('change',{bubbles:true}));if(v==='missed')break;p.tap(p.d.querySelector('[data-opt]'));if(!chk(p).disabled)p.tap(chk(p));p.press('Reset');ok(!p.d.querySelector('.exp-box,.opt-btn.selected'),'reset filter '+v)}
ok(!p.errs.length,'errs '+p.errs[0]);
for(const v of ['support','audit','none']){const s=p.d.getElementById('scenarioFilter');p.d.getElementById('domainFilter').value='all';s.value=v;s.dispatchEvent(new p.w.Event('change',{bubbles:true}));ok(p.ev('activeQueue.length')>0,'format '+v)}
p.press(/^Missed/);p.press(/^Flagged/);p.press('Weakest Domain');p.press('12 Official Samples');ok(p.ev('activeQueue.length')===12,'official 12');
// -- keyboard
p=load();p.ev('openQuizWith({preset:"day1"})');{const q=cur(p);p.key('c',{ctrlKey:true});ok(!p.d.querySelector('.opt-btn.selected'),'Ctrl+C picks nothing');p.key('h');ok(p.d.querySelector('.hint-box'),'H');for(let i=0;i<5;i++){p.key(cur(p).answer[0]);p.key('Enter');ok(p.d.querySelector('.exp-box'),'Enter checks');p.key('Enter')}ok(/5 \/ 5/.test(text(p)),'Enter finishes');}
p=load();{const nav=p.d.querySelector('.nav-item[data-tab="tab-quiz"]');nav.focus();p.tap(nav);p.key(cur(p).answer[0]);p.key('Enter');ok(p.d.querySelector('.exp-box'),'Enter checks right after using the menu');for(const b of ['5-Q Baseline','List View','Focus Mode (1 Q)']){const el=p.btn(b)[0];el.focus();p.tap(el);ok(p.d.activeElement!==el,'focus stays on '+b)}}
// -- saving blocked or full: taps still work
p=load({},{before:w=>{w.Storage.prototype.setItem=()=>{throw new w.DOMException('full','QuotaExceededError')}}});p.ev('openQuizWith({preset:"day1"})');cur(p).answer.forEach(a=>p.tap(`[data-opt="${a}"]`));p.tap(chk(p));ok(p.d.querySelector('.exp-box'),'works when saving fails');ok(!p.errs.length,'no errors '+p.errs[0]);
// -- two tabs
{const a=load();a.ev('openQuizWith({preset:"day1"})');const old=a.save();cur(a).answer.forEach(x=>a.tap(`[data-opt="${x}"]`));a.tap(chk(a));const b=load(old);b.w.localStorage.setItem(KEY,a.save()[KEY]);b.d.dispatchEvent(new b.w.Event('visibilitychange'));b.ev('state.easyDone.easy_01=true;saveState()');const s=JSON.parse(b.save()[KEY]);ok(Object.keys(s.masteredIds).length===1&&s.easyDone.easy_01,'an old tab keeps newer progress')}
// -- flashcards: rating never skips a card
for(const mode of ['review','due','all']){p=load();p.tap('.nav-item[data-tab="tab-flashcards"]');p.tap(`#flashFilters [data-fmode="${mode}"]`);const seen=[];const t=p.ev('flashDeck.length');for(let i=0;i<t&&i<40;i++){seen.push(p.ev('flashDeck[flashIndex].id'));p.tap('#flashCardBody');p.press(/^Got It/);if(p.ev('flashDeck.length')===0)break}ok(new Set(seen).size===36,'cards seen in '+mode+' '+new Set(seen).size)}
console.log('quiz:',n,'checks',fails,'failed');process.exitCode=fails?1:0;
