const KEY = "cjsd-studio-v1";

function load() {
  try { return JSON.parse(localStorage.getItem(KEY)) || {}; }
  catch { return {}; }
}
function save(state) { localStorage.setItem(KEY, JSON.stringify(state)); }

const state = Object.assign({
  view: "today",
  day: "D0",
  tasks: {},
  checks: {},
  cards: {},
  cardFilter: "All",
  cardIndex: 0,
  cardFace: "front",
  speak: 0,
  drafts: {},
  scores: {},
}, load());

function persist() { save(state); render(); }

function $(id) { return document.getElementById(id); }

function daysLeft(iso) {
  const ms = new Date(iso).getTime() - Date.now();
  const days = Math.ceil(ms / 86400000);
  return days;
}

function setView(view) {
  state.view = view;
  persist();
}

function taskKey(dayId, i) { return dayId + ":" + i; }

function dayDone(day) {
  return day.tasks.every((_, i) => state.tasks[taskKey(day.id, i)]);
}

function cardQueue() {
  const all = CONTENT.cards;
  if (state.cardFilter === "All") return all;
  if (state.cardFilter === "Forgot") return all.filter(c => state.cards[c.id] === "forgot");
  return all.filter(c => c.tag === state.cardFilter);
}

function speakAvg() {
  const vals = Object.values(state.scores).filter(n => typeof n === "number");
  if (!vals.length) return null;
  return vals.reduce((a, b) => a + b, 0) / vals.length;
}

function renderNav() {
  const buttons = [
    ["today", "Today"],
    ["plan", "Day plan"],
    ["lessons", "Lessons"],
    ["cards", "Flashcards"],
    ["speak", "Speak trainer"],
    ["runbook", "24-hour runbook"],
    ["check", "Readiness"],
    ["sources", "Sources"],
  ];
  $("nav").innerHTML = buttons.map(([id, label]) =>
    `<button class="${state.view === id ? "active" : ""}" data-view="${id}">${label}</button>`
  ).join("");
  $("days").innerHTML = CONTENT.days.map(d =>
    `<button class="day-btn ${state.view === "plan" && state.day === d.id ? "active" : ""}" data-day="${d.id}">
      ${d.when} ${dayDone(d) ? '<span class="tick">✓</span>' : ""}<br>${d.title}
    </button>`
  ).join("");
}

function renderClock() {
  const exam = daysLeft(CONTENT.exam.deadline);
  const claim = daysLeft(CONTENT.exam.claimBy);
  $("clock").innerHTML = `
    <strong>${exam < 0 ? "window closed" : exam + " days"}</strong>
    <small>until 31 Jan 2027, end of the free attempt</small>
    <div style="margin-top:8px"><strong style="font-size:16px">${claim < 0 ? "claim date passed" : claim + " days"}</strong>
    <small> to claim the voucher, through 31 Dec 2026</small></div>`;
  const banner = $("banner");
  if (claim >= 0 && !state.checks["c0"]) {
    banner.className = "banner";
    banner.innerHTML = `<strong>Claim the free attempt before 31 December.</strong> Sign in on the campaign page with your SAP Universal ID and accept the terms. Opening the practice system is a different step. Do not do that yet.`;
  } else {
    banner.className = "banner ok";
    banner.innerHTML = `Voucher step marked done. The practice system stays closed until the readiness list is green and 29 January is clear.`;
  }
}

function lessonHtml(lesson) {
  const rows = lesson.rows.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join("");
  return `<article class="lesson" id="${lesson.id}">
    <span class="tag">${lesson.id}</span><span class="tag">${lesson.mins} min</span>
    <h3>${lesson.title}</h3>
    <p><strong>Summary.</strong> ${lesson.summary}</p>
    <p><strong>Core difference.</strong> ${lesson.difference}</p>
    <p><strong>Analogy.</strong> ${lesson.analogy}</p>
    <div class="table-wrap"><table><thead><tr><th>Piece</th><th>What to remember</th></tr></thead><tbody>${rows}</tbody></table></div>
    <p><strong>Exam shortcut.</strong> ${lesson.shortcut}</p>
  </article>`;
}

