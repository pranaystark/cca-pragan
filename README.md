# CCAR-F Study Hub

Personal study hub for **Anthropic's Claude Certified Architect – Foundations (CCAR-F)** exam on **January 4, 2027**.

- **Live Study Hub (GitHub Pages):** https://pranaystark.github.io/cca-pragan/
- **Goal:** 85% or more in practice. The real pass mark is 720 on a scale of 100 to 1,000.

---

## What Data & Features Are Built Into This Site

`docs/index.html` is a single self-contained offline/online web app embedding:
- **11-Day Plan (December 25 to January 4):** A warm-up, the lessons, then questions on them. It opens on the right day, and labs are optional.
- **7 Deep Lessons:** Longer lessons on the topics that are easiest to get wrong (`tool_choice`, tools and MCP errors, path rules, case facts, conflicting sources, subagents and sessions, data checks and batch timing). Each has a worked example, a self-check and its own practice questions. In `DEEP_LESSONS.md`.
- **7 Hands-On Labs, 20 to 30 minutes each:** One for each deep lesson. You build something small, break it the way the exam's wrong answers would, and fix it. Four run for free with Python alone. The steps are in `HANDS_ON_LABS.md` and the files in `labs/`.
- **21 Easy Lessons (10th-Grade Plain-English Edition):** All 5 exam domains (`27% / 18% / 20% / 20% / 15%`) and all 6 scenarios, in `EASY_LESSONS.md`. Lesson 21 covers what version 1.2 of the exam guide added in December 2026.
- **21 "Try it" exercises, 5 minutes each:** One at the end of every easy lesson, in `TRY_ITS.md`. All optional.
- **221 Scenario-Based Practice Questions:**
  - Questions from `preporato/claude-certification-guide`, `ujjwalbsoni/claude-architect-foundations-study-guide` and other practice sets, plus 64 written for this hub. 50 of those go with the deep lessons and labs, and explain every option
  - **60 questions** from `paullarionov/claude-certified-architect`, kept hidden until the January 1 timed exam so that it's a fair test
  - **12 sample questions** from Anthropic's exam guide
  - 26 more stay in the data but aren't shown. Each has a `retired` note that says why.
- **68 Embedded Study & Lab Documents:** Full chapters of `cca-f/guide.md`, 12 worked questions, `GLOSSARY.md`, all 5 lab `README.md` + `EXERCISES.md` files, `src/agentic_loop.py`, `Domain_1..5_*.md`, and `daronyondem`'s `exam-preparation-guide.md` readable inside the built-in Reader modal.
- **6 Bigger Practice Projects** (`refund-desk`, `research-crew`, `team-repo`, `pr-reviewer`, `invoice-extractor`, `agentic_loop.py`) & **28-Item Pre-Exam Readiness Checklist**.

---

## Sources, Upstream Repositories & References Used

| Source / Repo | Link | How It Is Used in This Hub |
|---|---|---|
| **Preporato Certification Guide** | https://github.com/preporato/claude-certification-guide | Primary exam blueprint, `cca-f/guide.md` (Golden Rule, 5 Mental Models, 7 Anti-Patterns, 13 Critical Distinctions, 6 Scenarios, 12 Worked Questions), and 30 scenario practice questions (`cca-f.json`). |
| **Claude Architect Labs (`sverma24`)** | https://github.com/sverma24/claude-architect-labs | 5 subscription-friendly hands-on labs (`refund-desk`, `research-crew`, `team-repo`, `pr-reviewer`, `invoice-extractor`) + `GLOSSARY.md` & `EXERCISES.md`, mapped to the Saurav GenAI YouTube course. |
| **CCA-F Study Guide (`ujjwalbsoni`)** | https://github.com/ujjwalbsoni/claude-architect-foundations-study-guide | 50 scenario-anchored domain MCQs (10 per domain), `Domain_1..5_*.md` Python SDK & MCP deep notes, and `src/agentic_loop.py`. |
| **Exam Prep Guide (`daronyondem`)** | https://github.com/daronyondem/claude-architect-exam-guide | Embedded in the built-in Reader modal (`daron_guide`) for architectural deep dives & common pitfalls (`exam-preparation-guide.md`). |
| **Community Guide & Anki (`paullarionov`)** | https://github.com/paullarionov/claude-certified-architect | All 60 scenario questions from `practical_test_en.html` are embedded in the Exam Trainer (`60 New Qs, Jan 1`) + Anki deck (`practical_test_en.apkg`) locally. |

### Official Anthropic & Video/Web References
- **Anthropic Partner Academy (Exam Guide & Registration):** https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification
- **Anthropic Academy Free Courses:**
  - [Building with the Claude API](https://anthropic.skilljar.com/claude-with-the-anthropic-api)
  - [Introduction to Subagents](https://anthropic.skilljar.com/introduction-to-subagents)
  - [Introduction to Model Context Protocol (MCP)](https://anthropic.skilljar.com/introduction-to-model-context-protocol) & [MCP: Advanced Topics](https://anthropic.skilljar.com/model-context-protocol-advanced-topics)
  - [Claude Code 101](https://anthropic.skilljar.com/claude-code-101), [Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action), [Introduction to Agent Skills](https://anthropic.skilljar.com/introduction-to-agent-skills)
- **Official Docs:** [Claude Developer Platform Docs](https://platform.claude.com/docs) · [Claude Code Docs](https://code.claude.com/docs)
- **YouTube Full Course:** [Claude Certified Architect – Foundations Full Course (Saurav GenAI)](https://www.youtube.com/watch?v=-shVeIyObJ0)
- **Cheat Sheets & Mock Tests:** [Preporato CCA-F Cheat Sheet](https://preporato.com/blog/claude-certified-architect-cheat-sheet-2026) · [Preporato Practice Tests](https://preporato.com/certificates/claude-certified-architect) · Amit Gambhir Interactive Guide

---

## Files in This Repository
- [EASY_LESSONS.md](./EASY_LESSONS.md) — 21 plain-English lessons (10th-grade format) across all 5 exam domains
- [DEEP_LESSONS.md](./DEEP_LESSONS.md) — 7 longer lessons on the topics that are easiest to get wrong
- [HANDS_ON_LABS.md](./HANDS_ON_LABS.md) — 7 labs that go with the deep lessons, with the setup. The files for them are in [labs/](./labs)
- [DAY_BY_DAY_GUIDE.md](./DAY_BY_DAY_GUIDE.md) — Printable plan from December 25 to January 4 & 5-repo comparison
- [STUDY_TRACKER.md](./STUDY_TRACKER.md) — Markdown mastery dashboard & mistake log
- [study-hub/build_hub.py](./study-hub/build_hub.py) — The original Python generator. It writes `study-hub/index.html`, an older version of the app
- [study-hub/build_deep.js](./study-hub/build_deep.js) — Puts `DEEP_LESSONS.md`, `HANDS_ON_LABS.md`, `TRY_ITS.md` and their questions (`deep_questions.js`, `lab_questions.js`) on the live site, and sets which lessons and questions each day uses
- [docs/index.html](./docs/index.html) — Live GitHub Pages Study Hub. Edited directly since December 2, so running the generator does not update it
