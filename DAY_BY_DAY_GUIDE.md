# CCAR-F Study Plan: December 25 to January 4

**Exam:** Monday, January 4, 2027, 8:00 AM Sydney time (check-in 7:30 AM)
**Format:** 60 multiple-choice questions, 4 of 6 scenarios, 120 minutes, closed book
**Pass mark:** 720 on a scale of 100 to 1,000. That isn't the same as 72% correct, so aim for 85% in practice.

This replaces the 30-day plan that ran from December 1 to 30. Every day works the same way: a short warm-up, the lessons, then questions on those lessons. The [study site](https://pranaystark.github.io/cca-pragan/) opens on the right day by itself.

## The 11 days

"Deep" lessons are the longer ones, in [DEEP_LESSONS.md](./DEEP_LESSONS.md). The labs are in [HANDS_ON_LABS.md](./HANDS_ON_LABS.md). They're optional and not counted in the time.

| Day | Date | Topic | Lessons | Then | Lab, optional | Time |
|---|---|---|---|---|---|---|
| 1 | Fri, Dec 25 | The one rule behind most answers | 1 | 5 questions | Lab 1 on `tool_choice`, 25 min, after Deep 1 (set up first, 10 min) | 15 min |
| 2 | Sat, Dec 26 | Agents: the loop, subagents and sessions | 3, 5, Deep 6, 6 | 5 warm-up + 10 questions | Lab 6, subagents and sessions, 30 min | 45 min |
| 3 | Sun, Dec 27 | `tool_choice`, tools and MCP | 7, Deep 1, 9, Deep 2, 10 | 5 warm-up + 10 questions | Lab 2, errors and MCP, 30 min. Lab 1 comes first | 50 min |
| 4 | Mon, Dec 28 | Claude Code setup: CLAUDE.md, rules and skills | 11, 12, Deep 3 | 5 warm-up + 10 questions | Lab 3, watch a rule load, 25 min | 40 min |
| 5 | Tue, Dec 29 | Hooks, CI and the new December topics | 13, 14, 21, Deep 4 | 5 warm-up + 10 questions | Lab 4, exact facts, 20 min | 45 min |
| 6 | Wed, Dec 30 | Prompts and structured output | 8, 15, 16, 17, Deep 7 | 5 warm-up + 10 questions | Lab 7, checks and batches, 25 min | 50 min |
| 7 | Thu, Dec 31 | Context and reliability | 18, 19, 20, Deep 5 | 5 warm-up + 10 questions | Lab 5, sources that disagree, 20 min. It can wait for January 2 | 45 min |
| 8 | Fri, Jan 1 | Second timed exam, then decide | - | 60 new questions, timed (120 min) | - | 2 hours |
| 9 | Sat, Jan 2 | Go back over what you missed | - | Missed questions, then the 12 official samples | A lab you haven't done | 45 min |
| 10 | Sun, Jan 3 | Cards, checklist, early night | - | All 36 flashcards | - | 30 min |
| 11 | Mon, Jan 4 | Exam day: check in 7:30 AM, start 8:00 AM | - | The real exam | - | 2 hours |

On a tired day, read the deep lesson and stop there. If a day slips, go on to the next one. Protect the timed exam on January 1.

## January 1: keep the date or move it

| Score | Suggestion |
|---|---|
| 48 or more of 60 (80%) | Keep January 4 |
| 42 to 47 | Keep it if the misses sit in one or two topics |
| Under 42 (70%) | Move it by two to three weeks |

These cut-offs are a judgment, not Anthropic's. A test center booking can be moved until 48 hours before (8:00 AM on Saturday, January 2). An online booking can be moved until 1 hour before (7:00 AM on January 4).

## What was dropped from the 30-day plan

- **Daily labs.** There's one short lab a day now, and it's optional. The exam has no hands-on part.
- **Guide chapters and deep notes.** Still in the Library, but not part of any day.
- **Lesson 2 (model tiers) and Lesson 4 (token budgets).** Neither is a topic in Anthropic's exam guide.
- **"Select two" questions.** Version 1.2 of the guide, from December 2026, lists only multiple choice.
- **Questions outside the guide**, such as OAuth, prompt caching details and embeddings.

## What was added

- **7 deep lessons** with 35 questions, on the topics that are easiest to get wrong. They add about 5 minutes to most days.
- **7 hands-on labs**, one for each deep lesson, with 15 questions.
- **Lesson 21** and 14 new questions. They cover the December topics (permission rules, `--max-turns`, `--max-budget-usd`, system prompt flags, `REVIEW.md`, sliding windows, tool definition size) and fill other gaps.

## The five source repositories

Clone these locally if you want to run the labs or read further.

| Repository (Local Path) | Best Used For | Key Files | What to Skip (Avoid Duplicating) |
|---|---|---|---|
| **1. Preporato Official Guide** (`claude-certification-guide/cca-f/`) | **Primary textbook & official-style practice Qs.** Cleanest explanations of the Golden Rule, 7 anti-patterns, 13 critical distinctions, and 6 scenarios. | [guide.md](file:///home/pranay/Desktop/claude-certificate/claude-certification-guide/cca-f/guide.md), [practice-questions.md](file:///home/pranay/Desktop/claude-certificate/claude-certification-guide/cca-f/practice-questions.md), [cca-f-study-guide.pdf](file:///home/pranay/Desktop/claude-certificate/claude-certification-guide/downloads/cca-f-study-guide.pdf) | Skip other cert tracks (`ccao-f`, `ccar-p`, `ccdv-f`, `ccdv-p`) unless taking another exam later. |
| **2. Hands-On Labs** (`repos/claude-architect-labs/`) | **#1 Hands-on lab repo (Zero API key needed).** Runs on a normal Claude Pro/Max subscription + `uv` + Python 3.11+. Maps 1-to-1 to the Saurav GenAI YouTube Full Course & the exam scenarios. | [refund-desk](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/refund-desk/README.md), [research-crew](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/research-crew/README.md), [team-repo](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/team-repo/README.md), [pr-reviewer](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/pr-reviewer/README.md), [invoice-extractor](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/invoice-extractor/README.md), [GLOSSARY.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-labs/GLOSSARY.md) | Don't skip `EXERCISES.md` inside each lab — always predict the behavior before running. |
| **3. Ujjwal B. Soni Guide** (`repos/claude-architect-foundations-study-guide/`) | **Raw Python Anthropic SDK & MCP code depth + 10 MCQs per domain.** Great when you want runnable Python `anthropic` SDK code (`agentic_loop.py`) and structured frameworks (SPIDER, PRECISE, CALM). | [Domain_1_Agentic_Architecture.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-foundations-study-guide/Domain_1_Agentic_Architecture.md) .. [Domain_5_Context_Management.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-foundations-study-guide/Domain_5_Context_Management.md), [agentic_loop.py](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-foundations-study-guide/src/agentic_loop.py) | Skip its 4-week calendar — use our unified 30-day planner below instead so you don't juggle two schedules. |
| **4. Daron Yondem Guide** (`repos/claude-architect-exam-guide/`) | **Second-perspective conceptual deep dive & common pitfalls.** Ideal for Week 3–4 when dissecting subtle edge cases or weak domains. | [exam-preparation-guide.md](file:///home/pranay/Desktop/claude-certificate/repos/claude-architect-exam-guide/exam-preparation-guide.md) | Don't read linearly in Week 1; use it as a targeted reference on missed mock questions. |
| **5. Paul Larionov Repo** (`repos/paullarionov-claude-certified-architect/`) | **Anki flashcards & extra interactive HTML practice test.** Great for spaced-repetition commuting/drill sessions in Weeks 3–4. | [guide_en.md](file:///home/pranay/Desktop/claude-certificate/repos/paullarionov-claude-certified-architect/guide_en.md), [practical_test_en.html](file:///home/pranay/Desktop/claude-certificate/repos/paullarionov-claude-certified-architect/practical_test_en.html), [practical_test_en.apkg](file:///home/pranay/Desktop/claude-certificate/repos/paullarionov-claude-certified-architect/anki/practical_test_en.apkg) | Skip non-English translations (`guide_es.md`, etc.) unless preferred. |