function render() {
  renderNav();
  renderClock();
  const main = $("main");
  if (state.view === "today") main.innerHTML = viewToday();
  else if (state.view === "plan") main.innerHTML = viewPlan();
  else if (state.view === "lessons") main.innerHTML = viewLessons();
  else if (state.view === "cards") main.innerHTML = viewCards();
  else if (state.view === "speak") main.innerHTML = viewSpeak();
  else if (state.view === "runbook") main.innerHTML = viewRunbook();
  else if (state.view === "check") main.innerHTML = viewCheck();
  else main.innerHTML = viewSources();
  bind();
}

function viewToday() {
  const avg = speakAvg();
  const doneTasks = Object.values(state.tasks).filter(Boolean).length;
  const allTasks = CONTENT.days.reduce((n, d) => n + d.tasks.length, 0);
  const checks = CONTENT.checklist.filter((_, i) => state.checks["c" + i]).length;
  const mastered = CONTENT.cards.filter(c => state.cards[c.id] === "got").length;
  const next = CONTENT.days.find(d => !dayDone(d)) || CONTENT.days[CONTENT.days.length - 1];
  return `<h2>Today</h2>
    <p class="muted">Personal studio for ${CONTENT.exam.name} (${CONTENT.exam.code}). Same shape as the CCA studio: plan, short lessons, cards, and a trainer. This exam is spoken and hands-on, so the trainer is a talk track, not A–E questions. Practice prompts are original. They are not SAP items.</p>
    <div class="grid">
      <div class="card"><h3>Next block</h3><p><strong>${next.when}</strong><br>${next.title}</p>
        <button class="btn primary" data-day="${next.id}">Open it</button></div>
      <div class="card"><h3>Readiness</h3>
        <p>Plan ${doneTasks}/${allTasks} · Cards ${mastered}/${CONTENT.cards.length} · Speak avg ${avg ? avg.toFixed(1) : "–"} / 5 · Gates ${checks}/${CONTENT.checklist.length}</p>
        <div class="progress"><div style="width:${Math.round(100 * checks / CONTENT.checklist.length)}%"></div></div>
        <p class="muted">Aim for 4 or 5 on every speak prompt before you enroll in the practice system.</p></div>
    </div>
    <div class="card" style="margin-top:12px"><h3>Order of operations</h3>
      <ol>
        <li>Claim the voucher by 31 December 2026.</li>
        <li>Finish the learning journey. Do the talk tracks in this studio.</li>
        <li>On 29 January, enroll in the practice system and build what that screen asks.</li>
        <li>Save the solutions, then start the AI roleplay inside the same 24 hours.</li>
      </ol>
      <p class="muted">One FAQ answer still says the attempt ends 31 December 2026. The campaign page and SAP's extension mail say claimed attempts finish by 31 January 2027. Trust the date printed on your own certification page.</p>
    </div>`;
}

function viewPlan() {
  const day = CONTENT.days.find(d => d.id === state.day) || CONTENT.days[0];
  const items = day.tasks.map((t, i) => {
    const k = taskKey(day.id, i);
    return `<label class="check"><input type="checkbox" data-task="${k}" ${state.tasks[k] ? "checked" : ""}> <span>${t}</span></label>`;
  }).join("");
  return `<h2>${day.when}</h2><p>${day.title}</p><div class="card">${items}</div>
    <p class="muted">Checked items stay in this browser.</p>`;
}

function viewLessons() {
  return `<h2>Eight lessons</h2>
    <p class="muted">Each one is summary, difference, analogy, table, shortcut. About ${CONTENT.lessons.reduce((n, l) => n + l.mins, 0)} minutes if you read straight through.</p>
    ${CONTENT.lessons.map(lessonHtml).join("")}`;
}

