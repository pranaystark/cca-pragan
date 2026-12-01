# CCA-F (CCAR-F) 30-Day Robust Study & Lab Planner (2 Hours / Day)

**Target Exam Date:** December 30, 2026  
**Passing Score:** 720 / 1000 (Aim for **850+** in timed mocks)  
**Exam Format:** 60 scenario-based questions (4 of 6 published scenarios) · 120 minutes · Pearson VUE ($125) · Closed book  

---

## 1. Open Your Live Interactive Study Hub

Everything is compiled into a zero-dependency interactive web dashboard at [study-hub/index.html](file:///home/pranay/Desktop/claude-certificate/study-hub/index.html) with:
- Persistent checkboxes & per-day recap notes (`localStorage` + JSON Export/Import)
- Countdown to Dec 30, 2026 & progress bars across Days, Labs, and 26-item Checklist
- All **6 Hands-On Labs** with exact commands
- **Cheat Sheet & Traps** (Golden Rule, 5 Mental Models, 6 Scenarios, 7 Anti-Patterns, 13 Critical Distinctions)
- **Interactive Practice Quiz Engine** loaded with all 30 questions from `cca-f.json` (Study Mode + 60-minute Timed Mock Mode + Missed-Only filter)

**Launch in your browser:**
```bash
cd /home/pranay/Desktop/claude-certificate && python3 -m http.server 8000
# Then open: http://localhost:8000/study-hub/
```
*(Or open `study-hub/index.html` directly via `file://`.)*

---

## 2. Analysis of All 5 Cloned Repositories (What to Use & What to Skip)

You don't need to read all 5 repos cover-to-cover — that causes overwhelm and duplication. Use each repo for what it uniquely does best:

| Repository (Local Path) | Best Used For | Key Files | What to Skip (Avoid Duplicating) |
|---|---|---|---|
| **1. Preporato Official Guide** (`claude-certification-guide/cca-f/`) | **Primary textbook & official-style practice Qs.** Cleanest explanations of the Golden Rule, 7 anti-patterns, 13 critical distinctions, and 6 scenarios. | [guide.md](file:///home/pranay/Desktop/claude-certificate/claude-certification-guide/cca-f/guide.md), [practice-questions.md](file:///home/pranay/Desktop/claude-certificate/claude-certification-guide/cca-f/practice-questions.md), [cca-f-study-guide.pdf](file:///home/pranay/Desktop/claude-certificate/claude-certification-guide/downloads/cca-f-study-guide.pdf) | Skip other cert tracks (`ccao-f`, `ccar-p`, `ccdv-f`, `ccdv-p`) unless taking another exam later. |
| **2. Hands-On Labs** (`repos/claude-architect-labs/`) | **#1 Hands-on lab repo (Zero API key needed).** Runs on a normal Claude Pro/Max subscription + `uv` + Python 3.11+. Maps 1-to-1 to the Saurav GenAI YouTube Full Course & the exam scenarios. | [refund-desk](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/refund-desk/README.md), [research-crew](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/research-crew/README.md), [team-repo](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/team-repo/README.md), [pr-reviewer](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/pr-reviewer/README.md), [invoice-extractor](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/invoice-extractor/README.md), [GLOSSARY.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/GLOSSARY.md) | Don't skip `EXERCISES.md` inside each lab — always predict the behavior before running. |
| **3. Ujjwal B. Soni Guide** (`repos/claude-architect-foundations-study-guide/`) | **Raw Python Anthropic SDK & MCP code depth + 10 MCQs per domain.** Great when you want runnable Python `anthropic` SDK code (`agentic_loop.py`) and structured frameworks (SPIDER, PRECISE, CALM). | [Domain_1_Agentic_Architecture.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-foundations-study-guide/Domain_1_Agentic_Architecture.md) .. [Domain_5_Context_Management.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-foundations-study-guide/Domain_5_Context_Management.md), [agentic_loop.py](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-foundations-study-guide/src/agentic_loop.py) | Skip its 4-week calendar — use our unified 30-day planner below instead so you don't juggle two schedules. |
| **4. Daron Yondem Guide** (`repos/claude-architect-exam-guide/`) | **Second-perspective conceptual deep dive & common pitfalls.** Ideal for Week 3–4 when dissecting subtle edge cases or weak domains. | [exam-preparation-guide.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-exam-guide/exam-preparation-guide.md) | Don't read linearly in Week 1; use it as a targeted reference on missed mock questions. |
| **5. Paul Larionov Repo** (`repos/paullarionov-claude-certified-architect/`) | **Anki flashcards & extra interactive HTML practice test.** Great for spaced-repetition commuting/drill sessions in Weeks 3–4. | [guide_en.md](file:///home/pranay/Desktop/claude-certificate/repos/paullarionov-claude-certified-architect/guide_en.md), [practical_test_en.html](file:///home/pranay/Desktop/claude-certificate/repos/paullarionov-claude-certified-architect/practical_test_en.html), [practical_test_en.apkg](file:///home/pranay/Desktop/claude-certificate/repos/paullarionov-claude-certified-architect/anki/practical_test_en.apkg) | Skip non-English translations (`guide_es.md`, etc.) unless preferred. |

---

## 3. Daily 2-Hour Block Formula

Every day is strictly **120 minutes** broken into 4 blocks so you never get stuck in passive reading:
1. **0:00–0:40 (40 min) — Study:** Focused reading / Anthropic Academy / YouTube section.
2. **0:40–1:30 (50 min) — Hands-On Lab:** Run and break real Claude Code / Python systems.
3. **1:30–1:50 (20 min) — Active Recall & Drill:** Practice Quiz / Worked Qs / Anki.
4. **1:50–2:00 (10 min) — Recap & Mistake Log:** Write the 1–2 rules that surprised you today.

---

## 4. Complete 30-Day Schedule (Dec 1 – Dec 30, 2026)

### Week 1: Core Mental Models, Domain 1 (27%) & Domain 2 (18%)
| Day | Date | Domain | 40m Study | 50m Hands-On Lab | 20m Drill |
|---|---|---|---|---|---|
| 1 | Dec 1 | Setup + Core | `guide.md` Intro, Exam Format, Golden Rule, 5 Mental Models, 7 Anti-Patterns + Partner Network check | Verify `python3`, `claude`, `uv`; read `claude-architect-labs/README.md` & `GLOSSARY.md` | 5-Q baseline in Study Hub Quiz |
| 2 | Dec 2 | D1 (27%) | `guide.md` Ch. 1 (`stop_reason`, statelessness, token budgets, model tiers) + `Domain_1` (pt 1) | Read & trace `src/agentic_loop.py` | Worked Q1 + D1 quiz Qs (first 4) + Saurav YouTube D1 |
| 3 | Dec 3 | D1 (27%) | `guide.md` Ch. 3 (hub-and-spoke, isolated contexts, parallel/seq/hybrid, `--resume` vs `fork_session`) | `research-crew/`: inspect coordinator & subagents, run `/research ...` | `research-crew/EXERCISES.md` + Guide Part II D1 |
| 4 | Dec 4 | D1 (27%) | Anthropic Academy: *Intro to Subagents* + `guide.md` Ch. 3.6 & 8.1 | `refund-desk/`: test ORD-5001, ORD-5002 hook block, compare with `disableAllHooks: true` | Worked Q2, Q5 + finish D1 quiz Qs |
| 5 | Dec 5 | D2 (18%) | `guide.md` Ch. 2.1–2.4 (tool descriptions, 4–5 tool rule vs 18+, `tool_choice`, syntax vs semantics) | Audit `refund-desk/server.py` tool schemas & boundaries | D2 quiz Qs + Saurav YouTube D2 |
| 6 | Dec 6 | D2 (18%) | `guide.md` Ch. 2.5 (`isRetryable`, 403 vs `[]`) & Ch. 4 (MCP tools/resources/prompts, `.mcp.json`, `${ENV_VAR}`) | `research-crew` `ARCHIVE_DOWN=1 claude` + `team-repo/tickets.py` | Anthropic Academy *Intro to MCP* |
| 7 | Dec 7 | D1 + D2 | Review Guide Part II D1 & D2 (45% of exam!) + `daronyondem` D1–D2 | Complete `refund-desk/EXERCISES.md` & `research-crew/EXERCISES.md` | D1+D2 Quiz filter (target >= 85%) |

### Week 2: Domain 3 (20%) & Domain 4 (20%)
| Day | Date | Domain | 40m Study | 50m Hands-On Lab | 20m Drill |
|---|---|---|---|---|---|
| 8 | Dec 8 | D3 (20%) | `guide.md` Ch. 5.1 & 5.5 (`CLAUDE.md` hierarchy, `CLAUDE.local.md`, `@imports`, `/memory`, `/context`, `/compact`) | `team-repo/`: inspect `CLAUDE.md` hierarchy, run `/memory` & `/context` | Worked Q12 + Saurav YouTube D3 |
| 9 | Dec 9 | D3 (20%) | `guide.md` Ch. 5.2–5.3, 5.6–5.7 (`.claude/rules/`, `context: fork` Skills, Plan Mode vs Direct, built-in tools) | `team-repo/`: try SHOP-12 (direct) vs SHOP-15 (Plan Mode) & `/codebase-map` | `team-repo/EXERCISES.md` + D3 quiz (pt 1) |
| 10 | Dec 10 | D3 (20%) | `guide.md` Ch. 5.4 & 5.8 (Hooks `PreToolUse`/`PostToolUse`/exit 2, `-p`, `--output-format json`, `--tools` vs `--allowedTools`) | `pr-reviewer/`: run `./review.sh` & `./review.sh --rerun`, inspect `out/findings.json` | Worked Q6, Q11 + finish D3 quiz |
| 11 | Dec 11 | D3 (20%) | Anthropic Academy *Claude Code in Action* / *Agent Skills* + Guide Part II D3 | `pr-reviewer/EXERCISES.md`: compare `./review.sh` vs `./review.sh --vague` | Check all D3 items on Checklist |
| 12 | Dec 12 | D4 (20%) | `guide.md` Ch. 6.1–6.4 (explicit testable criteria, few-shot limits, chaining, interview pattern, self-correction) | Inspect `pr-reviewer/prompts/file_review.md` & `invoice-extractor/prompts/extract.md` | Worked Q10 + D4 quiz (pt 1) |
| 13 | Dec 13 | D4 (20%) | `guide.md` Ch. 6.5–6.8 (nullable/`unclear`/`other`, validation-retry, Batch vs real-time, independent review) | `invoice-extractor/`: run `uv run extract.py`, inspect `inv-04`, `inv-06`, `batch_walkthrough.py` | Worked Q3, Q4, Q7 + finish D4 quiz |
| 14 | Dec 14 | D3 + D4 | Review Guide Part II D3 & D4 + Saurav YouTube D4 | `invoice-extractor/`: run `uv run extract.py --simulate-slip` & `EXERCISES.md` | D3+D4 Quiz filter (target >= 85%) |

### Week 3: Domain 5 (15%) & All 6 Production Scenarios
| Day | Date | Domain | 40m Study | 50m Hands-On Lab | 20m Drill |
|---|---|---|---|---|---|
| 15 | Dec 15 | D5 (15%) | `guide.md` Ch. 7 (lost-in-the-middle, position-aware prompts, scratchpads, 4 degradation signals) | Inspect `refund-desk/.claude/hooks/after_tool.py` & `research-crew` handoffs | Worked Q8 + D5 quiz (pt 1) |
| 16 | Dec 16 | D5 (15%) | `guide.md` Ch. 8.1–8.5 (escalation triggers vs sentiment/confidence, manifest crash recovery, provenance) | Trace conflicting docs in `research-crew/docs/` (62% vs 81%) | Finish D5 quiz + Saurav YouTube D5 |
| 17 | Dec 17 | D5 (15%) | `guide.md` Ch. 8.6 (stratified sampling vs aggregate accuracy) + Guide Part II D5 | Inspect scoring & human-review routing in `invoice-extractor/extract.py` | Worked Q9 + D5 Checklist items |
| 18 | Dec 18 | Scenarios 1–3 | `guide.md` Scenarios 1–3 (Customer Support, Code Gen, Multi-Agent Research) | Side-by-side review of `refund-desk`, `team-repo`, `research-crew` | Quiz filtered by `support` & `audit` |
| 19 | Dec 19 | Scenarios 4–6 | `guide.md` Scenarios 4–6 (Dev Productivity, Claude Code CI, Structured Extraction) | Side-by-side review of `pr-reviewer` & `invoice-extractor` | Preporato Cheat Sheet + Amit Gambhir 17 traps |
| 20 | Dec 20 | Strategy | `guide.md` Part III Exam-Day Strategy + all 12 Worked Questions | Write 1-line why each wrong choice fails across all 12 worked Qs | YouTube "CCA-F Practice Questions & Explanations" |
| 21 | Dec 21 | Audit | Memorize 13 Critical Distinctions & 7 Anti-Patterns | Audit all 26 Checklist items; revisit any unchecked lab file | Study `paullarionov` Anki deck / `practical_test_en.html` |

### Week 4: Calibration, Timed Mocks & Final Polish
| Day | Date | Focus | 2-Hour Plan |
|---|---|---|---|
| 22 | Dec 22 | **Timed Mock 1** | Study Hub Quiz in **Timed Mock Mode (60:00)** across all 30 Qs (strict closed-book). Log per-domain scores (target >= 80%). |
| 23 | Dec 23 | **Mock 1 Dissection** | Filter Quiz to **Missed Only**; trace every miss back to `guide.md`, `daronyondem`, and the matching lab file. |
| 24 | Dec 24 | **Weak Domain #1** | Re-read Guide + `ujjwalbsoni` module for lowest domain, re-run its lab (`./reset.sh` first), drill until 100%. |
| 25 | Dec 25 | **Weak Domain #2** | Re-read Guide + `daronyondem` notes for 2nd lowest domain, re-run its lab, practice multi-response ("Select 2/3") elimination. |
| 26 | Dec 26 | **Full 60-Q Stamina Mock** | Full 120-min / 60-Q timed practice (Preporato / Udemy / `practical_test_en.html` + repo set). Target >= 85% with 15 min left for review. |
| 27 | Dec 27 | **Mock 2 Dissection** | Dissect every miss from Day 26 + 30-min fast read of core config files (`CLAUDE.md`, `.mcp.json`, `settings.json`, schemas). |
| 28 | Dec 28 | **Final Calibration** | Recite Golden Rule, 5 Mental Models, 7 Anti-Patterns, 13 Critical Distinctions + final 30-Q Timed Mock (target >= 90% in <= 45 min). |
| 29 | Dec 29 | **Pre-Exam Eve** | Light 60–90m review of 26-item Checklist + Cheat Sheet; run Pearson VUE system check / confirm test center details; sleep 8 hours. |
| 30 | Dec 30 | **EXAM DAY** | 20m warm-up on Golden Rule & 5 Mental Models. Pace ~25 min/scenario + 15 min review. Pass with 720+! |
