// Progress saved by each version that was live on Dec 25 must open unchanged in the new page.
const {JSDOM}=require('jsdom');const fs=require('fs');const {execSync}=require('child_process');
const ROOT=require('path').join(__dirname,'..'),KEY='ccaf_study_hub_v1';let fails=0,n=0;const ok=(c,m)=>{n++;if(!c){fails++;console.log('FAIL',m)}};
const open=(h,store)=>new JSDOM(h,{runScripts:'dangerously',url:'https://x.test/',beforeParse(w){for(const k in store)w.localStorage.setItem(k,store[k]);w.scrollTo=()=>{};w.confirm=()=>true;w.Element.prototype.scrollIntoView=()=>{}}}).window;
const now=fs.readFileSync(ROOT+'/docs/index.html','utf8');
for(const v of ['22685c9','97bfbc3','90f389e','b4d4594','d560fa5']){
  const old=open(execSync(`git -C ${ROOT} show ${v}:docs/index.html`,{maxBuffer:1e8}).toString(),{});
  old.eval(`state.easyDone.easy_03=true;state.deepDone.deep_01=true;state.labsDone.lab_01=true;state.dayTasks.d1_study=true;state.dayNotes[1]="keep me";state.checklist[2]=true;state.flashDone.fc_02=true;sm2Update("fc_02",5);state.flaggedIds.prep_03=true;launchPreset("mock60");activeQueue.slice(0,5).forEach(id=>state.quizAnswers[id]=[...qById[id].answer]);submitMock();state.theme="dark";launchPreset("day1");toggleOption(qById[activeQueue[0]],qById[activeQueue[0]].answer[0]);checkQuestion(qById[activeQueue[0]]);currentCursor=1;toggleOption(qById[activeQueue[1]],"a");saveState()`);
  const raw=old.localStorage.getItem(KEY),a=JSON.parse(raw);const w=open(now,{[KEY]:raw});const b=JSON.parse(w.localStorage.getItem(KEY));
  for(const k of ['easyDone','deepDone','labsDone','dayTasks','dayNotes','checklist','flashDone','flashSRS','flaggedIds','missedIds','masteredIds','qStats','quizAnswers','quizChecked','mockHistory','bestScore','examsTaken','theme','planVersion'])ok(JSON.stringify(a[k])===JSON.stringify(b[k]),v+' lost '+k);
  w.document.querySelector('.nav-item[data-tab="tab-quiz"]').click();ok(w.eval('currentCursor')===1&&/1\/5 checked/.test(w.document.getElementById('quizContainer').textContent)&&w.document.querySelector('.opt-btn.selected'),v+' loses your place in the five questions');
}
{const w=open(now,{});ok(w.eval('state.selectedDay')>=1&&!w.document.querySelector('.opt-btn.selected'),'new visitor');ok(w.localStorage.getItem(KEY),'new visitor saved')}
{const w=open(now,{[KEY]:'{broken'});ok(w.document.querySelectorAll('.day-pill').length===11,'damaged save still opens')}
console.log('upgrade:',n,'checks',fails,'failed');process.exitCode=fails?1:0;
