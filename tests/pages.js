// Every page, lesson, document and link: no raw marks, no dead buttons, valid links.
const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(process.argv[2]||__dirname+'/../docs/index.html','utf8');
let fails=0,n=0;const seenF=new Set();const ok=(c,m)=>{n++;if(!c){fails++;if(!seenF.has(m)){seenF.add(m);console.log('FAIL',m)}}};
const errs=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>{if(!/Not implemented/.test(e.message))errs.push(e.message+(e.detail&&e.detail.stack||''))});
const dom=new JSDOM(html,{runScripts:'dangerously',url:'https://x.test/',virtualConsole:vc,beforeParse(w){w.scrollTo=()=>{};w.confirm=()=>true;w.Element.prototype.scrollIntoView=()=>{}}});
const w=dom.window,d=w.document,ev=s=>w.eval(s);
const ids=new Set(ev('Object.keys(DATA.docs)')),decks=new Set(ev('DATA.deepLessons.map(x=>x.id)')),labs=new Set(ev('DATA.handsOn.map(x=>x.id)')),sets=new Set(ev('Object.keys(DATA.quizSets)'));
const links=new Map();
function scan(root,where){
  const c=root.cloneNode(true);c.querySelectorAll('pre,code,script,style,textarea').forEach(x=>x.replaceWith(w.document.createTextNode(' \u00b7 ')));
  // text of each block on its own, so marks can be placed
  const t=c.textContent.replace(/\s+/g,' ');
  const m=t.match(/`|\*\*|\]\(|&(amp|lt|gt|quot|nbsp);|\bundefined\b|\bNaN\b|\[object|\uFFFD|â€|\u0000|(^|\s)#{2,6}\s|<\/?[a-z]+>|\|\s*-{3}/);
  ok(!m,where+': raw "'+(m&&m[0])+'" in "'+(m&&t.slice(Math.max(0,m.index-45),m.index+45))+'"');
  ok(!/\[object|undefined/.test([...root.querySelectorAll('pre')].map(x=>x.textContent).filter(x=>/^\s*(\[object|undefined)/.test(x)).join()),where+': code box broken');
  root.querySelectorAll('table').forEach(tb=>{const k=[...tb.rows].map(r=>[...r.cells].reduce((a,x)=>a+x.colSpan,0));ok(new Set(k).size===1,where+': table rows of '+[...new Set(k)].join(' and ')+' cells: '+tb.textContent.trim().slice(0,50))});
  root.querySelectorAll('ul,ol').forEach(l=>ok([...l.children].every(x=>['LI'].includes(x.tagName)),where+': broken list'));
  root.querySelectorAll('pre').forEach(p=>ok(p.textContent.trim(),where+': empty code box'));
  root.querySelectorAll('a').forEach(a=>{const h=a.getAttribute('href');if(!h){ok(false,where+': link with no address '+a.textContent);return}
    if(/^https?:/.test(h)){if(!links.has(h))links.set(h,where);ok(a.target==='_blank',where+': link leaves the site in the same tab '+h)}
    else if(h.startsWith('#'))ok(h.length>1&&(d.getElementById(h.slice(1))||root.querySelector('[id="'+h.slice(1)+'"]')),where+': dead link '+h+' "'+a.textContent+'"');
    else ok(false,where+': dead link '+h+' "'+a.textContent+'"')});
  root.querySelectorAll('img').forEach(i=>ok(/^(https:|data:)/.test(i.getAttribute('src')||''),where+': image '+i.getAttribute('src')));
  for(const [a,set] of [['opendoc',ids],['opendeep',decks],['openlab',labs],['practise',sets]])root.querySelectorAll(`[data-${a}]`).forEach(b=>ok(set.has(b.dataset[a]),where+`: button to missing ${a} `+b.dataset[a]));
  root.querySelectorAll('button').forEach(b=>ok(b.textContent.trim(),where+': empty button '+b.outerHTML.slice(0,80)));
}
for(const id of ids){ev(`openReader(${JSON.stringify(id)})`);scan(d.getElementById('readerModal'),'doc '+id);ok(d.getElementById('readerContent').textContent.trim().length>200,'doc too short '+id)}ev('closeReader()');
for(let i=1;i<=11;i++){ev(`state.selectedDay=${i};switchTab("tab-days")`);scan(d.getElementById('tab-days'),'day '+i)}
for(const t of ['tab-deep','tab-easy','tab-labs','tab-cheat','tab-resources','tab-analytics','tab-quiz']){if(!d.getElementById(t)){ok(false,'no tab '+t);continue}ev(`switchTab("${t}")`);scan(d.getElementById(t),t)}
scan(d.getElementById('sidebar'),'menu');
ev('activeFlashMode="all";flashIndex=0');for(let i=0;i<36;i++)for(const f of [false,true]){ev(`flashIndex=${i};flashFlipped=${f};renderFlashcards()`);scan(d.getElementById('tab-flashcards'),'card '+(i+1)+(f?' back':' front'))}
for(const id of ev('liveQs.map(q=>q.id)')){ev(`activeQueue=["${id}"];quizMode="drill";showScorecard=false;listView=false;showHint=true;examPaused=false;delete state.quizChecked["${id}"];renderQuiz()`);scan(d.getElementById('quizContainer'),id);ev(`state.quizAnswers["${id}"]=[...qById["${id}"].answer];state.quizChecked["${id}"]=true;renderQuiz()`);scan(d.getElementById('quizContainer'),id+' after');ok(d.querySelector('#quizContainer .exp-box').textContent.startsWith('\n')&&/Correct!/.test(d.querySelector('.exp-box').textContent),id+' key works')}
ok(!errs.length,'errors '+errs[0]);
const search=d.getElementById('librarySearch');search.value='hooks';search.dispatchEvent(new w.Event('input'));ok(d.querySelectorAll('#libraryList button').length>0,'library search');search.value='zzzz';search.dispatchEvent(new w.Event('input'));ok(/No documents/.test(d.getElementById('libraryList').textContent),'library none');
console.log('pages:',n,'checks',fails,'failed,',seenF.size,'kinds;',links.size,'outside links');process.exitCode=fails?1:0;
