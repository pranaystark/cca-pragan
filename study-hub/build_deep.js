// Puts DEEP_LESSONS.md, HANDS_ON_LABS.md, TRY_ITS.md and their questions on the live site (docs/index.html).
// Run from the repo root:  node study-hub/build_deep.js
// Safe to run again after an edit: it replaces what it added before.
const fs = require("fs");
const path = require("path");
const root = path.join(__dirname, "..");
const sitePath = path.join(root, "docs", "index.html");
const questions = [...require("./deep_questions.js"), ...require("./lab_questions.js")];

const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
function inline(s) {
  const code = [];
  s = s.replace(/`([^`]+)`/g, (_, c) => `\u0000${code.push(`<code>${esc(c)}</code>`) - 1}\u0000`);
  s = esc(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>");
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => code[i]);
}

// The word after ``` in HANDS_ON_LABS.md says what a box is for.
const boxes = {
  sh: ["Paste this into the Terminal", true],
  optional: ["Optional. Paste this into the Terminal", true],
  out: ["You should see", false],
  about: ["You should see about this", false],
  like: ["You should see something like this. Claude's words will differ", false]
};

// A small Markdown reader for just what DEEP_LESSONS.md and HANDS_ON_LABS.md use.
function toHtml(md) {
  const lines = md.split("\n");
  const out = [];
  let i = 0;
  const isBlock = l => /^(### |```|\||- |\d+\. |> |\?\? |!! |---$)/.test(l);
  while (i < lines.length) {
    const l = lines[i];
    if (!l.trim() || l === "---") { i++; continue; }
    if (l.startsWith("### ")) { out.push(`<h3>${inline(l.slice(4))}</h3>`); i++; continue; }
    if (l.startsWith("```")) {
      const body = [], box = boxes[l.slice(3)];
      for (i++; !lines[i].startsWith("```"); i++) body.push(lines[i]);
      i++;
      if (box) {
        out.push(`<div class="code-tag">${box[0]}</div><div class="code-wrap${box[1] ? "" : " code-out"}">` +
          (box[1] ? `<button type="button" class="copy-btn" data-copycode>Copy</button>` : "") + `<pre><code>${esc(body.join("\n"))}</code></pre></div>`);
        continue;
      }
      out.push(`<div class="code-wrap"><pre><code>${esc(body.join("\n"))}</code></pre></div>`);
      continue;
    }
    if (l.startsWith("|")) {
      const rows = [];
      for (; i < lines.length && lines[i].startsWith("|"); i++) {
        rows.push(lines[i].replace(/^\||\|$/g, "").split(/(?<!\\)\|/).map(c => c.trim()));
      }
      const [head, , ...body] = rows;
      out.push(`<div class="table-wrap"><table><tr>${head.map(c => `<th>${inline(c)}</th>`).join("")}</tr>` +
        body.map(r => `<tr>${r.map(c => `<td>${inline(c)}</td>`).join("")}</tr>`).join("") + `</table></div>`);
      continue;
    }
    if (/^- /.test(l) || /^\d+\. /.test(l)) {
      const tag = l.startsWith("- ") ? "ul" : "ol";
      const re = tag === "ul" ? /^- / : /^\d+\. /;
      const items = [];
      for (; i < lines.length && re.test(lines[i]); i++) items.push(`<li>${inline(lines[i].replace(re, ""))}</li>`);
      out.push(`<${tag}>${items.join("")}</${tag}>`);
      continue;
    }
    if (l.startsWith("> ")) { out.push(`<blockquote>${inline(l.slice(2))}</blockquote>`); i++; continue; }
    if (l.startsWith("?? ")) {
      out.push(`<details class="recall"><summary>${inline(l.slice(3))}</summary><p>${inline(lines[i + 1].slice(3))}</p></details>`);
      i += 2;
      continue;
    }
    const para = [];
    for (; i < lines.length && lines[i].trim() && !isBlock(lines[i]); i++) para.push(lines[i]);
    out.push(`<p>${inline(para.join(" "))}</p>`);
  }
  return out.join("\n");
}

const badges = { d1: "D1 · 27%", d2: "D2 · 18%", d3: "D3 · 20%", d4: "D4 · 20%", d5: "D5 · 15%" };
const md = fs.readFileSync(path.join(root, "DEEP_LESSONS.md"), "utf8");
const readMeta = block => {
  const meta = {};
  block.match(/<!-- (.+?) -->/)[1].split(" | ").forEach(p => { const k = p.indexOf(":"); meta[p.slice(0, k)] = p.slice(k + 1).trim(); });
  return meta;
};

const labMd = fs.readFileSync(path.join(root, "HANDS_ON_LABS.md"), "utf8");
const labs = labMd.split(/^## Lab /m).slice(1).map(block => {
  const [, num, title] = block.match(/^(\d+): (.+)/);
  const meta = readMeta(block);
  const ids = questions.filter(q => q.lab === meta.id).map(q => q.id);
  const html = (meta.deep ? `<p class="lab-facts"><strong>Time:</strong> ${meta.minutes} minutes · <strong>You need:</strong> ${esc(meta.needs)} · <strong>Cost:</strong> ${esc(meta.cost)}</p>\n` : "") +
    toHtml(block.slice(block.indexOf("-->") + 3)) +
    (ids.length ? `\n<h3>Check</h3>\n<p>Exam-style questions about what you just saw.</p>\n<p class="practise"><button type="button" class="btn btn-primary" data-practise="${meta.id}">Check yourself: ${ids.length} questions &rarr;</button></p>` : "");
  return { id: meta.id, num: Number(num), title: title.trim(), domain: meta.domain, badge: badges[meta.domain], minutes: Number(meta.minutes), needs: meta.needs, cost: meta.cost, deep: meta.deep, html, questions: ids };
});

