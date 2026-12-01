# CCA-F (CCAR-F) 29-Day Pass-Guaranteed Study Tracker

**Target Exam Date:** December 30, 2026  
**Start Date:** December 1, 2026  
**Passing Score:** 720 / 1000 (Target: **850+** on practice tests)  
**Exam Format:** 60 scenario-based questions (4 of 6 published scenarios) · 120 min · Pearson VUE ($125) · Closed book

> **Day 1 Admin Check:** Confirm your company email is in the [Claude Partner Network](https://claude.com/partners) and book/tentatively plan your Dec 30 Pearson VUE slot early.

---

## Domain Mastery Dashboard

| Domain | Weight | ~Qs | Concepts | Hands-on Lab | Drill Score | Status |
|---|---|---|---|---|---|---|
| 1. Agentic Architecture & Orchestration | 27% | ~16 | [ ] | [ ] | _/10 | Not started |
| 2. Tool Design & MCP Integration | 18% | ~11 | [ ] | [ ] | _/10 | Not started |
| 3. Claude Code Configuration & Workflows | 20% | ~12 | [ ] | [ ] | _/10 | Not started |
| 4. Prompt Engineering & Structured Output | 20% | ~12 | [ ] | [ ] | _/10 | Not started |
| 5. Context Management & Reliability | 15% | ~9 | [ ] | [ ] | _/10 | Not started |

---

## Day-by-Day Roadmap (Dec 1 – Dec 30)

### Week 1: Core Mental Models & Domains 1–2 (Dec 1 – Dec 7)
- [ ] **Day 1 (Dec 1):** Diagnostic baseline (5 Qs) + Golden Rule, 5 Mental Models, 7 Anti-Patterns + Partner Network registration check
- [ ] **Day 2 (Dec 2):** Domain 1A — Stateless API, canonical agentic loop, `stop_reason` semantics, token budgets (80% soft / 100% hard)
- [ ] **Day 3 (Dec 3):** Domain 1B — Multi-agent hub-and-spoke, isolated contexts, parallel/sequential/hybrid, state machines, `--resume` vs `fork_session`
- [ ] **Day 4 (Dec 4):** Lab 1 — Build a working agentic loop + hub-and-spoke coordinator with structured handoff & token budget
- [ ] **Day 5 (Dec 5):** Domain 2A — Tool descriptions as routing, 4–5 tool limit (degrades ~18+), `tool_choice` (`auto`/`any`/named), syntax vs semantic errors
- [ ] **Day 6 (Dec 6):** Domain 2B — Error taxonomy (`isRetryable`), partial failures, MCP Tools vs Resources vs Prompts, `.mcp.json` vs `~/.claude.json`, `${ENV_VAR}`
- [ ] **Day 7 (Dec 7):** Lab 2 — Build a FastMCP server (tool + resource + prompt) + Domain 1–2 Mini-Exam (15 Qs)

### Week 2: Domains 3–4 Mastery (Dec 8 – Dec 14)
- [ ] **Day 8 (Dec 8):** Domain 3A — `CLAUDE.md` hierarchy (`~/.claude/CLAUDE.md`, project `CLAUDE.md`, `CLAUDE.local.md`, subdirectory), `@path` imports, `/init`, `/memory`, `/context`, `/compact`
- [ ] **Day 9 (Dec 9):** Domain 3B — `.claude/rules/` path-scoped rules, Skills (`context: fork`, `allowed-tools`, `argument-hint`), Plan Mode vs direct execution, built-in tools
- [ ] **Day 10 (Dec 10):** Domain 3C — Hooks (`PreToolUse`, `PostToolUse`, `Stop`, `PreCompact`, `SubagentStop`, exit 0 vs exit 2), Headless CI (`-p`, `--output-format json`, `--tools` vs `--allowedTools`)
- [ ] **Day 11 (Dec 11):** Lab 3 — Build a real `.claude/` project config with path-scoped rules, a `PreToolUse` blocking hook, a forked Skill, and a headless CI script
- [ ] **Day 12 (Dec 12):** Domain 4A — Explicit testable criteria, few-shot limits (format/reasoning yes, ordering compliance no), prompt chaining, interview pattern, self-correction pass
- [ ] **Day 13 (Dec 13):** Domain 4B — Schema design (nullable, `"unclear"`, `"other"` + detail), validation-retry loops (execution vs info gaps), Batch API vs Real-Time, multi-instance unbiased review
- [ ] **Day 14 (Dec 14):** Lab 4 — Build a structured extraction pipeline with validation-retry + Domain 3–4 Mini-Exam (15 Qs)

### Week 3: Domain 5 & All 6 Production Scenarios (Dec 15 – Dec 21)
- [ ] **Day 15 (Dec 15):** Domain 5A — Lost-in-the-middle, position-aware prompts, context trimming/pruning/summarization, scratchpad selective recall, degradation signals
- [ ] **Day 16 (Dec 16):** Domain 5B — Escalation triggers vs non-triggers (ambiguity/irreversibility YES; sentiment/self-confidence NO), manifest crash recovery, idempotency, circuit breakers
- [ ] **Day 17 (Dec 17):** Domain 5C — Coverage annotations, provenance & conflicting sources, stratified sampling vs aggregate accuracy
- [ ] **Day 18 (Dec 18):** Scenario Deep Dive 1–3 — Customer Support Agent, Code Generation with Claude Code, Multi-Agent Research System
- [ ] **Day 19 (Dec 19):** Scenario Deep Dive 4–6 — Developer Productivity, Claude Code in CI, Structured Data Extraction
- [ ] **Day 20 (Dec 20):** Worked Questions Drill (all 12 guide questions + custom trap-spotting drills)
- [ ] **Day 21 (Dec 21):** Full Review of Critical Distinctions Table & 26-Item Pre-Exam Checklist

### Week 4: Calibration, Timed Practice & Final Polish (Dec 22 – Dec 29)
- [ ] **Day 22 (Dec 22):** Timed Mock 1 — Repo 30 Practice Questions (60 min strict timer; target ≥ 80%)
- [ ] **Day 23 (Dec 23):** Deep Error Log Review — dissect every missed or guessed question from Mock 1
- [ ] **Day 24 (Dec 24):** Targeted Weak-Domain Remediation #1 (your lowest-scoring domain)
- [ ] **Day 25 (Dec 25):** Targeted Weak-Domain Remediation #2 (your second-lowest domain)
- [ ] **Day 26 (Dec 26):** Timed Full-Length 60-Question Scenario Simulation (120 min strict timer; target ≥ 85%)
- [ ] **Day 27 (Dec 27):** Dissect every miss from 60-Q Simulation + Drill Multiple-Response ("Select TWO/THREE") questions
- [ ] **Day 28 (Dec 28):** Rapid-Fire Final Calibration — 6 Scenarios + 7 Anti-Patterns + Critical Distinctions
- [ ] **Day 29 (Dec 29):** Light review only (cheat sheet + pre-exam checklist), Pearson VUE system check, good sleep
- [ ] **Day 30 (Dec 30):** **EXAM DAY — Pass CCA-F!**

---

## Mistake Log (Updated After Every Quiz)

| Date | Domain | Concept Missed | Why I Missed It | Correct Rule / Mental Model |
|---|---|---|---|---|
| | | | | |
