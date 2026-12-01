#!/usr/bin/env python3
"""
Builds the self-contained CCA-F (CCAR-F) 30-Day Study Hub at study-hub/index.html.
Embeds all 30 practice questions from cca-f.json plus clickable study & lab docs.
"""

import html as html_lib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE_MD = ROOT / "claude-certification-guide" / "cca-f" / "guide.md"
EASY_MD = ROOT / "EASY_LESSONS.md"
QUIZ_JSON = ROOT / "claude-certification-guide" / "practice" / "cca-f.json"
LABS_DIR = ROOT / "repos" / "claude-architect-labs"
UJJWAL_DIR = ROOT / "repos" / "claude-architect-foundations-study-guide"
PAUL_HTML = ROOT / "repos" / "paullarionov-claude-certified-architect" / "practical_test_en.html"
DARON_MD = ROOT / "repos" / "claude-architect-exam-guide" / "exam-preparation-guide.md"
OUT_HTML = Path(__file__).resolve().parent / "index.html"


def _inline_md(text: str) -> str:
    """Convert inline markdown (code, links, bold, italic) on raw text safely."""
    placeholders: list[str] = []

    def stash_code(m: re.Match[str]) -> str:
        idx = len(placeholders)
        placeholders.append(f"<code>{html_lib.escape(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    escaped = html_lib.escape(text)

    def link_repl(m: re.Match[str]) -> str:
        label = m.group(1)
        url = html_lib.unescape(m.group(2)).strip()
        if url.startswith(("http://", "https://")):
            return f'<a href="{html_lib.escape(url, quote=True)}" target="_blank" rel="noreferrer">{label}</a>'
        return f"<strong>{label}</strong> <code>{html_lib.escape(url)}</code>"

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    for idx, code_html in enumerate(placeholders):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", code_html)
    return escaped


def md_to_html(md_text: str) -> str:
    """Lightweight stdlib Markdown-to-HTML converter for study docs and labs."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            cls = f' class="lang-{html_lib.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html_lib.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        if not stripped:
            i += 1
            continue

        if re.match(r"^-{3,}$", stripped) or re.match(r"^\*{3,}$", stripped):
            out.append("<hr/>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", line)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{_inline_md(hm.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        # Markdown table
        if "|" in line and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            def split_row(r: str) -> list[str]:
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                return [c.strip() for c in r.split("|")]

            headers = split_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{_inline_md(h)}</th>" for h in headers)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{_inline_md(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f"<blockquote>{_inline_md(' '.join(bq_lines))}</blockquote>")
            continue

        # Unordered list
        if re.match(r"^\s*[-*]\s+", line):
            items: list[str] = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i])
                i += 1
                while i < n and lines[i].startswith("  ") and not re.match(r"^\s*[-*]\s+", lines[i]) and lines[i].strip():
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{_inline_md(item_text)}</li>")
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                i += 1
                items.append(f"<li>{_inline_md(item_text)}</li>")
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Paragraph
        para_lines: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
                or ns.startswith(("#", "```", ">"))
                or re.match(r"^\s*[-*]\s+", nxt)
                or re.match(r"^\s*\d+\.\s+", nxt)
                or re.match(r"^-{3,}$", ns)
                or ("|" in nxt and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]))
            ):
                break
            para_lines.append(ns)
            i += 1
        out.append(f"<p>{_inline_md(' '.join(para_lines))}</p>")

    return "\n".join(out)


def extract_guide_sections(guide_text: str) -> dict[str, str]:
    """Split cca-f/guide.md into top-level ## and # Part sections cleanly."""
    lines = guide_text.splitlines()
    # Ignore code blocks when scanning headings
    headings: list[tuple[str, int]] = []
    in_code = False
    for idx, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith("## ") or line.startswith("# Part "):
            headings.append((line.strip(), idx))

    sections: dict[str, str] = {}
    for pos, (heading, start_idx) in enumerate(headings):
        end_idx = headings[pos + 1][1] if pos + 1 < len(headings) else len(lines)
        sections[heading] = "\n".join(lines[start_idx:end_idx]).strip()
    return sections


def parse_easy_lessons() -> tuple[list[dict], dict[str, dict[str, str]]]:
    """Parse EASY_LESSONS.md into structured lessons and Reader docs."""
    raw = EASY_MD.read_text(encoding="utf-8")
    pattern = re.compile(
        r"^## Lesson (\d+): (.+?)\n<!--\s*id:\s*(\S+)\s*\|\s*domain:\s*(\S+)\s*\|\s*badge:\s*(.+?)\s*-->\n",
        re.M,
    )
    matches = list(pattern.finditer(raw))
    lessons: list[dict] = []
    docs: dict[str, dict[str, str]] = {}
    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw)
        body_md = raw[start:end].strip()
        if body_md.endswith("---"):
            body_md = body_md[:-3].strip()
        num = int(m.group(1))
        title = m.group(2).strip()
        lid = m.group(3).strip()
        domain = m.group(4).strip()
        badge = m.group(5).strip()
        rendered = md_to_html(body_md)
        lessons.append({
            "id": lid,
            "num": num,
            "domain": domain,
            "badge": badge,
            "title": title,
            "html": rendered,
        })
        docs[lid] = {
            "title": f"Easy Lesson {num}: {title}",
            "source": "EASY_LESSONS.md (10th-Grade Plain English)",
            "html": rendered,
        }
    return lessons, docs