const tries = fs.readFileSync(path.join(root, "TRY_ITS.md"), "utf8").split(/^## /m).slice(1).map(block => {
  const [, num, where] = block.match(/^(\d+) \| (.+)/);
  return { id: "easy_" + num.padStart(2, "0"),
    html: `<!--try--><details class="try-it"><summary>Try it: 5 minutes, optional <span>${esc(where)}</span></summary>${toHtml(block.slice(block.indexOf("\n") + 1))}</details><!--/try-->` };
});

const lessons = md.split(/^## Deep Lesson /m).slice(1).map(block => {
  const [, num, title] = block.match(/^(\d+): (.+)/);
  const meta = readMeta(block);
  const ids = questions.filter(q => q.lesson === meta.id && !q.lab).map(q => q.id);
  const lab = labs.find(l => l.deep === meta.id);
  const links = meta.sources.split(" ").map(u => `<a href="${u}" target="_blank" rel="noreferrer">${esc(u.replace(/^https:\/\/(www\.)?/, "").split("/")[0])}</a>`);
  const html = toHtml(block.slice(block.indexOf("-->") + 3)) +
    `\n<p class="practise"><button type="button" class="btn btn-primary" data-practise="${meta.id}">Practise this topic: ${ids.length} questions &rarr;</button> ` +
    `<button type="button" class="btn" data-openlab="${lab.id}">Try it yourself: Lab ${lab.num}, ${lab.minutes} min &rarr;</button></p>` +
    `\n<p class="lesson-src">Read more in the docs: ${links.join(" · ")}</p>`;
  return { id: meta.id, num: Number(num), domain: meta.domain, badge: badges[meta.domain], minutes: Number(meta.minutes), easy: meta.easy, title: title.trim(), html, questions: ids };
});

