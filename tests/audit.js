const {JSDOM}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(__dirname+'/../docs/index.html','utf8');
const D=JSON.parse(JSON.stringify(eval('('+html.match(/const DATA = (.*);\n/)[1]+')')));
const live=D.quiz.questions.filter(q=>!q.retired);const bad=[];
const RAW=s=>{const t=String(s).replace(/`[^`]+`/g,'').replace(/\*\*[^*]+\*\*/g,'');const m=t.match(/`|\*\*|\]\(http|&(amp|lt|gt|quot|#\d+);|undefined|\[object|\uFFFD|â€|<\/?[a-z]+>|\\n|TODO|\s#{2,} |_{2}[a-z]+_{2}(?!\.)/);return m&&m[0]+' in '+t.slice(Math.max(0,m.index-30),m.index+30)};
const seen={};
for(const q of live){const b=m=>bad.push(q.id+': '+m);const o=Object.keys(q.options);
 if(o.length<4)b('options '+o.length);if(o.join()!==[...o].sort().join())b('option order');if(!Array.isArray(q.answer)||!q.answer.length||q.answer.some(a=>!o.includes(a)))b('answer '+q.answer);
 if(new Set(Object.values(q.options).map(x=>x.trim().toLowerCase())).size!==o.length)b('same option twice');
 const multi=/(select|choose|pick|which) (two|three|2|3)/i.exec(q.stem);const cnt=multi?({two:2,three:3}[multi[2].toLowerCase()]||+multi[2]):1;if(cnt!==q.answer.length)b('asks for '+cnt+', answers '+q.answer.length+': '+q.stem.slice(-90));
 if(!q.why&&(!q.explanation||q.explanation.length<40))b('explanation '+q.explanation);if(q.why&&Object.keys(q.why).sort().join()!==o.join())b('why keys');
 if(!q.shortcutHint||q.shortcutHint.length<10)b('hint');if(!D.docs[q.easyLessonId])b('lesson '+q.easyLessonId);if(!/^d[1-5]$/.test(q.domain))b('domain');if(q.scenario&&!D.quiz.scenarios.find(s=>s.id===q.scenario))b('scenario '+q.scenario);if(!q.source)b('source');
 for(const [k,v] of [['stem',q.stem],['hint',q.shortcutHint],['exp',q.explanation||''],...Object.entries(q.options),...Object.entries(q.why||{})]){const r=RAW(v);if(r)b(k+' raw '+r)}
 // explanation letters that disagree with the key
 const e=(q.explanation||'');const l=[...e.matchAll(/\b(?:option|answer|choice)s? \(?([A-E])\)?\b/gi)].map(m=>m[0]);if(l.length)b('mentions '+l.join(', ')+' ans '+q.answer+' :: '+e.slice(0,160));
 for(const [k,v] of [...Object.entries(q.options),['stem',q.stem],['hint',q.shortcutHint]])if(/\b(option|answer|choice)s? \(?[A-E]\)?\b|all of the above|both [A-D] and/i.test(v))b(k+' letter ref '+v.slice(0,100));
 const key=q.stem.trim().toLowerCase();if(seen[key])b('same stem as '+seen[key]);seen[key]=q.id;}
for(const [k,s] of Object.entries(D.quizSets)){const x=s.ids.filter(i=>!live.find(q=>q.id===i));if(x.length||new Set(s.ids).size!==s.ids.length)bad.push('set '+k+' '+x)}
for(const s of D.quiz.scenarios){const r=RAW(s.text+s.title);if(r)bad.push('scenario '+s.id+' '+r)}
console.log(live.length,'live; answer letters',live.reduce((a,q)=>(q.answer.forEach(x=>a[x]=(a[x]||0)+1),a),{}),'\n'+bad.join('\n'));
// longest option is the answer?
console.log('answer is longest:',live.filter(q=>q.answer.length===1&&Object.entries(q.options).sort((a,b)=>b[1].length-a[1].length)[0][0]===q.answer[0]).length);