function viewCards() {
  const queue = cardQueue();
  const card = queue[Math.min(state.cardIndex, Math.max(queue.length - 1, 0))];
  const filters = ["All", "Rules", "Design", "Exam day", "Forgot"].map(f =>
    `<button class="btn ${state.cardFilter === f ? "primary" : ""}" data-filter="${f}">${f}</button>`
  ).join("");
  const mastered = CONTENT.cards.filter(c => state.cards[c.id] === "got").length;
  if (!card) {
    return `<h2>Flashcards</h2><div class="row">${filters}</div><p>Nothing in this pile.</p>`;
  }
  return `<h2>Flashcards</h2>
    <p class="muted">${mastered} / ${CONTENT.cards.length} marked got it. <kbd>Space</kbd> flips, <kbd>K</kbd> got it, <kbd>R</kbd> forgot, arrows move.</p>
    <div class="row">${filters}</div>
    <div class="flash card" id="flash" style="margin-top:12px">
      <div><span class="tag">${card.tag}</span>
      <h3>${state.cardFace === "front" ? card.front : card.back}</h3>
      <p class="muted">${state.cardFace === "front" ? "Tap or press space" : card.front}</p></div>
    </div>
    <div class="row" style="margin-top:10px">
      <button class="btn" data-card="prev">Prev</button>
      <button class="btn bad" data-card="forgot">Forgot</button>
      <button class="btn good" data-card="got">Got it</button>
      <button class="btn" data-card="next">Next</button>
      <span class="muted">${Math.min(state.cardIndex, queue.length - 1) + 1} / ${queue.length}</span>
    </div>`;
}

function viewSpeak() {
  const p = CONTENT.prompts[state.speak];
  const score = state.scores[p.id];
  const vals = [1, 2, 3, 4, 5].map(n =>
    `<button class="btn ${score === n ? "primary" : ""}" data-score="${n}">${n}</button>`
  ).join("");
  const avg = speakAvg();
  return `<h2>Speak trainer</h2>
    <p class="muted">Answer out loud or in the box, then open the model. Score yourself the way a roleplay grades meaning: 1 insufficient, 3 adequate, 5 excellent. Average now: ${avg ? avg.toFixed(1) : "–"}. These prompts are original practice.</p>
    <div class="prompt">
      <span class="tag">${p.id}</span><span class="tag">${state.speak + 1} / ${CONTENT.prompts.length}</span>
      <h3>${p.title}</h3>
      <p>${p.ask}</p>
      <textarea id="draft" placeholder="Say it, then jot the points you actually said.">${state.drafts[p.id] || ""}</textarea>
      <div class="row" style="margin-top:8px">
        <button class="btn" id="reveal">Show a strong answer</button>
        <button class="btn" data-speak="prev">Prev</button>
        <button class="btn" data-speak="next">Next</button>
      </div>
      <div id="model" class="hidden">
        <hr class="sep">
        <p><strong>A strong answer.</strong> ${p.strong}</p>
        <p><strong>What misses.</strong> ${p.miss}</p>
        <div class="row">Score ${vals}</div>
      </div>
    </div>`;
}

function viewRunbook() {
  return `<h2>24-hour runbook</h2>
    <p class="muted">Use this on 29 January, after the readiness list is green. Times are a suggestion for a normal working day.</p>
    <div class="card"><table>
      <tr><th>When</th><th>Do this</th></tr>
      <tr><td>08:30</td><td>Enroll in the practice system. The clock starts now. Read every task before you click create.</td></tr>
      <tr><td>09:00</td><td>Build the new agent the screen names. Intent, boundary, tools, human step on any write, three tests.</td></tr>
      <tr><td>12:30</td><td>Break. Then build the extension. Pick the catalog agent the task names. Instructions only, unless the UI offers more.</td></tr>
      <tr><td>15:30</td><td>If the task also asks for an n8n workflow, build that fixed sequence and replay one record.</td></tr>
      <tr><td>17:30</td><td>Save everything. Write the solution names. Confirm you can open each one. Eat.</td></tr>
      <tr><td>18:30</td><td>Start the exam only if the artifacts are still there. Share the Studio window. Show, then explain.</td></tr>
      <tr><td>If it slips</td><td>Stop for sleep and finish the next morning. The window is 24 hours from enroll, not until midnight.</td></tr>
    </table></div>
    <div class="card" style="margin-top:12px">
      <h3>Roleplay habits</h3>
      <ul>
        <li>Name the solution before you click it.</li>
        <li>Point at the instruction that forbids the dangerous action.</li>
        <li>Point at the test, not at a promise that you tested.</li>
        <li>If you do not know a click, say what you are looking for and use the task text. Do not invent a menu.</li>
      </ul>
    </div>`;
}