// Which lesson is behind each question, so that "read the lesson" opens the right one.
const lessonFor = {};
const put = (lesson, ids) => ids.split(" ").forEach(id => { lessonFor[id] = lesson; });
put("easy_01", "paul_51 plat_01");
put("easy_03", "prep_09 prep_10 plat_18 paul_53 paul_58");
put("easy_05", "prep_01 prep_11 ujj_d1_05 ujj_d1_06 ujj_d1_10 plat_14 plat_15 paul_02 paul_04 paul_08 paul_11 plat_07");
put("easy_06", "prep_04 prep_05 prep_12 ujj_d1_01 ujj_d1_02 ujj_d1_04 plat_34 paul_48");
put("easy_07", "prep_07 prep_16 ujj_d2_02 ujj_d2_10 plat_20 plat_40 paul_07 paul_46 paul_57 plat_02");
put("easy_08", "ujj_d4_01 ujj_d4_05 ujj_d4_10 plat_29");
put("easy_09", "prep_03 ujj_d2_05 plat_35 plat_43 paul_03 paul_06 paul_09 paul_12 plat_08");
put("easy_10", "prep_14 ujj_d2_01 ujj_d2_03 ujj_d2_04 ujj_d2_06 ujj_d2_09 paul_44");
put("easy_11", "ujj_d3_05 ujj_d3_07 new_01 paul_37 paul_41 plat_04");
put("easy_12", "prep_21 ujj_d3_10 new_03 new_04 new_05 paul_33 paul_35 paul_36 paul_38 paul_39 paul_43");
put("easy_13", "prep_17 prep_18 prep_19 ujj_d3_01 ujj_d3_04 ujj_d3_08 plat_24 paul_59");
put("easy_14", "prep_20 ujj_d3_03 ujj_d3_06 plat_25 plat_26 paul_16 paul_24 paul_25 paul_26 paul_32 paul_34 paul_45 plat_05 plat_10");
put("easy_15", "prep_23 prep_24 prep_28 ujj_d4_02 ujj_d4_03 ujj_d4_06 ujj_d4_07 ujj_d4_08 ujj_d4_09 plat_38 paul_20 paul_22 paul_23 paul_28 paul_29 paul_31 paul_47 paul_52 paul_60");
put("easy_16", "prep_26 ujj_d4_04 ujj_d1_07");
put("easy_17", "prep_27 new_10 paul_17 paul_18 paul_19 paul_21 paul_27 paul_30 plat_11 plat_12");
put("easy_18", "ujj_d2_08 ujj_d5_02 ujj_d5_04 ujj_d5_10 plat_30 plat_32 plat_42 paul_13 paul_14");
put("easy_19", "ujj_d1_08 plat_17 plat_33 new_11 paul_49 paul_50 paul_55 plat_03");
put("easy_20", "prep_08 ujj_d5_08 plat_13 new_12 paul_05");
put("easy_21", "ujj_d3_02 ujj_d3_09 plat_37 new_06 new_07 new_08 new_09 new_14");
put("deep_02", "paul_10 paul_15 paul_56 plat_09");
put("deep_03", "new_02 paul_40 paul_42 plat_06");
put("deep_04", "new_13 paul_54");
put("deep_05", "prep_30 ujj_d5_03 paul_01");

const sets = {
  day2: ["Day 2: agents, subagents and sessions (10 questions)", "deep_sub1 deep_sub2 deep_sub3 deep_sub4 deep_sub5 prep_09 plat_18 prep_04 prep_05 prep_12"],
  day3: ["Day 3: tool_choice, tools and MCP (10 questions)", "deep_tc1 deep_tc2 deep_tc3 deep_tc4 deep_tc5 deep_mcp1 deep_mcp2 prep_16 prep_03 prep_14"],
  day4: ["Day 4: Claude Code setup and path rules (10 questions)", "deep_rule1 deep_rule2 deep_rule3 deep_rule4 ujj_d3_05 ujj_d3_07 new_01 new_03 new_04 prep_21"],
  day5: ["Day 5: hooks, CI, case facts and the December topics (10 questions)", "deep_fact1 deep_fact2 prep_17 prep_18 prep_20 deep_iter1 deep_iter2 new_06 new_07 new_09"],
  day6: ["Day 6: prompts, structured output and batches (10 questions)", "deep_tc6 deep_tc7 deep_tc8 deep_chk1 deep_chk3 deep_chk2 prep_23 prep_24 prep_26 prep_27"],
  day7: ["Day 7: context, sources and reliability (10 questions)", "deep_src1 deep_src2 deep_src3 deep_src4 deep_fact3 deep_fact4 new_11 new_12 prep_08 plat_42"]
};