def build_docs(easy_docs: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    """Build all embedded study & lab documents for the built-in Reader modal."""
    guide_text = GUIDE_MD.read_text(encoding="utf-8")
    sec = extract_guide_sections(guide_text)

    def pick(*names: str) -> str:
        parts = []
        for name in names:
            if name not in sec:
                raise KeyError(f"Missing heading in guide.md: {name!r}")
            parts.append(sec[name])
        return "\n\n---\n\n".join(parts)

    docs: dict[str, dict[str, str]] = dict(easy_docs)

    def add_md(doc_id: str, title: str, source: str, md: str) -> None:
        docs[doc_id] = {"title": title, "source": source, "html": md_to_html(md)}

    add_md(
        "guide_day1",
        "Day 1 Pack: Intro, Exam Format, 6 Scenarios, Golden Rule & 7 Anti-Patterns",
        "claude-certification-guide/cca-f/guide.md",
        pick(
            "## Introduction",
            "## Exam format",
            "## The six production scenarios",
            "## The Golden Rule and five mental models",
            "## The seven anti-patterns",
            "## Exam-day strategy",
        ),
    )
    add_md("guide_scenarios", "The Six Production Scenarios", "claude-certification-guide/cca-f/guide.md", pick("## The six production scenarios"))
    add_md("guide_ch1", "Chapter 1: The Claude API & Agentic Loop", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 1: The Claude API and the agentic loop"))
    add_md("guide_ch2", "Chapter 2: Tools and tool_use", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 2: Tools and tool_use"))
    add_md("guide_ch3", "Chapter 3: Multi-Agent Orchestration", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 3: Multi-agent orchestration"))
    add_md("guide_ch4", "Chapter 4: Model Context Protocol (MCP)", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 4: Model Context Protocol (MCP)"))
    add_md("guide_ch5", "Chapter 5: Claude Code Configuration & Workflows", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 5: Claude Code"))
    add_md("guide_ch6", "Chapter 6: Prompt Engineering & Structured Output", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 6: Prompt engineering and structured output"))
    add_md("guide_ch7", "Chapter 7: Context Management in Production", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 7: Context management in production"))
    add_md("guide_ch8", "Chapter 8: Reliability, Escalation & Recovery", "claude-certification-guide/cca-f/guide.md", pick("## Chapter 8: Reliability, escalation, and recovery"))
    add_md(
        "guide_part2",
        "Part II: All 5 Exam Domain Revision Notes",
        "claude-certification-guide/cca-f/guide.md",
        pick(
            "## Domain 1: Agentic Architecture & Orchestration (27%)",
            "## Domain 2: Tool Design & MCP Integration (18%)",
            "## Domain 3: Claude Code Configuration & Workflows (20%)",
            "## Domain 4: Prompt Engineering & Structured Output (20%)",
            "## Domain 5: Context Management & Reliability (15%)",
        ),
    )
    add_md(
        "guide_distinctions",
        "Golden Rule, 7 Anti-Patterns, 13 Critical Distinctions & Exam Strategy",
        "claude-certification-guide/cca-f/guide.md",
        pick(
            "## The Golden Rule and five mental models",
            "## The seven anti-patterns",
            "## Critical distinctions",
            "## Exam-day strategy",
        ),
    )
    add_md("guide_worked", "12 Worked Exam Questions with Reasoning", "claude-certification-guide/cca-f/guide.md", pick("## Worked questions"))

    # Labs README + Glossary + 5 Labs
    add_md("labs_overview", "Hands-On Labs Setup & Overview", "repos/claude-architect-labs/README.md", (LABS_DIR / "README.md").read_text(encoding="utf-8"))
    add_md("labs_glossary", "Plain-English Exam Glossary", "repos/claude-architect-labs/GLOSSARY.md", (LABS_DIR / "GLOSSARY.md").read_text(encoding="utf-8"))

    for slug, label in [
        ("refund-desk", "Lab A: Refund Desk"),
        ("research-crew", "Lab B: Research Crew"),
        ("team-repo", "Lab C: Team Repo"),
        ("pr-reviewer", "Lab D: PR Reviewer"),
        ("invoice-extractor", "Lab E: Invoice Extractor"),
    ]:
        key_slug = slug.replace("-", "_")
        add_md(f"lab_{key_slug}_readme", f"{label} — Guide & Demo Prompts", f"repos/claude-architect-labs/{slug}/README.md", (LABS_DIR / slug / "README.md").read_text(encoding="utf-8"))
        add_md(f"lab_{key_slug}_exercises", f"{label} — Exercises", f"repos/claude-architect-labs/{slug}/EXERCISES.md", (LABS_DIR / slug / "EXERCISES.md").read_text(encoding="utf-8"))

    # Ujjwal B. Soni deep Python SDK modules + agentic_loop.py
    loop_code = (UJJWAL_DIR / "src" / "agentic_loop.py").read_text(encoding="utf-8")
    add_md("src_agentic_loop", "Python Messages API Agentic Loop (agentic_loop.py)", "repos/claude-architect-foundations-study-guide/src/agentic_loop.py", f"```python\n{loop_code}\n```")

    for num, fname, title in [
        (1, "Domain_1_Agentic_Architecture.md", "Deep Notes: Domain 1 — Agentic Architecture (Python SDK)"),
        (2, "Domain_2_Tool_Design_MCP.md", "Deep Notes: Domain 2 — Tool Design & MCP (Python SDK)"),
        (3, "Domain_3_Claude_Code_Config.md", "Deep Notes: Domain 3 — Claude Code Config & Workflows"),
        (4, "Domain_4_Prompt_Engineering.md", "Deep Notes: Domain 4 — Prompt Engineering & Structured Output"),
        (5, "Domain_5_Context_Management.md", "Deep Notes: Domain 5 — Context Management & Reliability"),
    ]:
        add_md(f"ujjwal_d{num}", title, f"repos/claude-architect-foundations-study-guide/{fname}", (UJJWAL_DIR / fname).read_text(encoding="utf-8"))

    add_md("daron_guide", "Daron Yondem: Architectural Exam Prep Guide & Pitfalls", "repos/claude-architect-exam-guide/exam-preparation-guide.md", DARON_MD.read_text(encoding="utf-8"))

    return docs


DOMAIN_HINTS = {
    "d1": ("Check stop_reason (never prose parsing), isolated subagent contexts, explicit prompt passing, and programmatic token stops.", "easy_05"),
    "d2": ("Tool descriptions route selection (4-5 tools max); distinguish 403 permission failures from []; use schemas/tool_choice for syntax.", "easy_09"),
    "d3": ("Team rules go in committed CLAUDE.md; hard guarantees require PreToolUse hooks (exit 2); CI uses -p + --tools + --allowedTools.", "easy_13"),
    "d4": ("Use explicit testable criteria; schemas fix syntax while validators catch semantics; retries never fix missing source data.", "easy_16"),
    "d5": ("Put critical facts up front (never 'bigger context window'); escalate on ambiguity/irreversibility, NEVER on sentiment or self-confidence.", "easy_19"),
}


def parse_ujjwal_mcqs() -> list[dict]:
    """Parse all 50 scenario-anchored MCQs from Ujjwal B. Soni's Domain 1-5 files."""
    files = [
        ("d1", "Domain_1_Agentic_Architecture.md"),
        ("d2", "Domain_2_Tool_Design_MCP.md"),
        ("d3", "Domain_3_Claude_Code_Config.md"),
        ("d4", "Domain_4_Prompt_Engineering.md"),
        ("d5", "Domain_5_Context_Management.md"),
    ]
    out: list[dict] = []
    for dom, fname in files:
        txt = (UJJWAL_DIR / fname).read_text(encoding="utf-8")
        m = re.search(r"## \d+\.\d+ Practice MCQs.*?\n(.*?)\n### Answers & Rationale\n(.*?)(?:\n---|\n## )", txt, re.S)
        if not m:
            raise ValueError(f"Could not locate MCQ section in {fname}")
        q_part, a_part = m.group(1), m.group(2)
        qs = re.findall(r"\*\*Q(\d+)\.\*\*\s*(.*?)(?=\n\*\*Q\d+\.|\Z)", q_part, re.S)
        ans_rows = re.findall(r"^\|\s*(\d+)\s*\|\s*([A-D])\s*\|\s*(.*?)\s*\|$", a_part, re.M)
        ans_map = {num: (ans.lower(), why.strip()) for num, ans, why in ans_rows}
        hint, easy_id = DOMAIN_HINTS[dom]

        for qnum, body in qs:
            body_clean = body.strip()
            first_opt = re.search(r"^A\.\s+", body_clean, re.M)
            if not first_opt:
                raise ValueError(f"Missing option A in {fname} Q{qnum}")
            stem_raw = body_clean[:first_opt.start()].strip()
            opts_raw = body_clean[first_opt.start():]
            opts_list = re.findall(r"^([A-D])\.\s+(.*?)(?=\n[A-D]\.\s+|\n---|\Z)", opts_raw, re.M | re.S)
            if len(opts_list) != 4:
                raise ValueError(f"Expected 4 options in {fname} Q{qnum}, got {len(opts_list)}")

            code_block = None
            cm = re.search(r"```[a-zA-Z0-9_-]*\n(.*?)```", stem_raw, re.S)
            if cm:
                code_block = cm.group(1).strip()
                stem_raw = (stem_raw[:cm.start()] + stem_raw[cm.end():]).strip()

            stem_clean = re.sub(r"\s+", " ", stem_raw).strip()
            opts = {k.lower(): re.sub(r"\s+", " ", v).strip() for k, v in opts_list}
            ans_letter, rationale = ans_map[qnum]

            q_obj = {
                "id": f"ujj_{dom}_{int(qnum):02d}",
                "source": "Ujjwal Domain MCQs",
                "domain": dom,
                "stem": stem_clean,
                "options": opts,
                "answer": [ans_letter],
                "explanation": rationale,
                "shortcutHint": hint,
                "easyLessonId": easy_id,
            }
            if code_block:
                q_obj["code"] = code_block
            out.append(q_obj)
    return out


def _infer_paul_domain(scenario_name: str, text: str) -> str:
    """Map paullarionov scenario question to its primary exam domain (d1..d5)."""
    low = text.lower()
    if any(k in low for k in ("mcp", "tool description", "tool_choice", "403", "isretryable", "retryable")):
        return "d2"
    if any(k in low for k in ("claude.md", "pretooluse", "posttooluse", "hook", "plan mode", "context: fork", ".claude/rules", "--allowedtools", "--print", " -p ")):
        return "d3"
    if any(k in low for k in ("json schema", "nullable", "few-shot", "batch api", "validation", "self-review", "false positive")):
        return "d4"
    if any(k in low for k in ("lost-in-the-middle", "scratchpad", "escalat", "confidence", "sentiment", "provenance", "stratified", "manifest", "idempoten", "degradation")):
        return "d5"
    if scenario_name == "Code Generation with Claude Code":
        return "d3"
    if scenario_name == "Claude Code for Continuous Integration":
        return "d4"
    return "d1"


def parse_paullarionov_mcqs() -> list[dict]:
    """Parse all 60 scenario questions from paullarionov's practical_test_en.html."""
    txt = PAUL_HTML.read_text(encoding="utf-8")
    m = re.search(r"const QUESTIONS = (\[.*?\]);", txt, re.S)
    if not m:
        raise ValueError("Could not locate QUESTIONS array in practical_test_en.html")
    raw_qs = json.loads(m.group(1))
    out: list[dict] = []
    for q in raw_qs:
        sit = (q.get("situation") or "").strip()
        que = (q.get("question") or "").strip()
        stem = f"{sit}\n\n{que}".strip() if sit else que
        dom = _infer_paul_domain(q.get("scenario", ""), f"{stem} {q.get('explanation', '')}")
        hint, easy_id = DOMAIN_HINTS[dom]
        opts = {opt["letter"].lower(): opt["text"].strip() for opt in q["options"]}
        corr = q["correct"]
        ans = [c.lower() for c in corr] if isinstance(corr, list) else [str(corr).lower()]
        out.append({
            "id": f"paul_{int(q['n']):02d}",
            "source": f"60-Q Scenario Exam (paullarionov · {q.get('scenario', '')})",
            "domain": dom,
            "stem": stem,
            "options": opts,
            "answer": ans,
            "explanation": (q.get("explanation") or "").strip(),
            "shortcutHint": hint,
            "easyLessonId": easy_id,
        })
    return out


def build_quiz_data() -> dict:
    """Combine 30 Preporato + 50 Ujjwal + 60 Paullarionov questions into 140 total questions."""
    base = json.loads(QUIZ_JSON.read_text(encoding="utf-8"))
    enriched: list[dict] = []
    for idx, q in enumerate(base["questions"], start=1):
        hint, easy_id = DOMAIN_HINTS[q["domain"]]
        item = dict(q)
        item["id"] = f"prep_{idx:02d}"
        item["source"] = "Official-Style Scenario (Preporato)"
        item["shortcutHint"] = hint
        item["easyLessonId"] = easy_id
        enriched.append(item)
    enriched.extend(parse_ujjwal_mcqs())
    enriched.extend(parse_paullarionov_mcqs())
    base["questions"] = enriched
    return base


DAYS = [
    # WEEK 1: Core Mental Models & Domains 1-2
    {
        "day": 1, "date": "2026-12-01", "label": "Dec 1", "week": 1,
        "domain": "Setup + Core", "domainId": "core",
        "title": "Baseline, Partner Check & The Golden Rule",
        "study": "Read Easy Lessons 1 & 2 first (plain English!), then skim Guide Intro, Exam Format, Golden Rule, 5 Mental Models, and 7 Anti-Patterns. Confirm your company email is in the Claude Partner Network.",
        "easyDocs": [
            {"id": "easy_01", "label": "Easy Lesson 1: Golden Rule"},
            {"id": "easy_02", "label": "Easy Lesson 2: Models & 6 Scenarios"}
        ],
        "studyDocs": [
            {"id": "guide_day1", "label": "Read Day 1 Guide Pack"},
            {"id": "labs_glossary", "label": "Read Exam Glossary"}
        ],
        "studyLinks": [
            {"label": "Partner Network Check", "url": "https://claude.com/partners"},
            {"label": "Saurav YouTube Full Course", "url": "https://www.youtube.com/watch?v=-shVeIyObJ0"}
        ],
        "lab": "Read the Hands-On Labs Setup Guide & Glossary, verify python3/claude/uv in your terminal, and preview Refund Desk.",
        "labDocs": [
            {"id": "labs_overview", "label": "Read Labs Setup Guide"},
            {"id": "lab_refund_desk_readme", "label": "Preview Lab A: Refund Desk"}
        ],
        "drill": "Take a focused 5-question baseline (1 Q from each domain D1-D5) to diagnose your starting instincts.",
        "quizAction": {"label": "Start Day 1 Baseline (5 Qs: 1/Domain)", "preset": "baseline5", "dayNum": 1},
        "prompt": "What are my 2 weakest domains right now, and is my Partner Network company email confirmed?"
    },
    {
        "day": 2, "date": "2026-12-02", "label": "Dec 2", "week": 1,
        "domain": "D1 (27%)", "domainId": "d1",
        "title": "Stateless API, Canonical Loop & stop_reason",
        "study": "Start with Easy Lessons 3 & 4 (plain English!), then read Guide Chapter 1 (statelessness, stop_reason, 80%/100% token budgets) + Domain 1 Python SDK notes.",
        "easyDocs": [
            {"id": "easy_03", "label": "Easy Lesson 3: Loop & stop_reason"},
            {"id": "easy_04", "label": "Easy Lesson 4: Token Budgets"}
        ],
        "studyDocs": [
            {"id": "guide_ch1", "label": "Read Chapter 1 (API & Loop)"},
            {"id": "ujjwal_d1", "label": "Read Domain 1 Python SDK"}
        ],
        "studyLinks": [
            {"label": "Anthropic: Building with Claude API", "url": "https://anthropic.skilljar.com/claude-with-the-anthropic-api"}
        ],
        "lab": "Read and trace agentic_loop.py to see how messages[], stop_reason, and token usage control termination.",
        "labDocs": [
            {"id": "src_agentic_loop", "label": "View agentic_loop.py"}
        ],
        "drill": "Work through Q1 in Worked Questions, then run a focused 5-Q Domain 1 Drill (Set 1).",
        "quizAction": {"label": "Start Day 2 Drill: D1 Set 1 (5 Qs)", "preset": "d1_set1", "dayNum": 2},
        "prompt": "Why is parsing prose ('I am done') or using max_iterations as primary stop an anti-pattern?"
    },
    {
        "day": 3, "date": "2026-12-03", "label": "Dec 3", "week": 1,
        "domain": "D1 (27%)", "domainId": "d1",
        "title": "Hub-and-Spoke Multi-Agent Orchestration",
        "study": "Start with Easy Lessons 5 & 6 (Hub-and-Spoke, Parallel/Sequential, Sessions), then read Guide Chapter 3.",
        "easyDocs": [
            {"id": "easy_05", "label": "Easy Lesson 5: Hub & Spoke"},
            {"id": "easy_06", "label": "Easy Lesson 6: Flows & Sessions"}
        ],
        "studyDocs": [
            {"id": "guide_ch3", "label": "Read Chapter 3 (Multi-Agent)"},
            {"id": "guide_part2", "label": "Read Domain 1 Summary"}
        ],
        "studyLinks": [
            {"label": "Anthropic: Intro to Subagents", "url": "https://anthropic.skilljar.com/introduction-to-subagents"}
        ],
        "lab": "Run Lab B (Research Crew): `cd repos/claude-architect-labs/research-crew && claude` then `/research how companies use AI coding assistants in 2026`. Predict EXERCISES.md before running.",
        "labDocs": [
            {"id": "lab_research_crew_readme", "label": "Read Lab B: Research Crew"},
            {"id": "lab_research_crew_exercises", "label": "Read Lab B Exercises"}
        ],
        "drill": "Review Worked Q5 & Q10, then run a fresh 5-Q Domain 1 Drill (Set 2).",
        "quizAction": {"label": "Start Day 3 Drill: D1 Set 2 (5 Qs)", "preset": "d1_set2", "dayNum": 3},
        "prompt": "Explain why subagents never inherit coordinator history and why one subagent failure must return structured failure, not crash siblings."
    },
    {
        "day": 4, "date": "2026-12-04", "label": "Dec 4", "week": 1,
        "domain": "D1 (27%)", "domainId": "d1",
        "title": "Programmatic Gates, Hooks & Refund Lab",
        "study": "Start with Easy Lessons 1 & 19 (Golden Rule + Escalation Rules), then read Guide Ch. 8.1 & Ch. 3.6.",
        "easyDocs": [
            {"id": "easy_01", "label": "Review Easy Lesson 1: Golden Rule"},
            {"id": "easy_19", "label": "Easy Lesson 19: Escalation"}
        ],
        "studyDocs": [
            {"id": "guide_ch8", "label": "Read Chapter 8 (Escalation)"},
            {"id": "guide_worked", "label": "Read Worked Q2 & Q5"}
        ],
        "lab": "Run Lab A (Refund Desk): test ORD-5001 ($89), ORD-5002 ($1,249 hook block), then compare with `--settings '{\"disableAllHooks\": true}'`.",
        "labDocs": [
            {"id": "lab_refund_desk_readme", "label": "Read Lab A: Refund Desk"},
            {"id": "lab_refund_desk_exercises", "label": "Read Lab A Exercises"}
        ],
        "drill": "Drill Scenario: Retail Support (focus on programmatic refund gates & escalation).",
        "quizAction": {"label": "Start Support Scenario Drill", "preset": "support", "dayNum": 4},
        "prompt": "What happened when you disabled hooks in refund-desk? That is the Golden Rule in action."
    },
    {
        "day": 5, "date": "2026-12-05", "label": "Dec 5", "week": 1,
        "domain": "D2 (18%)", "domainId": "d2",
        "title": "Tool Descriptions, 4-5 Tool Limit & tool_choice",
        "study": "Start with Easy Lessons 7 & 8 (4-5 Tool Rule, tool_choice, Syntax vs Semantics), then read Guide Chapter 2.1-2.4.",
        "easyDocs": [
            {"id": "easy_07", "label": "Easy Lesson 7: Tool Descriptions"},
            {"id": "easy_08", "label": "Easy Lesson 8: tool_choice"}
        ],
        "studyDocs": [
            {"id": "guide_ch2", "label": "Read Chapter 2 (Tools)"},
            {"id": "ujjwal_d2", "label": "Read Domain 2 Python SDK"}
        ],
        "lab": "Inspect `repos/claude-architect-labs/refund-desk/server.py` tool docstrings & schemas alongside Lab A README.",
        "labDocs": [
            {"id": "lab_refund_desk_readme", "label": "Read Lab A: Refund Desk"}
        ],
        "drill": "Run a focused 5-Q Domain 2 Drill (Set 1: Tool descriptions & 4-5 tool limit).",
        "quizAction": {"label": "Start Day 5 Drill: D2 Set 1 (5 Qs)", "preset": "d2_set1", "dayNum": 5},
        "prompt": "Why does adding 20 tools to one agent fail, and how do you fix it?"
    },
    {
        "day": 6, "date": "2026-12-06", "label": "Dec 6", "week": 1,
        "domain": "D2 (18%)", "domainId": "d2",
        "title": "Error Taxonomy & MCP Tools/Resources/Prompts",
        "study": "Start with Easy Lessons 9 & 10 (Error Taxonomy + MCP Primitives & Scopes), then read Guide Ch. 2.5 & Ch. 4.",
        "easyDocs": [
            {"id": "easy_09", "label": "Easy Lesson 9: Tool Errors"},
            {"id": "easy_10", "label": "Easy Lesson 10: MCP Guide"}
        ],
        "studyDocs": [
            {"id": "guide_ch4", "label": "Read Chapter 4 (MCP)"},
            {"id": "guide_ch2", "label": "Review Ch. 2.5 (Error Taxonomy)"}
        ],
        "studyLinks": [
            {"label": "Anthropic: Intro to MCP", "url": "https://anthropic.skilljar.com/introduction-to-model-context-protocol"}
        ],
        "lab": "Test outage simulation in Research Crew (`ARCHIVE_DOWN=1 claude`) and inspect `team-repo/tickets.py` (MCP tool + `tickets://open` resource).",
        "labDocs": [
            {"id": "lab_research_crew_readme", "label": "Read Lab B Outage Test"},
            {"id": "lab_team_repo_readme", "label": "Read Lab C: Team Repo"}
        ],
        "drill": "Run a fresh 5-Q Domain 2 Drill (Set 2: Error taxonomy & MCP primitives).",
        "quizAction": {"label": "Start Day 6 Drill: D2 Set 2 (5 Qs)", "preset": "d2_set2", "dayNum": 6},
        "prompt": "Why is returning [] on a 403 Permission Denied a critical anti-pattern?"
    },
    {
        "day": 7, "date": "2026-12-07", "label": "Dec 7", "week": 1,
        "domain": "D1 + D2 Review", "domainId": "d2",
        "title": "Week 1 Consolidation & D1-D2 Mini-Drill",
        "study": "Review Guide Part II for Domain 1 (27%) & Domain 2 (18%) — 45% of the entire exam! Re-skim any fuzzy Easy Lesson (3-10).",
        "easyDocs": [
            {"id": "easy_05", "label": "Review L5: Hub & Spoke"},
            {"id": "easy_09", "label": "Review L9: Errors"},
            {"id": "easy_10", "label": "Review L10: MCP"}
        ],
        "studyDocs": [
            {"id": "guide_part2", "label": "Read Part II (D1 & D2 Notes)"}
        ],
        "lab": "Re-run `refund-desk/EXERCISES.md` & `research-crew/EXERCISES.md` (`./reset.sh` first) and check every edge case.",
        "labDocs": [
            {"id": "lab_refund_desk_exercises", "label": "Lab A Exercises"},
            {"id": "lab_research_crew_exercises", "label": "Lab B Exercises"}
        ],
        "drill": "Take the 10-Q Week 1 Checkpoint (D1 + D2 mixed) and target >= 80%.",
        "quizAction": {"label": "Week 1 Checkpoint: 10 Qs (D1+D2)", "preset": "w1_check", "dayNum": 7},
        "prompt": "Which D1/D2 concepts still feel fuzzy? Log exact rules you missed this week."
    },

    # WEEK 2: Domains 3-4 Mastery
    {
        "day": 8, "date": "2026-12-08", "label": "Dec 8", "week": 2,
        "domain": "D3 (20%)", "domainId": "d3",
        "title": "CLAUDE.md Hierarchy, Imports & Session Commands",
        "study": "Start with Easy Lesson 11 (CLAUDE.md Hierarchy & Commands), then read Guide Chapter 5.1 & 5.5 + Domain 3 notes.",
        "easyDocs": [
            {"id": "easy_11", "label": "Easy Lesson 11: CLAUDE.md"}
        ],
        "studyDocs": [
            {"id": "guide_ch5", "label": "Read Chapter 5 (Claude Code)"},
            {"id": "ujjwal_d3", "label": "Read Domain 3 Notes"}
        ],
        "studyLinks": [
            {"label": "Anthropic: Claude Code 101", "url": "https://anthropic.skilljar.com/claude-code-101"}
        ],
        "lab": "Run Lab C (Team Repo): `export TICKETS_TOKEN=demo-token && claude`, then test `/memory` and `/context`.",
        "labDocs": [
            {"id": "lab_team_repo_readme", "label": "Read Lab C: Team Repo"},
            {"id": "lab_team_repo_exercises", "label": "Read Lab C Exercises"}
        ],
        "drill": "Review Worked Q12 and run Domain 3 Drill (Set 1: CLAUDE.md hierarchy).",
        "quizAction": {"label": "Start Day 8 Drill: D3 Set 1 (5 Qs)", "preset": "d3_set1", "dayNum": 8},
        "prompt": "Where do team standards go vs personal-everywhere vs personal-this-project?"
    },
    {
        "day": 9, "date": "2026-12-09", "label": "Dec 9", "week": 2,
        "domain": "D3 (20%)", "domainId": "d3",
        "title": "Path Rules, Skills (context: fork) & Plan Mode",
        "study": "Start with Easy Lesson 12 (Path Rules, Forked Skills & Built-in Tools), then review Guide Chapter 5.2-5.3, 5.6-5.7.",
        "easyDocs": [
            {"id": "easy_12", "label": "Easy Lesson 12: Rules & Skills"}
        ],
        "studyDocs": [
            {"id": "guide_ch5", "label": "Review Ch. 5.2-5.7"}
        ],
        "studyLinks": [
            {"label": "Anthropic: Intro to Agent Skills", "url": "https://anthropic.skilljar.com/introduction-to-agent-skills"}
        ],
        "lab": "In Team Repo: test SHOP-12 (direct execution) vs SHOP-15 (Plan Mode via Shift+Tab) and `/codebase-map shop/billing`.",
        "labDocs": [
            {"id": "lab_team_repo_exercises", "label": "Complete Lab C Exercises"}
        ],
        "drill": "Run Domain 3 Drill (Set 2: Path rules, forked skills & Plan Mode).",
        "quizAction": {"label": "Start Day 9 Drill: D3 Set 2 (5 Qs)", "preset": "d3_set2", "dayNum": 9},
        "prompt": "When should a Skill use `context: fork` and `allowed-tools`?"
    },
    {
        "day": 10, "date": "2026-12-10", "label": "Dec 10", "week": 2,
        "domain": "D3 (20%)", "domainId": "d3",
        "title": "Claude Code Hooks & Headless CI Mode",
        "study": "Start with Easy Lessons 13 & 14 (Hooks + Plan Mode & Headless CI), then read Guide Chapter 5.4 & 5.8.",
        "easyDocs": [
            {"id": "easy_13", "label": "Easy Lesson 13: Hooks"},
            {"id": "easy_14", "label": "Easy Lesson 14: Plan & CI"}
        ],
        "studyDocs": [
            {"id": "guide_ch5", "label": "Read Ch. 5.4 & 5.8 (Hooks & CI)"},
            {"id": "guide_worked", "label": "Read Worked Q6 & Q11"}
        ],
        "studyLinks": [
            {"label": "Anthropic: Claude Code in Action", "url": "https://anthropic.skilljar.com/claude-code-in-action"}
        ],
        "lab": "Run Lab D (PR Reviewer): `./review.sh` (~45s), inspect `out/findings.json`, then test `./review.sh --rerun`.",
        "labDocs": [
            {"id": "lab_pr_reviewer_readme", "label": "Read Lab D: PR Reviewer"},
            {"id": "lab_pr_reviewer_exercises", "label": "Read Lab D Exercises"}
        ],
        "drill": "Run Domain 3 Drill (Set 3: Hooks & Headless CI flags).",
        "quizAction": {"label": "Start Day 10 Drill: D3 Set 3 (6 Qs)", "preset": "d3_set3", "dayNum": 10},
        "prompt": "Explain the difference between `--tools` and `--allowedTools` in headless CI."
    },
    {
        "day": 11, "date": "2026-12-11", "label": "Dec 11", "week": 2,
        "domain": "D3 (20%)", "domainId": "d3",
        "title": "Claude Code Deep Lab: Rules, Hooks & CI Passes",
        "study": "Review Guide Part II Domain 3 summary + Easy Lessons 11-14.",
        "easyDocs": [
            {"id": "easy_11", "label": "L11: CLAUDE.md"},
            {"id": "easy_13", "label": "L13: Hooks"},
            {"id": "easy_14", "label": "L14: CI Flags"}
        ],
        "studyDocs": [
            {"id": "guide_part2", "label": "Read Part II Domain 3 Summary"}
        ],
        "lab": "Complete all exercises in Lab D (`./review.sh` explicit criteria + per-file + cross-file integration pass vs `./review.sh --vague`).",
        "labDocs": [
            {"id": "lab_pr_reviewer_exercises", "label": "Lab D Exercises"}
        ],
        "drill": "Check off all D3 items in Checklist & run a full Domain 3 Mastery Sweep (16 Qs).",
        "quizAction": {"label": "Domain 3 Full Sweep (16 Qs)", "preset": "d3_all", "dayNum": 11},
        "prompt": "Why did the vague prompt miss the cross-file currency bug that the integration pass caught?"
    },
    {
        "day": 12, "date": "2026-12-12", "label": "Dec 12", "week": 2,
        "domain": "D4 (20%)", "domainId": "d4",
        "title": "Explicit Criteria, Few-Shot Limits & Chaining",
        "study": "Start with Easy Lesson 15 (Explicit Criteria, Few-Shot Limits, Chaining & Interview), then read Guide Ch. 6.1-6.4 + Domain 4 notes.",
        "easyDocs": [
            {"id": "easy_15", "label": "Easy Lesson 15: Criteria & Chaining"}
        ],
        "studyDocs": [
            {"id": "guide_ch6", "label": "Read Chapter 6 (Prompt Eng)"},
            {"id": "ujjwal_d4", "label": "Read Domain 4 Notes"}
        ],
        "lab": "Inspect `pr-reviewer/prompts/file_review.md` and `invoice-extractor/prompts/extract.md` to see explicit report/skip criteria and few-shot formatting.",
        "labDocs": [
            {"id": "lab_pr_reviewer_readme", "label": "Review Lab D Prompt Design"},
            {"id": "lab_invoice_extractor_readme", "label": "Preview Lab E: Invoice Extractor"}
        ],
        "drill": "Review Worked Q10 and run Domain 4 Drill (Set 1: Explicit criteria & chaining).",
        "quizAction": {"label": "Start Day 12 Drill: D4 Set 1 (5 Qs)", "preset": "d4_set1", "dayNum": 12},
        "prompt": "What can few-shot examples teach vs what can they NEVER guarantee?"
    },
    {
        "day": 13, "date": "2026-12-13", "label": "Dec 13", "week": 2,
        "domain": "D4 (20%)", "domainId": "d4",
        "title": "Schema Design, Validation-Retry & Batch API",
        "study": "Start with Easy Lessons 16 & 17 (Schemas/Retries + Batch API & Independent Review), then read Guide Ch. 6.5-6.8.",
        "easyDocs": [
            {"id": "easy_16", "label": "Easy Lesson 16: Schemas & Retry"},
            {"id": "easy_17", "label": "Easy Lesson 17: Batch & Review"}
        ],
        "studyDocs": [
            {"id": "guide_ch6", "label": "Review Ch. 6.5-6.8"},
            {"id": "guide_worked", "label": "Read Worked Q3, Q4, Q7"}
        ],
        "lab": "Run Lab E (Invoice Extractor): `cd repos/claude-architect-labs/invoice-extractor && uv run extract.py`. Inspect `inv-04` (conflict) & `inv-06` (info gap) + `batch_walkthrough.py`.",
        "labDocs": [
            {"id": "lab_invoice_extractor_readme", "label": "Read Lab E: Invoice Extractor"},
            {"id": "lab_invoice_extractor_exercises", "label": "Read Lab E Exercises"}
        ],
        "drill": "Run Domain 4 Drill (Set 2: Schemas, retries, Batch API & independent review).",
        "quizAction": {"label": "Start Day 13 Drill: D4 Set 2 (5 Qs)", "preset": "d4_set2", "dayNum": 13},
        "prompt": "Why does retrying inv-06 fail to recover the missing PO number?"
    },
    {
        "day": 14, "date": "2026-12-14", "label": "Dec 14", "week": 2,
        "domain": "D3 + D4 Review", "domainId": "d4",
        "title": "Week 2 Consolidation & Extraction Retry Lab",
        "study": "Review Guide Part II for Domain 3 (20%) & Domain 4 (20%) + Easy Lessons 15-17.",
        "easyDocs": [
            {"id": "easy_16", "label": "Review L16: Retries"},
            {"id": "easy_17", "label": "Review L17: Batch & Review"}
        ],
        "studyDocs": [
            {"id": "guide_part2", "label": "Read Part II (D3 & D4 Notes)"}
        ],
        "lab": "Run `uv run extract.py --simulate-slip` in Invoice Extractor and finish all exercises in `invoice-extractor/EXERCISES.md`.",
        "labDocs": [
            {"id": "lab_invoice_extractor_exercises", "label": "Lab E Exercises"}
        ],
        "drill": "Take the 10-Q Week 2 Checkpoint (D3 + D4 mixed) and aim >= 80%.",
        "quizAction": {"label": "Week 2 Checkpoint: 10 Qs (D3+D4)", "preset": "w2_check", "dayNum": 14},
        "prompt": "Summarize the 3 things every validation-retry prompt must include."
    },

    # WEEK 3: Domain 5 & All 6 Production Scenarios
    {
        "day": 15, "date": "2026-12-15", "label": "Dec 15", "week": 3,
        "domain": "D5 (15%)", "domainId": "d5",
        "title": "Lost-in-the-Middle, Scratchpads & Degradation",
        "study": "Start with Easy Lesson 18 (Lost-in-the-Middle, Scratchpads & Degradation), then read Guide Chapter 7 + Domain 5 notes.",
        "easyDocs": [
            {"id": "easy_18", "label": "Easy Lesson 18: Context & Scratchpads"}
        ],
        "studyDocs": [
            {"id": "guide_ch7", "label": "Read Chapter 7 (Context Mgmt)"},
            {"id": "ujjwal_d5", "label": "Read Domain 5 Notes"}
        ],
        "lab": "Inspect `refund-desk/.claude/hooks/after_tool.py` (PostToolUse trimming) & `research-crew` handoff structure.",
        "labDocs": [
            {"id": "lab_refund_desk_readme", "label": "Lab A PostToolUse Hook"},
            {"id": "lab_research_crew_readme", "label": "Lab B Context Handoffs"}
        ],
        "drill": "Review Worked Q8 and run Domain 5 Drill (Set 1: Lost-in-the-middle & scratchpads).",
        "quizAction": {"label": "Start Day 15 Drill: D5 Set 1 (5 Qs)", "preset": "d5_set1", "dayNum": 15},
        "prompt": "Why is 'increase the context window' ALWAYS a trap answer for attention degradation?"
    },
    {
        "day": 16, "date": "2026-12-16", "label": "Dec 16", "week": 3,
        "domain": "D5 (15%)", "domainId": "d5",
        "title": "Escalation Rules, Crash Recovery & Provenance",
        "study": "Start with Easy Lessons 19 & 20 (Escalation Rules + Crash Recovery & Provenance), then read Guide Chapter 8.1-8.5.",
        "easyDocs": [
            {"id": "easy_19", "label": "Easy Lesson 19: Escalation"},
            {"id": "easy_20", "label": "Easy Lesson 20: Recovery & QA"}
        ],
        "studyDocs": [
            {"id": "guide_ch8", "label": "Read Chapter 8 (Reliability)"}
        ],
        "lab": "Trace conflicting sources in `research-crew/docs/` (62% in 2025 vs 81% in 2026) and verify how both values are surfaced with attribution.",
        "labDocs": [
            {"id": "lab_research_crew_exercises", "label": "Lab B Conflict Exercises"}
        ],
        "drill": "Run Domain 5 Drill (Set 2: Escalation rules, crash recovery & provenance).",
        "quizAction": {"label": "Start Day 16 Drill: D5 Set 2 (5 Qs)", "preset": "d5_set2", "dayNum": 16},
        "prompt": "Why is model self-reported confidence NOT a valid escalation trigger?"
    },
    {
        "day": 17, "date": "2026-12-17", "label": "Dec 17", "week": 3,
        "domain": "D5 (15%)", "domainId": "d5",
        "title": "Stratified Sampling & Quality Beyond Averages",
        "study": "Review Easy Lesson 20 (Stratified Sampling & Coverage) + Guide Chapter 8.6 + Part II Domain 5.",
        "easyDocs": [
            {"id": "easy_20", "label": "Review L20: Stratified QA"}
        ],
        "studyDocs": [
            {"id": "guide_ch8", "label": "Review Ch. 8.6 (Stratification)"},
            {"id": "guide_part2", "label": "Read Part II Domain 5 Notes"}
        ],
        "lab": "Inspect scoring and human-review routing in `invoice-extractor/extract.py` & `labels.json`.",
        "labDocs": [
            {"id": "lab_invoice_extractor_readme", "label": "Lab E Confidence & Scoring"}
        ],
        "drill": "Review Worked Q9 and run a full Domain 5 Mastery Sweep.",
        "quizAction": {"label": "Domain 5 Full Sweep (15 Qs)", "preset": "d5_all", "dayNum": 17},
        "prompt": "How can 97% aggregate accuracy hide a 100% failure rate on one document type?"
    },
    {
        "day": 18, "date": "2026-12-18", "label": "Dec 18", "week": 3,
        "domain": "Scenarios 1-3", "domainId": "core",
        "title": "Scenario Deep Dive: Support, Code Gen & Research",
        "study": "Read Easy Lesson 2 (6 Scenarios) + The Six Production Scenarios (focus on Scenarios 1, 2, 3: Customer Support, Code Generation, Multi-Agent Research).",
        "easyDocs": [
            {"id": "easy_02", "label": "Easy Lesson 2: 6 Scenarios"},
            {"id": "easy_05", "label": "L5: Hub & Spoke"},
            {"id": "easy_19", "label": "L19: Escalation"}
        ],
        "studyDocs": [
            {"id": "guide_scenarios", "label": "Read 6 Production Scenarios"}
        ],
        "lab": "Compare Labs A, B, and C READMEs side-by-side and verify you can explain every architectural mechanism.",
        "labDocs": [
            {"id": "lab_refund_desk_readme", "label": "Lab A: Support"},
            {"id": "lab_team_repo_readme", "label": "Lab C: Code Gen"},
            {"id": "lab_research_crew_readme", "label": "Lab B: Research"}
        ],
        "drill": "Drill Scenario: Nightly Multi-Repo Audit in Focus Mode.",
        "quizAction": {"label": "Start Audit Scenario Drill", "preset": "audit", "dayNum": 18},
        "prompt": "For each of Scenarios 1-3, write down the #1 failure mode the exam tests."
    },
    {
        "day": 19, "date": "2026-12-19", "label": "Dec 19", "week": 3,
        "domain": "Scenarios 4-6", "domainId": "core",
        "title": "Scenario Deep Dive: Dev Prod, CI/CD & Extraction",
        "study": "Review Scenarios 4, 5, 6 (Developer Productivity, Claude Code for CI, Structured Data Extraction) + Easy Lessons 14, 16, 17.",
        "easyDocs": [
            {"id": "easy_14", "label": "L14: CI Flags"},
            {"id": "easy_16", "label": "L16: Schemas"},
            {"id": "easy_17", "label": "L17: Batch & Review"}
        ],
        "studyDocs": [
            {"id": "guide_scenarios", "label": "Review Scenarios 4-6"}
        ],
        "studyLinks": [
            {"label": "Preporato Cheat Sheet", "url": "https://preporato.com/blog/claude-certified-architect-cheat-sheet-2026"}
        ],
        "lab": "Compare Labs D (`pr-reviewer`) and E (`invoice-extractor`) side-by-side.",
        "labDocs": [
            {"id": "lab_pr_reviewer_readme", "label": "Lab D: CI Reviewer"},
            {"id": "lab_invoice_extractor_readme", "label": "Lab E: Extraction"}
        ],
        "drill": "Run a 10-Q Standalone Mixed Drill across D1-D5.",
        "quizAction": {"label": "Start 10-Q Mixed Drill", "preset": "standalone_mix", "dayNum": 19},
        "prompt": "For Scenarios 4-6, what are the deterministic mechanisms replacing prompt-only rules?"
    },
    {
        "day": 20, "date": "2026-12-20", "label": "Dec 20", "week": 3,
        "domain": "All Domains", "domainId": "core",
        "title": "12 Worked Questions & Distractor Elimination Drill",
        "study": "Read Exam-Day Strategy & all 12 Worked Questions in the Reader — cover the answer and justify why each of the 3 wrong choices is wrong.",
        "studyDocs": [
            {"id": "guide_worked", "label": "Read All 12 Worked Questions"},
            {"id": "guide_distinctions", "label": "Read Exam-Day Strategy"}
        ],
        "lab": "For each worked question, name which of the 7 Anti-Patterns or 5 Mental Models eliminates the distractors.",
        "labDocs": [
            {"id": "labs_glossary", "label": "Review Exam Glossary"}
        ],
        "drill": "Practice Multi-Select ('Select 2/3') questions + distractor elimination.",
        "quizAction": {"label": "Drill Multi-Select Questions", "preset": "multi_select", "dayNum": 20},
        "prompt": "Which distractor pattern tricked me most today?"
    },
    {
        "day": 21, "date": "2026-12-21", "label": "Dec 21", "week": 3,
        "domain": "All Domains", "domainId": "core",
        "title": "Critical Distinctions & 26-Item Checklist Audit",
        "study": "Read Golden Rule, 7 Anti-Patterns & 13 Critical Distinctions in the Reader (or Cheat Sheet tab) + Easy Lesson 1.",
        "easyDocs": [
            {"id": "easy_01", "label": "Review L1: Golden Rule"}
        ],
        "studyDocs": [
            {"id": "guide_distinctions", "label": "Read Golden Rule & Distinctions"}
        ],
        "lab": "Audit all 26 items in the Checklist tab honestly. Revisit any lab file for unchecked items.",
        "labDocs": [
            {"id": "labs_overview", "label": "Review Labs Overview"}
        ],
        "drill": "Open `repos/paullarionov-claude-certified-architect/practical_test_en.html` or study its Anki deck (`practical_test_en.apkg`).",
        "prompt": "How many of the 26 checklist items are genuinely 100% solid?"
    },

    # WEEK 4: Calibration, Timed Mocks & Final Polish
    {
        "day": 22, "date": "2026-12-22", "label": "Dec 22", "week": 4,
        "domain": "Mock Exam 1", "domainId": "mock",
        "title": "Timed Mock 1: Full 30-Question Simulation",
        "study": "No reading before the test — simulate real Pearson VUE closed-book conditions (strict 60-minute timer for 30 Qs).",
        "studyDocs": [
            {"id": "guide_distinctions", "label": "Review AFTER Mock Only"}
        ],
        "lab": "Click the Quiz button below to start Timed Mock Mode (60:00) across all 30 questions and submit in one sitting.",
        "drill": "Record your overall score and per-domain breakdown (D1-D5). Pass bar is 72%; aim >= 80%.",
        "quizAction": {"label": "Start 30-Q Timed Mock (60:00)", "preset": "mock30", "dayNum": 22},
        "prompt": "Record Mock 1 score per domain: D1=_%, D2=_%, D3=_%, D4=_%, D5=_%."
    },
    {
        "day": 23, "date": "2026-12-23", "label": "Dec 23", "week": 4,
        "domain": "Error Review", "domainId": "mock",
        "title": "Deep Mistake Dissection from Mock 1",
        "study": "Open Missed Questions Only in the Quiz tab and trace every miss back to the matching Guide chapter.",
        "studyDocs": [
            {"id": "guide_part2", "label": "Read Part II All Domains"},
            {"id": "daron_guide", "label": "Daron Pitfalls Guide"}
        ],
        "lab": "Re-open the lab README/EXERCISES matching each missed question so you tie the concept to code.",
        "labDocs": [
            {"id": "labs_overview", "label": "Labs Directory"}
        ],
        "drill": "Identify your 2 lowest-scoring domains from Mock 1 for Days 24-25.",
        "quizAction": {"label": "Train Missed Questions Queue", "preset": "missed", "dayNum": 23},
        "prompt": "List every missed question's root cause: knowledge gap, misread stem, or fell for prompt-only trap?"
    },
    {
        "day": 24, "date": "2026-12-24", "label": "Dec 24", "week": 4,
        "domain": "Weak Domain #1", "domainId": "mock",
        "title": "Targeted Remediation: Weakest Domain",
        "study": "Re-read the matching Guide chapter + Ujjwal deep notes for your lowest-scoring domain.",
        "studyDocs": [
            {"id": "ujjwal_d1", "label": "Ujjwal D1"},
            {"id": "ujjwal_d2", "label": "Ujjwal D2"},
            {"id": "ujjwal_d3", "label": "Ujjwal D3"},
            {"id": "ujjwal_d4", "label": "Ujjwal D4"},
            {"id": "ujjwal_d5", "label": "Ujjwal D5"}
        ],
        "lab": "Re-run the lab for your weakest domain from scratch (`./reset.sh` first) and complete every exercise.",
        "labDocs": [
            {"id": "labs_overview", "label": "Pick Lab for Weakest Domain"}
        ],
        "drill": "Auto-launch your weakest domain in Focus Trainer until 100%.",
        "quizAction": {"label": "Train Weakest Domain (10 Qs)", "preset": "weakest", "dayNum": 24},
        "prompt": "What exact mental model fixed my Weak Domain #1 mistakes?"
    },
    {
        "day": 25, "date": "2026-12-25", "label": "Dec 25", "week": 4,
        "domain": "Weak Domain #2", "domainId": "mock",
        "title": "Targeted Remediation: 2nd Weakest Domain",
        "study": "Re-read the matching Guide chapter + Part II notes for your 2nd lowest domain.",
        "studyDocs": [
            {"id": "guide_part2", "label": "Read Part II Domain Notes"}
        ],
        "lab": "Re-run the lab for your 2nd weakest domain and inspect every config/hook/schema file.",
        "labDocs": [
            {"id": "labs_overview", "label": "Pick Lab for 2nd Weakest Domain"}
        ],
        "drill": "Practice multi-response ('Select TWO/THREE') & current weakest domain questions.",
        "quizAction": {"label": "Train Weakest Domain (10 Qs)", "preset": "weakest", "dayNum": 25},
        "prompt": "What exact mental model fixed my Weak Domain #2 mistakes?"
    },
    {
        "day": 26, "date": "2026-12-26", "label": "Dec 26", "week": 4,
        "domain": "Mock Exam 2", "domainId": "mock",
        "title": "Full Stamina Calibration (60-Q Timed Practice)",
        "study": "Review pacing strategy: 60 Qs in 120 min = 25 min per scenario (4 scenarios) + 15 min final review.",
        "studyDocs": [
            {"id": "guide_distinctions", "label": "Read Exam-Day Strategy"}
        ],
        "studyLinks": [
            {"label": "Preporato Full Practice Tests", "url": "https://preporato.com/certificates/claude-certified-architect"}
        ],
        "lab": "Take a full 60-Q timed practice test (Preporato / `paullarionov/practical_test_en.html` + repo 30 Qs) under a strict 120-min timer.",
        "drill": "Launch the 60-Q Paullarionov Scenario Exam (or 60-Q Weighted Exam) under a 120:00 timer — target >= 85%.",
        "quizAction": {"label": "Start 60-Q Paullarionov Exam (120:00)", "preset": "paul60", "dayNum": 26},
        "prompt": "How was my pacing at Q30 and Q60? Did I have 15 minutes left to review flagged items?"
    },
    {
        "day": 27, "date": "2026-12-27", "label": "Dec 27", "week": 4,
        "domain": "Mock 2 Review", "domainId": "mock",
        "title": "Mock 2 Error Dissection & Multi-Select Mastery",
        "study": "Dissect every miss from Day 26 using the Guide chapters and Part II notes.",
        "studyDocs": [
            {"id": "guide_part2", "label": "Read Part II Revision Notes"}
        ],
        "lab": "Fast 30-min code read of core config files across Labs A-E (CLAUDE.md, .mcp.json, settings.json, invoice.schema.json, review.sh).",
        "drill": "Clear every remaining question in your Missed Questions Queue.",
        "quizAction": {"label": "Clear Missed Questions Queue", "preset": "missed", "dayNum": 27},
        "prompt": "Are there any remaining subtle distinctions (e.g. --tools vs --allowedTools, --resume vs fork_session)?"
    },
    {
        "day": 28, "date": "2026-12-28", "label": "Dec 28", "week": 4,
        "domain": "Final Calibration", "domainId": "mock",
        "title": "Rapid-Fire Cheat Sheet, Traps & 6 Scenarios",
        "study": "Read Golden Rule, 5 Mental Models, 7 Anti-Patterns, 13 Critical Distinctions & 6 Scenarios.",
        "easyDocs": [
            {"id": "easy_01", "label": "L1: Golden Rule"},
            {"id": "easy_02", "label": "L2: Scenarios"}
        ],
        "studyDocs": [
            {"id": "guide_distinctions", "label": "Read Cheat Sheet & Distinctions"},
            {"id": "guide_scenarios", "label": "Read 6 Scenarios"}
        ],
        "lab": "No heavy coding today — mentally walk through all 6 scenarios and name the deterministic mechanism in each.",
        "drill": "Take one final 30-Q Timed Mock — target >= 90% in <= 45 minutes.",
        "quizAction": {"label": "Final 30-Q Timed Mock (60:00)", "preset": "mock30", "dayNum": 28},
        "prompt": "Final mock score and confidence check across all 5 domains."
    },
    {
        "day": 29, "date": "2026-12-29", "label": "Dec 29", "week": 4,
        "domain": "Pre-Exam Eve", "domainId": "mock",
        "title": "Light Review, Pearson VUE Check & Rest",
        "study": "Light 60-90m review only: verify all 26 Checklist items and skim Critical Distinctions.",
        "studyDocs": [
            {"id": "guide_distinctions", "label": "Skim Distinctions & Strategy"}
        ],
        "lab": "Run Pearson VUE OnVUE system check (if online) or confirm test center ID, address, and appointment time.",
        "drill": "Stop studying after dinner and sleep 8 hours so reading focus is sharp tomorrow.",
        "prompt": "System check passed, ID ready, appointment confirmed, 26/26 checklist items checked."
    },
    {
        "day": 30, "date": "2026-12-30", "label": "Dec 30", "week": 4,
        "domain": "EXAM DAY", "domainId": "mock",
        "title": "Pass CCA-F (CCAR-F) — 120 Minutes, 60 Questions",
        "study": "Morning warm-up (20m): read Easy Lesson 1 (Golden Rule) + 5 Mental Models + Exam-Day Strategy once.",
        "easyDocs": [
            {"id": "easy_01", "label": "L1: Golden Rule Warmup"}
        ],
        "studyDocs": [
            {"id": "guide_distinctions", "label": "20m Exam-Day Warmup"}
        ],
        "lab": "In the exam: read each scenario intro once carefully; per question check (1) how many to select, (2) domain, (3) right way vs anti-pattern, (4) Golden Rule.",
        "drill": "Pace: ~25 min per scenario + 15 min review flagged items. Go earn that 720+!",
        "prompt": "Post-exam celebration & score log!"
    }
]

LABS = [
    {
        "id": "lab-refund-desk",
        "name": "Lab A: Refund Desk",
        "path": "repos/claude-architect-labs/refund-desk",
        "scenario": "Customer Support Resolution Agent",
        "domains": "D1 (27%), D2 (18%), D5 (15%)",
        "docs": [
            {"id": "lab_refund_desk_readme", "label": "Read Lab A README"},
            {"id": "lab_refund_desk_exercises", "label": "Read Exercises"}
        ],
        "concepts": [
            "MCP tools (`get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`) & boundary descriptions",
            "Structured errors (`errorCategory`, `isRetryable`) & access failure vs empty result",
            "PreToolUse hook (`gate.py`) blocking refunds > $500 & enforcing customer verification",
            "PostToolUse hook (`after_tool.py`) normalizing & trimming tool outputs",
            "Prompt-only vs hook enforcement (`--settings '{\"disableAllHooks\": true}'`)"
        ],
        "commands": "cd repos/claude-architect-labs/refund-desk\n./reset.sh\nclaude\n# Try: \"I'm Priya Shah, priya.shah@example.com. Refund my laptop ORD-5002.\""
    },
    {
        "id": "lab-research-crew",
        "name": "Lab B: Research Crew",
        "path": "repos/claude-architect-labs/research-crew",
        "scenario": "Multi-Agent Research System",
        "domains": "D1 (27%), D2 (18%), D5 (15%)",
        "docs": [
            {"id": "lab_research_crew_readme", "label": "Read Lab B README"},
            {"id": "lab_research_crew_exercises", "label": "Read Exercises"}
        ],
        "concepts": [
            "Hub-and-spoke coordinator (`.claude/commands/research.md`) + 4 subagents (`.claude/agents/*.md`)",
            "Isolated contexts & explicit prompt context passing",
            "Parallel subagent spawning & scoped tools per subagent",
            "`${ARCHIVE_DOWN:-0}` env expansion in `.mcp.json` & transient outage handling",
            "Provenance & conflicting sources (62% in 2025 vs 81% in 2026)"
        ],
        "commands": "cd repos/claude-architect-labs/research-crew\nclaude\n# In Claude Code: /research how companies use AI coding assistants in 2026\n# Outage test: ARCHIVE_DOWN=1 claude"
    },
    {
        "id": "lab-team-repo",
        "name": "Lab C: Team Repo",
        "path": "repos/claude-architect-labs/team-repo",
        "scenario": "Code Generation with Claude Code & Developer Productivity",
        "domains": "D2 (18%), D3 (20%)",
        "docs": [
            {"id": "lab_team_repo_readme", "label": "Read Lab C README"},
            {"id": "lab_team_repo_exercises", "label": "Read Exercises"}
        ],
        "concepts": [
            "`CLAUDE.md` hierarchy, `@docs/standards/*.md` imports, directory `shop/billing/CLAUDE.md`",
            "Path-scoped rules in `.claude/rules/` (`tests.md` with `paths: [\"**/*_test.py\"]`, `api.md`)",
            "Project command (`/review`) & forked Skill (`.claude/skills/codebase-map/SKILL.md` with `context: fork`)",
            "`.mcp.json` with `${TICKETS_TOKEN}` & `tickets://open` MCP resource",
            "Direct execution (SHOP-12 small bug) vs Plan Mode (SHOP-15 multi-file `utcnow()`)"
        ],
        "commands": "cd repos/claude-architect-labs/team-repo\n./reset.sh\nexport TICKETS_TOKEN=demo-token\nclaude\n# Try: /memory, /context, /codebase-map shop/billing"
    },
    {
        "id": "lab-pr-reviewer",
        "name": "Lab D: PR Reviewer",
        "path": "repos/claude-architect-labs/pr-reviewer",
        "scenario": "Claude Code for Continuous Integration",
        "domains": "D3 (20%), D4 (20%)",
        "docs": [
            {"id": "lab_pr_reviewer_readme", "label": "Read Lab D README"},
            {"id": "lab_pr_reviewer_exercises", "label": "Read Exercises"}
        ],
        "concepts": [
            "Non-interactive headless CI: `claude -p ... --output-format json --json-schema`",
            "Independent review sessions: 1 session per file + cross-file integration pass (eliminates self-review bias)",
            "Explicit report/skip criteria & severity rubric (`prompts/file_review.md`) vs `--vague`",
            "Enum schemas (`detected_pattern`, `confidence`) in `findings.schema.json`",
            "Re-review (`./review.sh --rerun`) reporting only new/open issues"
        ],
        "commands": "cd repos/claude-architect-labs/pr-reviewer\n./review.sh\ncat out/findings.json\n# Compare against: ./review.sh --vague"
    },
    {
        "id": "lab-invoice-extractor",
        "name": "Lab E: Invoice Extractor",
        "path": "repos/claude-architect-labs/invoice-extractor",
        "scenario": "Structured Data Extraction",
        "domains": "D4 (20%), D5 (15%)",
        "docs": [
            {"id": "lab_invoice_extractor_readme", "label": "Read Lab E README"},
            {"id": "lab_invoice_extractor_exercises", "label": "Read Exercises"}
        ],
        "concepts": [
            "`invoice.schema.json` with nullable fields & `other`/`unclear` + detail string",
            "Pydantic semantic checks (totals match, `conflict_detected` on inv-04)",
            "Validation-retry loop: passes doc + failed JSON + exact errors (`--simulate-slip`)",
            "Information gap limit: inv-06 missing PO number cannot be fixed by retries -> human review",
            "Stratified accuracy scoring & `batch_walkthrough.py` (Batches API `custom_id`, 24h window)"
        ],
        "commands": "cd repos/claude-architect-labs/invoice-extractor\nuv run extract.py\nuv run extract.py --simulate-slip\n# Also read batch_walkthrough.py"
    },
    {
        "id": "lab-agentic-loop",
        "name": "Lab F: Raw Python Agentic Loop",
        "path": "repos/claude-architect-foundations-study-guide/src/agentic_loop.py",
        "scenario": "Core Messages API Loop (Domain 1 Foundation)",
        "domains": "D1 (27%)",
        "docs": [
            {"id": "src_agentic_loop", "label": "View agentic_loop.py"}
        ],
        "concepts": [
            "Stateless `messages` array management",
            "`while True` loop branching on `response.stop_reason`",
            "Appending `assistant` tool_use blocks and `user` tool_result blocks",
            "Programmatic token budget tracking outside the model"
        ],
        "commands": "python3 -m py_compile repos/claude-architect-foundations-study-guide/src/agentic_loop.py\n# Click 'View agentic_loop.py' above to read it directly"
    }
]

CHECKLIST = [
    "I can explain the agentic loop and why stop_reason (never prose parsing or iteration caps) controls termination",
    "I know the hub-and-spoke rules: isolated contexts, explicit data passing, coordinator-mediated communication, isolated failure",
    "I can choose parallel vs sequential vs hybrid execution from data dependencies",
    "I know escalation triggers (ambiguity, irreversibility, explicit request, no progress) and non-triggers (sentiment, self-reported confidence)",
    "I know tool descriptions route selection, and 4-5 scoped tools is the reliable range (degrades around 18+)",
    "I can state all three tool_choice values (auto, any, named tool) and their use cases",
    "I can classify errors by isRetryable and design a structured partial-failure response",
    "I know the CLAUDE.md hierarchy, what is version controlled, and the team-config-in-user-file trap",
    "I know .mcp.json vs ~/.claude.json and ${ENV_VAR} secret expansion",
    "I can distinguish MCP tools (actions), resources (read-only data), and prompts (reusable templates)",
    "I know hook events (PreToolUse, PostToolUse, Stop, PreCompact, SubagentStop) and why hooks beat CLAUDE.md for guarantees",
    "I know context: fork, allowed-tools, and path-scoped rules (.claude/rules/ with paths: globs)",
    "I know the headless flags: -p, --output-format json, --tools (restrict) and --allowedTools (pre-approve)",
    "I can rewrite vague prompt guidance into explicit, testable criteria",
    "I know few-shot teaches format and reasoning but cannot enforce tool ordering",
    "I know schemas fix syntax errors, while evaluation/review catches semantic errors",
    "I can design nullable/unclear/other schemas and a validation-retry prompt (doc + failed JSON + exact errors)",
    "I know retries fix execution errors, never information gaps",
    "I know the full Batch API vs real-time table (50% cheaper, <=24h, no SLA, no tool loops, custom_id) and both trap directions",
    "I know why independent review sessions beat self-review",
    "I can explain lost-in-the-middle and its mitigations (key facts up front, focused passes)",
    "I can detect context degradation (re-running tools, generic patterns, contradictions) and remediate with scratchpads, compaction, and offloading",
    "I can design manifest-based crash recovery with idempotent tools and circuit breakers",
    "I know why aggregate accuracy masks per-type failures and how stratified sampling fixes it",
    "I have the seven anti-patterns and five mental models down cold",
    "I have taken at least two full-length timed practice tests and reviewed every miss"
]

FLASHCARDS = [
    # --- 10 Core Rules & Syntax Cards ---
    {"id": "fc_01", "week": 1, "days": [1, 4, 21, 28, 30], "domain": "core", "category": "core-rule",
     "front": "What is The Golden Rule of the CCA-F exam?",
     "back": "Programmatic enforcement ALWAYS beats prompt-based guidance. Prompts are probabilistic; hooks, gates, schemas, and hard stops are deterministic.",
     "shortcut": "Words like ALWAYS / NEVER / MUST -> pick code mechanism, never system prompt."},
    {"id": "fc_02", "week": 1, "days": [1, 2, 22, 29], "domain": "core", "category": "core-rule",
     "front": "When do you pick Haiku vs. Sonnet vs. Opus?",
     "back": "Haiku = simple, high-volume/low-latency sorting & routing. Sonnet = standard production workhorse (default exam anchor). Opus = hardest multi-step reasoning where capability beats cost.",
     "shortcut": "Routine production task -> Sonnet (not Opus). High-volume triage -> Haiku."},
    {"id": "fc_03", "week": 1, "days": [2, 7, 22, 28], "domain": "d1", "category": "core-rule",
     "front": "Name the 4 key stop_reason values and how your agentic loop must handle each.",
     "back": "end_turn = task complete (break); tool_use = execute tool & append assistant+user tool_result; max_tokens = truncated (never parse as complete!); refusal = declined request (handle cleanly).",
     "shortcut": "Also know pause_turn (resend as-is to resume server tool) and model_context_window_exceeded."},
    {"id": "fc_04", "week": 1, "days": [2, 7, 24], "domain": "d1", "category": "core-rule",
     "front": "How do you enforce a token budget in a long-running agentic loop?",
     "back": "Track cumulative input + output tokens from response.usage outside the model. At ~80% inject a soft wrap-up prompt; at 100% execute a programmatic break.",
     "shortcut": "80% = soft prompt warning; 100% = hard programmatic break."},
    {"id": "fc_05", "week": 1, "days": [5, 7, 24], "domain": "d2", "category": "core-rule",
     "front": "What are the 5 parts of a great tool description, and how many tools per agent?",
     "back": "4-5 tools per agent (accuracy degrades at ~18+). Description needs: (1) 1-sentence purpose, (2) param constraints, (3) boundary ('use X instead'), (4) 1-2 examples, (5) empty/error shape.",
     "shortcut": "Claude routes by tool DESCRIPTION, not tool name or system prompt hints."},
    {"id": "fc_06", "week": 1, "days": [6, 7, 25], "domain": "d2", "category": "core-rule",
     "front": "Which errors get isRetryable: true vs. isRetryable: false?",
     "back": "TRUE = Transient only (timeout, 429 rate limit, 503 unavailable). FALSE = Validation, Business Logic (past 30-day window), Permission (403), and Not Found.",
     "shortcut": "Only transient infrastructure glitches are retryable."},
    {"id": "fc_07", "week": 2, "days": [10, 11, 14, 25], "domain": "d3", "category": "core-rule",
     "front": "How do PreToolUse hooks block an action, and how do you run tests before git commit?",
     "back": "Return exit code 2 (or JSON permissionDecision: 'deny'). Since there is no dedicated commit event, use PreToolUse matching Bash with if: 'Bash(git commit*)'.",
     "shortcut": "Exit 0 = allow; Exit 2 = block. Put team hooks in committed .claude/settings.json."},
    {"id": "fc_08", "week": 2, "days": [13, 14, 27], "domain": "d4", "category": "core-rule",
     "front": "What 3 inputs MUST every validation-retry prompt include?",
     "back": "(1) The original source document, (2) the failed JSON output, and (3) the exact validation errors, with instructions to fix only those errors.",
     "shortcut": "Retries fix execution errors (bad date/math), NEVER information gaps (missing PO)."},
    {"id": "fc_09", "week": 3, "days": [15, 17, 21], "domain": "d5", "category": "core-rule",
     "front": "What are the 4 signals of context degradation, and how do you fix them?",
     "back": "Signals: (1) re-running tools already in history, (2) generic 'typical patterns' prose, (3) inconsistent answers, (4) citing unprovided info. Fix: scratchpad selective recall, compaction, subagent offloading.",
     "shortcut": "Put key CASE FACTS at the very top of the prompt — never 'increase context window'."},
    {"id": "fc_10", "week": 3, "days": [16, 17, 20], "domain": "d5", "category": "core-rule",
     "front": "When MUST a support agent escalate to a human vs. handle autonomously?",
     "back": "ESCALATE: explicit human request, policy ambiguity/gap, irreversible/above-threshold ($500+), repeated no progress, unresolvable conflicts. DO NOT escalate for angry sentiment or low model self-confidence.",
     "shortcut": "Complexity is the agent's job; ambiguity is a human's job."},

    # --- 7 Anti-Patterns ---
    {"id": "fc_11", "week": 2, "days": [12, 14, 21, 28], "domain": "d4", "category": "anti-pattern",
     "front": "ANTI-PATTERN #1: Using few-shot examples to enforce tool-calling order.",
     "back": "Why wrong: Ordering is a compliance requirement, and few-shot examples are probabilistic. Fix: Enforce prerequisites programmatically via PreToolUse hooks or orchestration gates.",
     "shortcut": "Few-shot = format & classification reasoning YES; ordering compliance NO."},
    {"id": "fc_12", "week": 3, "days": [16, 21, 28, 29], "domain": "d5", "category": "anti-pattern",
     "front": "ANTI-PATTERN #2: Escalating whenever Claude's self-reported confidence is low.",
     "back": "Why wrong: Model confidence scores are poorly calibrated. Fix: Escalate on deterministic rules (policy ambiguity, dollar thresholds, irreversibility, explicit user request).",
     "shortcut": "Never trust self-reported confidence as an escalation or QA gate."},
    {"id": "fc_13", "week": 2, "days": [13, 14, 21, 28], "domain": "d4", "category": "anti-pattern",
     "front": "ANTI-PATTERN #3: Using the Batch API for user-facing or interactive flows.",
     "back": "Why wrong: Batch API has NO latency SLA (can take up to 24 hours) and cannot run interactive tool-use loops. Fix: Use Real-Time API with streaming when a user is waiting.",
     "shortcut": "Batch = overnight/bulk (50% cheaper, custom_id). Waiting user = Real-time."},
    {"id": "fc_14", "week": 3, "days": [15, 21, 28, 29], "domain": "d5", "category": "anti-pattern",
     "front": "ANTI-PATTERN #4: Increasing the context window to fix missed mid-prompt facts.",
     "back": "Why wrong: Lost-in-the-middle attention decay persists regardless of window size. Fix: Put authoritative facts at the top, trim tool noise, and split into focused subagent passes.",
     "shortcut": "'Bigger context window' is always a trap answer for attention issues."},
    {"id": "fc_15", "week": 1, "days": [6, 7, 21, 28], "domain": "d2", "category": "anti-pattern",
     "front": "ANTI-PATTERN #5: Returning an empty list [] silently when a tool hits 403 or timeout.",
     "back": "Why wrong: Collapses failure into '0 results found' and blocks recovery. Fix: Return structured error context with error_type, isRetryable, partial results, and recovery alternatives.",
     "shortcut": "403 Permission Denied != 0 matching records."},
    {"id": "fc_16", "week": 1, "days": [5, 7, 21, 28], "domain": "d2", "category": "anti-pattern",
     "front": "ANTI-PATTERN #6: Loading 18+ tools onto one all-purpose agent.",
     "back": "Why wrong: Tool selection accuracy degrades sharply around 18+ tools. Fix: Split into single-responsibility subagents with 4-5 scoped tools each.",
     "shortcut": "4-5 tools = sweet spot; 18+ tools = split into subagents."},
    {"id": "fc_17", "week": 2, "days": [13, 14, 21, 28], "domain": "d4", "category": "anti-pattern",
     "front": "ANTI-PATTERN #7: Relying on 'Always respond in valid JSON' in the system prompt.",
     "back": "Why wrong: Prompt-only formatting is probabilistic and can still fail syntax parsing. Fix: Use schema enforcement (Structured Outputs / tool schema) plus semantic value validation.",
     "shortcut": "Format guarantees come from schemas, never system-prompt wishes."},

    # --- 13 Critical Distinctions ---
    {"id": "fc_18", "week": 1, "days": [2, 21, 27], "domain": "d1", "category": "distinction",
     "front": "DISTINCTION: stop_reason 'end_turn' vs. 'tool_use' vs. 'max_tokens'",
     "back": "end_turn = done (break loop). tool_use = execute tool & continue loop. max_tokens = cut off at output cap (handle truncation; never treat as complete).",
     "shortcut": "Never parse natural language to decide if the loop is done."},
    {"id": "fc_19", "week": 1, "days": [5, 21, 27], "domain": "d2", "category": "distinction",
     "front": "DISTINCTION: tool_choice 'auto' vs. 'any' vs. named tool",
     "back": "auto = Claude may reply in text OR call a tool. any = Claude MUST call some tool from the list. {'type':'tool','name':X} = Claude MUST call tool X (note: newest models prefer Structured Outputs).",
     "shortcut": "auto = optional; any = must pick a tool; named = forced specific schema."},
    {"id": "fc_20", "week": 2, "days": [8, 11, 21, 27], "domain": "d3", "category": "distinction",
     "front": "DISTINCTION: ~/.claude/CLAUDE.md vs. .claude/CLAUDE.md vs. CLAUDE.local.md",
     "back": "~/.claude/CLAUDE.md = personal across ALL projects. Project/root or .claude/CLAUDE.md = committed team rules. CLAUDE.local.md = personal rules for THIS repo only (gitignored).",
     "shortcut": "Teammates ignoring your rules? You put them in ~/.claude/CLAUDE.md by mistake!"},
    {"id": "fc_21", "week": 2, "days": [9, 11, 21, 27], "domain": "d3", "category": "distinction",
     "front": "DISTINCTION: Skill with 'context: fork' vs. default Skill context",
     "back": "context: fork runs the skill inside an isolated subagent so verbose output never pollutes the main conversation. Default runs inline in the main chat.",
     "shortcut": "Combine context: fork + allowed-tools: [Read, Grep, Glob] for safe exploration."},
    {"id": "fc_22", "week": 2, "days": [12, 16, 21, 27], "domain": "d4", "category": "distinction",
     "front": "DISTINCTION: Syntax Errors vs. Semantic Errors in JSON Extraction",
     "back": "Syntax errors = broken JSON / wrong type / missing key (100% fixed by schemas). Semantic errors = valid JSON with wrong numbers or hallucinated category (caught only by validators & review).",
     "shortcut": "Schemas enforce shape; Pydantic validators + review enforce truth."},
    {"id": "fc_23", "week": 1, "days": [6, 21, 27], "domain": "d2", "category": "distinction",
     "front": "DISTINCTION: MCP Tools vs. Resources vs. Prompts (+ .mcp.json vs ~/.claude.json)",
     "back": "Tool = action with params. Resource = read-only browsable data (tickets://open). Prompt = reusable instruction template. .mcp.json = committed team config with ${ENV_VAR}; ~/.claude.json = personal.",
     "shortcut": "Never commit raw secrets in .mcp.json — always use ${ENV_VAR}."},
    {"id": "fc_24", "week": 2, "days": [10, 14, 21, 27], "domain": "d3", "category": "distinction",
     "front": "DISTINCTION: Headless CI flags '-p', '--tools', '--allowedTools', '--disallowedTools'",
     "back": "-p (--print) = non-interactive mode (without it CI hangs). --tools = restricts which tools exist at all. --allowedTools = pre-approves tools so no permission prompt pauses CI.",
     "shortcut": "Safe automated CI uses BOTH --tools (least privilege) AND --allowedTools (no prompts)."},
    {"id": "fc_25", "week": 2, "days": [9, 14, 21, 27], "domain": "d3", "category": "distinction",
     "front": "DISTINCTION: Plan Mode vs. Direct Execution",
     "back": "Plan Mode = multi-file coordinated changes, multiple valid architectural designs, unfamiliar repo exploration. Direct Execution = single-file fix, clear stack trace, simple typo.",
     "shortcut": "Multi-file + architectural choices -> Plan Mode (Shift+Tab)."},
    {"id": "fc_26", "week": 1, "days": [3, 21, 27], "domain": "d1", "category": "distinction",
     "front": "DISTINCTION: '--resume <session>' vs. 'fork_session'",
     "back": "--resume continues the same session with full history intact. fork_session branches an independent copy from a baseline — changes in the fork never propagate back.",
     "shortcut": "Same track = --resume; safe side experiment = fork_session."},
    {"id": "fc_27", "week": 3, "days": [17, 21, 27, 29], "domain": "d5", "category": "distinction",
     "front": "DISTINCTION: Stratified Sampling vs. Random Sampling (QA)",
     "back": "97% random/aggregate accuracy can hide 0% accuracy on a rare 3% document type. Stratified sampling checks accuracy per document type AND per field with per-stratum thresholds.",
     "shortcut": "Aggregate accuracy hides rare-type failures; stratify by doc type & field."},
    {"id": "fc_28", "week": 2, "days": [12, 17, 21, 27], "domain": "d4", "category": "distinction",
     "front": "DISTINCTION: Self-Review in Same Session vs. Independent Multi-Instance Review",
     "back": "Same-session self-review retains generation reasoning and is biased toward approving bugs. Independent instances see ONLY the artifact, using per-file passes + a cross-file integration pass.",
     "shortcut": "Never pass the generator's reasoning transcript to the reviewer."},
    {"id": "fc_29", "week": 2, "days": [8, 11, 21, 27], "domain": "d3", "category": "distinction",
     "front": "DISTINCTION: .claude/rules/ (paths: globs) vs. subdirectory CLAUDE.md vs. @imports",
     "back": ".claude/rules/ with paths: loads for matching files across ANY folder (e.g. **/*_test.py). subdir/CLAUDE.md loads only in that directory. @path imports load at startup (organize without saving context).",
     "shortcut": "Rules for *_test.py scattered across folders -> .claude/rules/ with paths:."},
    {"id": "fc_30", "week": 3, "days": [16, 20, 27], "domain": "d5", "category": "distinction",
     "front": "DISTINCTION: Manifest Crash Recovery vs. Circuit Breaker vs. Coverage Annotation",
     "back": "Manifest = checkpoint file of completed/pending steps (paired with idempotent tools). Circuit breaker = stop hammering after N failures. Coverage annotation = explicitly report 3/4 scanned + skipped reasons.",
     "shortcut": "Never let 0 findings on 60% coverage masquerade as 100% clean."},

    # --- 6 Production Scenarios ---
    {"id": "fc_31", "week": 3, "days": [1, 4, 18, 28], "domain": "d1", "category": "scenario",
     "front": "SCENARIO 1: Customer Support Resolution Agent (Primary Domains & Traps)",
     "back": "Domains: D1, D2, D5. Expect: programmatic refund gates (>$500), verify identity before lookup, ambiguity escalates (sentiment/self-confidence do NOT), structured tool errors & structured handoff JSON.",
     "shortcut": "Lab match: repos/claude-architect-labs/refund-desk"},
    {"id": "fc_32", "week": 3, "days": [8, 9, 18, 28], "domain": "d3", "category": "scenario",
     "front": "SCENARIO 2: Code Generation with Claude Code (Primary Domains & Traps)",
     "back": "Domains: D3, D5. Expect: CLAUDE.md hierarchy (team vs ~/.claude vs CLAUDE.local.md), .claude/rules/ path globs, forked Skills, Plan Mode vs Direct Execution, --resume vs fork_session, /compact survival.",
     "shortcut": "Lab match: repos/claude-architect-labs/team-repo"},
    {"id": "fc_33", "week": 3, "days": [3, 18, 28, 30], "domain": "d1", "category": "scenario",
     "front": "SCENARIO 3: Multi-Agent Research System (Primary Domains & Traps)",
     "back": "Domains: D1, D2, D5. Expect: hub-and-spoke (no peer-to-peer), isolated contexts with explicit prompt data, parallel fan-out, partial-failure resilience, provenance + surfacing conflicting sources (62% vs 81%).",
     "shortcut": "Lab match: repos/claude-architect-labs/research-crew"},
    {"id": "fc_34", "week": 3, "days": [5, 19, 28, 30], "domain": "d2", "category": "scenario",
     "front": "SCENARIO 4: Developer Productivity with Claude (Primary Domains & Traps)",
     "back": "Domains: D2, D3, D1. Expect: incremental built-in tools (Grep/Glob -> Read range -> Edit), 4-5 scoped tools per agent, .mcp.json vs ~/.claude.json with ${ENV_VAR} secrets.",
     "shortcut": "Lab match: repos/claude-architect-labs/team-repo"},
    {"id": "fc_35", "week": 3, "days": [10, 11, 19, 28], "domain": "d3", "category": "scenario",
     "front": "SCENARIO 5: Claude Code for Continuous Integration (Primary Domains & Traps)",
     "back": "Domains: D3, D4. Expect: -p headless mode, --output-format json, --tools vs --allowedTools, PreToolUse hooks, explicit testable criteria, independent per-file + cross-file review, pass prior findings on rerun.",
     "shortcut": "Lab match: repos/claude-architect-labs/pr-reviewer"},
    {"id": "fc_36", "week": 3, "days": [13, 14, 19, 28], "domain": "d4", "category": "scenario",
     "front": "SCENARIO 6: Structured Data Extraction (Primary Domains & Traps)",
     "back": "Domains: D4, D5. Expect: nullable + 'unclear' + 'other'+detail schemas, schema-enforced extraction, 3-input validation-retry loop (execution vs info gap), Batch API (50% off, <=24h, custom_id), stratified sampling.",
     "shortcut": "Lab match: repos/claude-architect-labs/invoice-extractor"},
]


def main() -> None:
    quiz_data = build_quiz_data()
    easy_lessons, easy_docs = parse_easy_lessons()
    docs = build_docs(easy_docs)
    payload = {
        "days": DAYS,
        "labs": LABS,
        "checklist": CHECKLIST,
        "quiz": quiz_data,
        "docs": docs,
        "easyLessons": easy_lessons,
        "flashcards": FLASHCARDS,
    }
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    tpl = (Path(__file__).resolve().parent / "studio_template.html").read_text(encoding="utf-8")
    assert "__PAYLOAD_JSON__" in tpl, "Missing __PAYLOAD_JSON__ in studio_template.html"
    html = tpl.replace("__PAYLOAD_JSON__", payload_json)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes) with {len(docs)} docs, {len(quiz_data['questions'])} Qs, {len(FLASHCARDS)} flashcards")


if __name__ == "__main__":
    main()