function viewCheck() {
  const items = CONTENT.checklist.map((item, i) =>
    `<label class="check"><input type="checkbox" data-check="c${i}" ${state.checks["c" + i] ? "checked" : ""}> <span>${item[0]}</span></label>`
  ).join("");
  const ready = CONTENT.checklist.every((_, i) => state.checks["c" + i]);
  return `<h2>Readiness</h2>
    <div class="card">${items}</div>
    <p>${ready ? "List is complete. You can enroll on the morning you blocked." : "Leave the practice system alone until this list is complete."}</p>`;
}

function viewSources() {
  const rows = CONTENT.sources.map(s => `<tr><td>${s[0]}</td><td><a href="${s[1]}">${s[1]}</a></td></tr>`).join("");
  return `<h2>Sources</h2>
    <p class="muted">Official pages win when they disagree with this studio. Learner reports of specific practice tasks are labeled as reports inside the lessons.</p>
    <div class="table-wrap"><table>${rows}</table></div>
    <div class="card" style="margin-top:12px">
      <h3>What this page will not pretend</h3>
      <p>It does not contain the live practice-system task text, the scored rubric wording, or a recording of the avatar. Public write-ups say the certification page lists about 2 hours and a 60% cut score. Read that page yourself before you start. A Dec 2026 SAP post says instruction extensions are the generally available type. If your studio shows tools or hooks, follow the studio.</p>
    </div>`;
}

function bind() {
  document.querySelectorAll("[data-view]").forEach(btn => {
    btn.onclick = () => setView(btn.dataset.view);
  });
  document.querySelectorAll("[data-day]").forEach(btn => {
    btn.onclick = () => { state.view = "plan"; state.day = btn.dataset.day; persist(); };
  });
  document.querySelectorAll("[data-task]").forEach(box => {
    box.onchange = () => { state.tasks[box.dataset.task] = box.checked; persist(); };
  });
  document.querySelectorAll("[data-check]").forEach(box => {
    box.onchange = () => { state.checks[box.dataset.check] = box.checked; persist(); };
  });
  document.querySelectorAll("[data-filter]").forEach(btn => {
    btn.onclick = () => { state.cardFilter = btn.dataset.filter; state.cardIndex = 0; state.cardFace = "front"; persist(); };
  });
  const flash = $("flash");
  if (flash) flash.onclick = () => { state.cardFace = state.cardFace === "front" ? "back" : "front"; persist(); };
  document.querySelectorAll("[data-card]").forEach(btn => {
    btn.onclick = () => moveCard(btn.dataset.card);
  });
  const draft = $("draft");
  if (draft) {
    draft.oninput = () => {
      state.drafts[CONTENT.prompts[state.speak].id] = draft.value;
      save(state);
    };
  }
  const reveal = $("reveal");
  if (reveal) reveal.onclick = () => { $("model").classList.remove("hidden"); };
  document.querySelectorAll("[data-speak]").forEach(btn => {
    btn.onclick = () => {
      const delta = btn.dataset.speak === "next" ? 1 : -1;
      state.speak = (state.speak + delta + CONTENT.prompts.length) % CONTENT.prompts.length;
      persist();
    };
  });
  document.querySelectorAll("[data-score]").forEach(btn => {
    btn.onclick = () => {
      state.scores[CONTENT.prompts[state.speak].id] = Number(btn.dataset.score);
      persist();
    };
  });
}

function moveCard(action) {
  const queue = cardQueue();
  if (!queue.length) return;
  const card = queue[Math.min(state.cardIndex, queue.length - 1)];
  if (action === "got") state.cards[card.id] = "got";
  if (action === "forgot") state.cards[card.id] = "forgot";
  if (action === "prev") state.cardIndex = Math.max(0, state.cardIndex - 1);
  else state.cardIndex = (Math.min(state.cardIndex, queue.length - 1) + 1) % queue.length;
  state.cardFace = "front";
  persist();
}

document.addEventListener("keydown", (event) => {
  const typing = ["TEXTAREA", "INPUT"].includes(document.activeElement.tagName);
  if (typing) return;
  if (state.view === "cards") {
    if (event.code === "Space") { event.preventDefault(); state.cardFace = state.cardFace === "front" ? "back" : "front"; persist(); }
    if (event.key === "k" || event.key === "K") moveCard("got");
    if (event.key === "r" || event.key === "R") moveCard("forgot");
    if (event.key === "ArrowRight") moveCard("next");
    if (event.key === "ArrowLeft") moveCard("prev");
  }
});

render();