const days = {
  1: { deep: ["deep_01"], deepNote: "Have 10 more minutes tonight? Read this one on tool_choice. It comes back on Sunday, so tonight is optional." },
  2: { minutes: "45 min", docs: "easy_03 easy_05 deep_06 easy_06", study: "Read Easy Lessons 3 and 5, then Deep Lesson 6 on starting subagents, then Easy Lesson 6. This topic carries the most marks.",
       drill: "Answer 10 questions on what you just read. The first five go with the deep lesson. Read why the other options are wrong." },
  3: { minutes: "50 min", title: "tool_choice, tools and MCP", docs: "easy_07 deep_01 easy_09 deep_02 easy_10", study: "Read Easy Lesson 7, then Deep Lesson 1 on tool_choice. Then Easy Lesson 9, Deep Lesson 2 and Easy Lesson 10. Short on time? Read Deep Lesson 1 first.",
       drill: "Answer 10 questions. The first five are on tool_choice. Any you miss come back in tomorrow's warm-up." },
  4: { minutes: "40 min", docs: "easy_11 easy_12 deep_03", study: "Read Easy Lessons 11 and 12, then Deep Lesson 3 on rules that load only for some files.",
       drill: "Answer 10 questions on where each instruction belongs and which built-in tool to use." },
  5: { minutes: "45 min", docs: "easy_13 easy_14 easy_21 deep_04", study: "Read Easy Lessons 13 and 14, then Lesson 21, which covers what Anthropic added in December. Then Deep Lesson 4 on keeping exact facts.",
       drill: "Answer 10 questions on hooks, CI, case facts and the December topics." },
  6: { minutes: "50 min", docs: "easy_08 easy_15 easy_16 easy_17 deep_07", study: "Read Easy Lesson 8, then 15, 16 and 17, and Deep Lesson 7 on checking data and timing batches.",
       drill: "Answer 10 questions. The first three go back to tool_choice." },
  7: { minutes: "45 min", docs: "easy_18 easy_19 easy_20 deep_05", study: "Read Easy Lessons 18, 19 and 20, then Deep Lesson 5 on sources that disagree.",
       drill: "Answer 10 questions on long chats, sources, handing over to a person, and checking results." },
  9: { misses: true, study: "Below are the lessons behind your misses, with the most missed first. Read the part called \"How to spot it\" or the Exam Shortcut in each one." }
};

// One optional lab a day. The bigger practice projects (Labs A to F) stay in the labs tab.
const dayLabs = {
  1: ["lab_01", "It goes with the deep lesson above. Set up your computer first, which takes 10 minutes, once. If that's too much for tonight, do it on Sunday."],
  2: ["lab_06", "See what a subagent is told, word for word. Haven't set up your computer yet? That takes 10 minutes, once."],
  3: ["lab_02", "Break a tool and hear Claude give a false answer, then fix it. If you haven't done Lab 1 on tool_choice, do that one instead."],
  4: ["lab_03", "Watch a rule file load, and find out what one missing letter does."],
  5: ["lab_04", "Count which exact details survive a summary."],
  6: ["lab_07", "Four records fit the schema, and two of them are wrong. Find them in code."],
  7: ["lab_05", "It's short, and you can leave it for January 2 if you'd rather rest before tomorrow's exam."]
};

const html = fs.readFileSync(sitePath, "utf8");
const lineRe = /^(\s*const DATA = )(\{.*\})(;?)$/m;
const data = JSON.parse(html.match(lineRe)[2]);

data.deepLessons = lessons;
lessons.forEach(l => { data.docs[l.id] = { title: `Deep Lesson ${l.num}: ${l.title.replace(/`/g, "")}`, source: "DEEP_LESSONS.md", html: l.html }; });
data.deepLessons = lessons.map(({ html: _, ...rest }) => rest);

Object.keys(data.docs).filter(k => /^lab_\d\d$/.test(k)).forEach(k => delete data.docs[k]);
labs.forEach(l => { data.docs[l.id] = { title: `Lab ${l.num}: ${l.title.replace(/`/g, "")}`, source: "HANDS_ON_LABS.md", html: l.html }; });
data.handsOn = labs.map(({ html: _, ...rest }) => rest);

// The same lesson is in two places: the Easy Lessons tab, and the documents that the day pages show.
if (tries.length !== data.easyLessons.length) throw new Error("each easy lesson needs one try-it");
tries.forEach(t => [data.easyLessons.find(l => l.id === t.id), data.docs[t.id]].forEach(x => {
  x.html = x.html.replace(/\s*<!--try-->[\s\S]*<!--\/try-->/, "") + "\n" + t.html;
}));

data.quiz.questions = data.quiz.questions.filter(q => !/^(deep_|lab_\d)/.test(q.id));
questions.forEach(q => data.quiz.questions.push({
  id: q.id, domain: q.domain, stem: q.stem, ...(q.code ? { code: q.code } : {}), options: q.options, answer: [q.answer],
  explanation: q.why[q.answer], why: q.why, shortcutHint: q.hint, easyLessonId: q.lesson,
  source: "Written by Claude from the exam guide and Anthropic docs"
}));
const byId = Object.fromEntries(data.quiz.questions.map(q => [q.id, q]));
Object.entries(lessonFor).forEach(([id, lesson]) => { if (!byId[id]) throw new Error("no question " + id); byId[id].easyLessonId = lesson; });

Object.entries(sets).forEach(([k, [title, ids]]) => { data.quizSets[k] = { title, ids: ids.split(" ") }; });
lessons.forEach(l => { data.quizSets[l.id] = { title: `Practise: ${l.title.replace(/`/g, "")}`, ids: l.questions }; });

labs.filter(l => l.questions.length).forEach(l => { data.quizSets[l.id] = { title: `Lab ${l.num} check: ${l.title.replace(/`/g, "")}`, ids: l.questions }; });

Object.entries(dayLabs).forEach(([n, [id, note]]) => {
  const day = data.days.find(x => x.day === Number(n));
  day.lab = id;
  day.labNote = note;
  if (n > 1) { delete day.extra; delete day.labDocs; }
});
Object.assign(data.days.find(x => x.day === 9), { extra: "Ten more questions on your weakest topic, or a lab you haven't done yet.", openLabs: true });

Object.entries(days).forEach(([n, d]) => {
  const day = data.days.find(x => x.day === Number(n));
  const { docs, ...rest } = d;
  Object.assign(day, rest);
  if (docs) { day.easyDocs = docs.split(" ").map(id => ({ id })); day.deep = docs.split(" ").filter(x => x.startsWith("deep_")); }
});

// Labs 1 to 7 have numbers, so the six bigger ones with letters are called projects.
const project = t => t.replace(/\bLab ([A-F])\b/g, "Project $1");
data.labs.forEach(l => { l.name = project(l.name); (l.docs || []).forEach(x => { x.label = project(x.label); }); });
Object.keys(data.docs).filter(k => /^(lab_[a-z]|src_)/.test(k)).forEach(k => { data.docs[k].title = project(data.docs[k].title); });

// Everything the pages point at has to exist, and be in use.
const live = data.quiz.questions.filter(q => !q.retired);
live.forEach(q => { if (!data.docs[q.easyLessonId]) throw new Error(`${q.id} has no lesson`); });
Object.entries(data.quizSets).forEach(([k, s]) => s.ids.forEach(id => { if (!byId[id] || byId[id].retired) throw new Error(`${k}: ${id}`); }));
data.days.forEach(d => (d.easyDocs || []).concat((d.deep || []).map(id => ({ id }))).forEach(r => { if (!data.docs[r.id]) throw new Error(`day ${d.day}: ${r.id}`); }));

fs.writeFileSync(sitePath, html.replace(lineRe, (_, a, b, c) => a + JSON.stringify(data).replace(/<\//g, "<\\/") + c));
console.log(`${lessons.length} deep lessons, ${labs.length - 1} labs and the setup, ${tries.length} try-its, ${questions.length} questions, ${live.length} live questions in all, ${Object.keys(data.docs).length} documents`);
