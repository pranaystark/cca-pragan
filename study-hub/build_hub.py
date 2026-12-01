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
    }
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CCA-F (CCAR-F) 30-Day Study Hub — Pass by Dec 30</title>
  <style>
    :root {{
      --bg: #0b0f17;
      --bg-elev: #121826;
      --bg-card: #161e2e;
      --bg-soft: #1d273b;
      --border: #26324a;
      --text: #e6edf7;
      --text-muted: #98a6c0;
      --accent: #d97757;
      --accent-soft: rgba(217, 119, 87, 0.16);
      --blue: #60a5fa;
      --green: #34d399;
      --yellow: #fbbf24;
      --red: #f87171;
      --purple: #a78bfa;
      --shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
      --radius: 12px;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    }}
    [data-theme="light"] {{
      --bg: #f6f7fb;
      --bg-elev: #ffffff;
      --bg-card: #ffffff;
      --bg-soft: #eef1f7;
      --border: #dce2ee;
      --text: #151c2c;
      --text-muted: #56637a;
      --accent: #c45b38;
      --accent-soft: rgba(196, 91, 56, 0.12);
      --blue: #2563eb;
      --green: #059669;
      --yellow: #d97706;
      --red: #dc2626;
      --purple: #7c3aed;
      --shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: var(--sans);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--blue); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    code, pre {{ font-family: var(--mono); }}
    pre {{
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 14px;
      overflow-x: auto;
      font-size: 0.85rem;
      line-height: 1.45;
      margin: 10px 0;
    }}
    code {{
      background: var(--bg-soft);
      padding: 2px 6px;
      border-radius: 5px;
      font-size: 0.86em;
    }}
    pre code {{ background: transparent; padding: 0; }}

    .topbar {{
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(11, 15, 23, 0.92);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
    }}
    [data-theme="light"] .topbar {{ background: rgba(255, 255, 255, 0.92); }}
    .container {{ max-width: 1180px; margin: 0 auto; padding: 0 18px; }}

    .header-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 0 10px;
    }}
    .brand {{ display: flex; align-items: center; gap: 12px; }}
    .brand-badge {{
      background: var(--accent-soft);
      color: var(--accent);
      border: 1px solid var(--accent);
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      letter-spacing: 0.03em;
    }}
    .brand h1 {{ margin: 0; font-size: 1.15rem; font-weight: 700; }}
    .brand p {{ margin: 0; font-size: 0.82rem; color: var(--text-muted); }}

    .actions {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    .btn {{
      background: var(--bg-soft);
      color: var(--text);
      border: 1px solid var(--border);
      padding: 7px 12px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 0.84rem;
      font-weight: 600;
      transition: border-color 0.15s, background 0.15s;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .btn:hover {{ border-color: var(--accent); text-decoration: none; }}
    .btn-sm {{ padding: 5px 10px; font-size: 0.79rem; border-radius: 7px; }}
    .btn-primary {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}
    .btn-primary:hover {{ opacity: 0.92; }}
    .btn-doc {{
      background: rgba(96, 165, 250, 0.13);
      color: var(--blue);
      border-color: rgba(96, 165, 250, 0.4);
    }}
    .btn-doc:hover {{ border-color: var(--blue); background: rgba(96, 165, 250, 0.22); }}
    .btn-easy {{
      background: rgba(52, 211, 153, 0.14);
      color: var(--green);
      border-color: rgba(52, 211, 153, 0.45);
    }}
    .btn-easy:hover {{ border-color: var(--green); background: rgba(52, 211, 153, 0.24); }}
    details.easy-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      margin-bottom: 12px;
      box-shadow: var(--shadow);
      overflow: hidden;
    }}
    details.easy-card.done {{ border-color: rgba(52, 211, 153, 0.5); }}
    details.easy-card > summary {{
      list-style: none;
      cursor: pointer;
      padding: 14px 18px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      background: var(--bg-elev);
    }}
    details.easy-card > summary::-webkit-details-marker {{ display: none; }}
    .easy-body {{ padding: 16px 22px 22px; border-top: 1px solid var(--border); }}

    .doc-btn-row {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }}

    .stats-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 10px;
      padding: 8px 0 12px;
    }}
    .stat-box {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 12px;
    }}
    .stat-label {{ font-size: 0.75rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .stat-val {{ font-size: 1.05rem; font-weight: 700; margin-top: 2px; }}
    .progress-track {{
      height: 5px;
      background: var(--bg-soft);
      border-radius: 99px;
      overflow: hidden;
      margin-top: 6px;
    }}
    .progress-fill {{ height: 100%; background: var(--accent); transition: width 0.25s; }}

    .tabs {{ display: flex; gap: 6px; overflow-x: auto; padding-bottom: 10px; }}
    .tab-btn {{
      background: transparent;
      color: var(--text-muted);
      border: 1px solid transparent;
      padding: 7px 13px;
      border-radius: 8px;
      cursor: pointer;
      font-weight: 600;
      font-size: 0.88rem;
      white-space: nowrap;
    }}
    .tab-btn:hover {{ color: var(--text); background: var(--bg-soft); }}
    .tab-btn.active {{
      color: var(--accent);
      background: var(--accent-soft);
      border-color: rgba(217, 119, 87, 0.4);
    }}

    main {{ padding: 22px 0 60px; }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}

    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 16px;
    }}
    .pill-group {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .pill {{
      background: var(--bg-card);
      color: var(--text-muted);
      border: 1px solid var(--border);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .pill.active {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}

    .day-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      margin-bottom: 14px;
      box-shadow: var(--shadow);
    }}
    .day-card.done {{ border-color: rgba(52, 211, 153, 0.5); }}
    .day-card.today {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
    .day-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 12px;
    }}
    .day-title-wrap {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }}
    .day-num {{
      background: var(--bg-soft);
      border: 1px solid var(--border);
      padding: 3px 10px;
      border-radius: 7px;
      font-weight: 700;
      font-size: 0.84rem;
    }}
    .domain-tag {{
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 700;
      border: 1px solid var(--border);
      background: var(--bg-soft);
    }}
    .tag-d1 {{ color: #60a5fa; border-color: rgba(96,165,250,0.4); }}
    .tag-d2 {{ color: #34d399; border-color: rgba(52,211,153,0.4); }}
    .tag-d3 {{ color: #fbbf24; border-color: rgba(251,191,36,0.4); }}
    .tag-d4 {{ color: #a78bfa; border-color: rgba(167,139,250,0.4); }}
    .tag-d5 {{ color: #f472b6; border-color: rgba(244,114,182,0.4); }}
    .tag-core {{ color: var(--accent); border-color: rgba(217,119,87,0.4); }}
    .tag-mock {{ color: #f87171; border-color: rgba(248,113,113,0.4); }}

    .day-title {{ font-size: 1.04rem; font-weight: 700; margin: 0; }}
    .blocks-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 10px;
    }}
    .block {{
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 11px 12px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      justify-content: space-between;
    }}
    .block-check {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 700;
      font-size: 0.84rem;
      cursor: pointer;
    }}
    .block-check input {{ width: 16px; height: 16px; accent-color: var(--accent); cursor: pointer; }}
    .block-time {{ color: var(--accent); font-family: var(--mono); font-size: 0.76rem; }}
    .block-body {{ font-size: 0.87rem; color: var(--text-muted); }}
    .note-box {{
      width: 100%;
      min-height: 70px;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-family: var(--sans);
      font-size: 0.84rem;
      resize: vertical;
    }}

    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px;
      box-shadow: var(--shadow);
      margin-bottom: 16px;
    }}
    .card h2, .card h3 {{ margin-top: 0; }}

    table {{ width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 0.88rem; }}
    th, td {{ border-bottom: 1px solid var(--border); padding: 9px 10px; text-align: left; vertical-align: top; }}
    th {{ color: var(--text-muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }}

    .callout {{
      background: var(--accent-soft);
      border-left: 4px solid var(--accent);
      padding: 14px 16px;
      border-radius: 8px;
      margin-bottom: 16px;
    }}

    .quiz-meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
    }}
    .q-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px;
      margin-bottom: 16px;
    }}
    .q-scenario {{
      background: var(--bg-soft);
      border-left: 3px solid var(--blue);
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 0.86rem;
      color: var(--text-muted);
      margin-bottom: 12px;
    }}
    .opt-btn {{
      display: flex;
      align-items: flex-start;
      gap: 10px;
      width: 100%;
      text-align: left;
      background: var(--bg-elev);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 10px 12px;
      margin-bottom: 8px;
      cursor: pointer;
      font-size: 0.9rem;
    }}
    .opt-btn:hover {{ border-color: var(--blue); }}
    .opt-btn.selected {{ border-color: var(--accent); background: var(--accent-soft); }}
    .opt-btn.correct {{ border-color: var(--green); background: rgba(52, 211, 153, 0.14); }}
    .opt-btn.wrong {{ border-color: var(--red); background: rgba(248, 113, 113, 0.14); }}
    .exp-box {{
      margin-top: 10px;
      padding: 12px;
      border-radius: 8px;
      background: var(--bg-soft);
      border: 1px solid var(--border);
      font-size: 0.88rem;
    }}
    .mastery-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }}
    .mastery-cell {{
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 10px 12px;
    }}
    .q-dots {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin: 10px 0 14px;
    }}
    .q-dot {{
      width: 28px;
      height: 28px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-elev);
      color: var(--text-muted);
      font-size: 0.78rem;
      font-weight: 700;
      cursor: pointer;
    }}
    .q-dot.current {{ border-color: var(--accent); color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
    .q-dot.answered {{ border-color: var(--blue); color: var(--blue); }}
    .q-dot.right {{ border-color: var(--green); background: rgba(52,211,153,0.16); color: var(--green); }}
    .q-dot.wrong {{ border-color: var(--red); background: rgba(248,113,113,0.16); color: var(--red); }}
    .hint-box {{
      margin: 10px 0;
      padding: 10px 12px;
      border-radius: 8px;
      background: rgba(251, 191, 36, 0.1);
      border: 1px solid rgba(251, 191, 36, 0.35);
      font-size: 0.86rem;
    }}

    .check-row {{
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      cursor: pointer;
    }}
    .check-row:last-child {{ border-bottom: none; }}
    .check-row input {{ margin-top: 4px; width: 17px; height: 17px; accent-color: var(--green); }}
    .check-row.checked span {{ text-decoration: line-through; color: var(--text-muted); }}

    /* Reader Modal */
    .modal-backdrop {{
      position: fixed;
      inset: 0;
      background: rgba(5, 8, 14, 0.78);
      backdrop-filter: blur(4px);
      z-index: 100;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 18px;
    }}
    .modal-box {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 14px;
      width: 100%;
      max-width: 940px;
      max-height: 90vh;
      display: flex;
      flex-direction: column;
      box-shadow: 0 24px 64px rgba(0, 0, 0, 0.55);
      overflow: hidden;
    }}
    .modal-head {{
      padding: 14px 18px;
      border-bottom: 1px solid var(--border);
      background: var(--bg-elev);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }}
    .modal-body {{
      padding: 20px 24px 36px;
      overflow-y: auto;
    }}
    .reader-content h1, .reader-content h2 {{
      border-bottom: 1px solid var(--border);
      padding-bottom: 6px;
      margin-top: 24px;
    }}
    .reader-content h1:first-child, .reader-content h2:first-child {{ margin-top: 0; }}
    .reader-content blockquote {{
      margin: 12px 0;
      padding: 10px 14px;
      border-left: 3px solid var(--accent);
      background: var(--bg-soft);
      border-radius: 6px;
    }}
    .reader-content ul, .reader-content ol {{ padding-left: 22px; }}
    .reader-content li {{ margin-bottom: 4px; }}
    .reader-content hr {{ border: 0; border-top: 1px solid var(--border); margin: 22px 0; }}

    .hidden {{ display: none !important; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="container">
      <div class="header-row">
        <div class="brand">
          <span class="brand-badge">CCA-F / CCAR-F</span>
          <div>
            <h1>Claude Certified Architect — 30-Day Study Hub</h1>
            <p>2 Hours / Day &middot; Built-In Study Material + Labs + Quiz &middot; Target: 850+ by Dec 30</p>
          </div>
        </div>
        <div class="actions">
          <button class="btn btn-primary" id="openLibraryBtn" type="button">Study Library (Reader)</button>
          <button class="btn" id="themeBtn" type="button">Light / Dark</button>
          <button class="btn" id="exportBtn" type="button">Export Progress</button>
          <label class="btn" style="display:inline-flex;align-items:center;">
            Import Progress
            <input id="importInput" type="file" accept="application/json" class="hidden" />
          </label>
        </div>
      </div>

      <div class="stats-strip">
        <div class="stat-box">
          <div class="stat-label">Exam Countdown</div>
          <div class="stat-val" id="countdownVal">-- days left</div>
          <div style="font-size:0.76rem;color:var(--text-muted);">Exam Date: Dec 30, 2026</div>
        </div>
        <div class="stat-box">
          <div class="stat-label">Days Completed</div>
          <div class="stat-val" id="daysDoneVal">0 / 30</div>
          <div class="progress-track"><div class="progress-fill" id="daysBar" style="width:0%"></div></div>
        </div>
        <div class="stat-box">
          <div class="stat-label">Easy Lessons (10th-Grade)</div>
          <div class="stat-val" id="easyDoneVal">0 / 20</div>
          <div class="progress-track"><div class="progress-fill" id="easyBar" style="width:0%;background:var(--green);"></div></div>
        </div>
        <div class="stat-box">
          <div class="stat-label">Hands-On Labs</div>
          <div class="stat-val" id="labsDoneVal">0 / 6</div>
          <div class="progress-track"><div class="progress-fill" id="labsBar" style="width:0%"></div></div>
        </div>
        <div class="stat-box">
          <div class="stat-label">Pre-Exam Checklist</div>
          <div class="stat-val" id="checkDoneVal">0 / 26</div>
          <div class="progress-track"><div class="progress-fill" id="checkBar" style="width:0%"></div></div>
        </div>
        <div class="stat-box">
          <div class="stat-label">Best Mock Score</div>
          <div class="stat-val" id="bestScoreVal">Not taken</div>
          <div style="font-size:0.76rem;color:var(--text-muted);">Target: &ge; 80% (Safe pass)</div>
        </div>
      </div>

      <nav class="tabs" id="navTabs">
        <button class="tab-btn active" data-tab="tab-days">Day-by-Day (2h/day)</button>
        <button class="tab-btn" data-tab="tab-easy">Easy Lessons (20)</button>
        <button class="tab-btn" data-tab="tab-labs">Hands-On Labs (6)</button>
        <button class="tab-btn" data-tab="tab-cheat">Cheat Sheet &amp; Traps</button>
        <button class="tab-btn" data-tab="tab-quiz">Exam Trainer (140 Qs)</button>
        <button class="tab-btn" data-tab="tab-check">Checklist (26)</button>
        <button class="tab-btn" data-tab="tab-resources">Resources &amp; Repos</button>
      </nav>
    </div>
  </header>

  <main class="container">
    <!-- TAB 1: DAY BY DAY -->
    <section id="tab-days" class="tab-panel active">
      <div class="callout">
        <strong>How to Study Right Here:</strong> Click the blue <strong>Read ...</strong> buttons inside any day to open the exact study chapter, lab instructions, or code right inside this page — no searching folders required!
      </div>
      <div class="toolbar">
        <div class="pill-group" id="weekFilters">
          <button class="pill active" data-week="all">All 30 Days</button>
          <button class="pill" data-week="1">Week 1: Core &amp; D1-D2</button>
          <button class="pill" data-week="2">Week 2: D3-D4</button>
          <button class="pill" data-week="3">Week 3: D5 &amp; 6 Scenarios</button>
          <button class="pill" data-week="4">Week 4: Mocks &amp; Polish</button>
        </div>
        <button class="btn btn-primary" id="jumpTodayBtn" type="button">Jump to Today / Next Incomplete</button>
      </div>
      <div id="daysContainer"></div>
    </section>

    <!-- TAB 1B: EASY LESSONS (20) -->
    <section id="tab-easy" class="tab-panel">
      <div class="callout">
        <strong>10th-Grade Plain-English Mastery (All 20 Exam Topics):</strong> Every topic is broken into <em>Summary &rarr; Core Difference &rarr; Real-World Analogy &rarr; Practice Table &rarr; Exam Shortcut</em>. Master these 20 lessons and no stone is left unturned.
      </div>
      <div class="toolbar">
        <div class="pill-group" id="easyFilters">
          <button class="pill active" data-edomain="all">All 20 Lessons</button>
          <button class="pill" data-edomain="core">Core (2)</button>
          <button class="pill" data-edomain="d1">D1 · 27% (4)</button>
          <button class="pill" data-edomain="d2">D2 · 18% (4)</button>
          <button class="pill" data-edomain="d3">D3 · 20% (4)</button>
          <button class="pill" data-edomain="d4">D4 · 20% (3)</button>
          <button class="pill" data-edomain="d5">D5 · 15% (3)</button>
        </div>
        <div style="display:flex;gap:8px;">
          <button class="btn btn-sm" id="expandAllEasyBtn" type="button">Expand All</button>
          <button class="btn btn-sm" id="collapseAllEasyBtn" type="button">Collapse All</button>
        </div>
      </div>
      <div id="easyContainer"></div>
    </section>

    <!-- TAB 2: LABS -->
    <section id="tab-labs" class="tab-panel">
      <div class="callout">
        <strong>Zero-API-Cost Hands-On Labs:</strong> Labs A&ndash;E in <code>repos/claude-architect-labs/</code> run with your normal Claude subscription + <code>uv</code> + Python 3.11+. Click <strong>Read README / Exercises</strong> on any card to study it right here.
      </div>
      <div class="grid-2" id="labsContainer"></div>
    </section>

    <!-- TAB 3: CHEAT SHEET -->
    <section id="tab-cheat" class="tab-panel">
      <div class="callout">
        <strong>The Golden Rule:</strong> Programmatic enforcement ALWAYS beats prompt-based guidance. Prompts are probabilistic; hooks, programmatic gates, schemas, validation loops, and hard token stops are deterministic.
      </div>

      <div class="grid-2">
        <div class="card">
          <h2>5 Mental Models for Every Question</h2>
          <ol>
            <li><strong>Determinism Test:</strong> Can it fail silently? Use programmatic enforcement (hook/gate/schema).</li>
            <li><strong>Isolation Principle:</strong> Does this subagent need full history? Pass minimum necessary context explicitly.</li>
            <li><strong>Recovery Question:</strong> If it fails at 3 AM, can it recover? Use structured errors, partials, manifests, idempotency.</li>
            <li><strong>Attention Budget:</strong> Is key info buried mid-context? Put critical facts up front; split into focused passes.</li>
            <li><strong>Calibration Check:</strong> Does it trust Claude's self-reported confidence? Replace with external validation &amp; rules.</li>
          </ol>
        </div>

        <div class="card">
          <h2>Exam Blueprint &amp; Pacing</h2>
          <table>
            <tr><th>Domain</th><th>Weight</th><th>~Qs</th></tr>
            <tr><td>1. Agentic Architecture &amp; Orchestration</td><td>27%</td><td>~16</td></tr>
            <tr><td>2. Tool Design &amp; MCP Integration</td><td>18%</td><td>~11</td></tr>
            <tr><td>3. Claude Code Configuration &amp; Workflows</td><td>20%</td><td>~12</td></tr>
            <tr><td>4. Prompt Engineering &amp; Structured Output</td><td>20%</td><td>~12</td></tr>
            <tr><td>5. Context Management &amp; Reliability</td><td>15%</td><td>~9</td></tr>
          </table>
          <p style="font-size:0.86rem;color:var(--text-muted);margin-top:10px;">
            <strong>120 min / 60 Qs</strong> (4 of 6 scenarios picked at random) &rarr; ~25 min per scenario + 15 min review flagged items. Change answers only on definite errors.
          </p>
        </div>
      </div>

      <div class="card">
        <h2>The 6 Production Scenarios</h2>
        <table>
          <tr><th>Scenario</th><th>Primary Domains</th><th>What It Tests</th></tr>
          <tr><td><strong>1. Customer Support Resolution Agent</strong></td><td>D1, D2, D5</td><td>Escalation (ambiguity YES, sentiment/confidence NO), programmatic gates before refunds, structured tool errors &amp; handoffs</td></tr>
          <tr><td><strong>2. Code Generation with Claude Code</strong></td><td>D3, D5</td><td><code>CLAUDE.md</code> hierarchy, path-scoped rules, Skills (<code>context: fork</code>), Plan Mode vs direct execution, <code>--resume</code> &amp; <code>fork_session</code></td></tr>
          <tr><td><strong>3. Multi-Agent Research System</strong></td><td>D1, D2, D5</td><td>Hub-and-spoke rules, explicit context passing, parallel spawns, partial-failure handling, provenance &amp; conflicting sources</td></tr>
          <tr><td><strong>4. Developer Productivity with Claude</strong></td><td>D2, D3, D1</td><td>Built-in tools (Grep/Glob/Read/Edit), incremental investigation, <code>.mcp.json</code> &amp; <code>${{ENV_VAR}}</code>, 4&ndash;5 scoped tools</td></tr>
          <tr><td><strong>5. Claude Code for CI/CD</strong></td><td>D3, D4</td><td><code>-p</code>, <code>--output-format json</code>, <code>--tools</code> vs <code>--allowedTools</code>, hooks, explicit criteria, independent review sessions</td></tr>
          <tr><td><strong>6. Structured Data Extraction</strong></td><td>D4, D5</td><td>Nullable / <code>unclear</code> / <code>other</code> schemas, schema-enforced <code>tool_use</code>/outputs, validation-retry loops, Batch API, stratified sampling</td></tr>
        </table>
      </div>

      <div class="card">
        <h2>The 7 Exam Anti-Patterns (Instant Elimination)</h2>
        <table>
          <tr><th>Trap / Anti-Pattern</th><th>Why It Fails</th><th>Correct Architectural Fix</th></tr>
          <tr><td>Few-shot examples for tool ordering</td><td>Ordering is compliance; few-shot is probabilistic</td><td>Hooks, programmatic gates, orchestration</td></tr>
          <tr><td>Self-reported confidence for escalation</td><td>Model confidence is poorly calibrated</td><td>Deterministic rules (ambiguity, threshold, irreversibility)</td></tr>
          <tr><td>Batch API for user-facing blocking flows</td><td>No SLA, takes up to 24 hours</td><td>Real-time API with streaming</td></tr>
          <tr><td>&ldquo;Increase context window&rdquo; for attention issues</td><td>Lost-in-the-middle still degrades middle recall</td><td>Key facts at top, scratchpads, subagent offloading</td></tr>
          <tr><td>Returning <code>[]</code> silently on permission/API failure</td><td>Masks failure as valid empty result; forecloses recovery</td><td>Structured error with <code>isRetryable</code>, error type &amp; partials</td></tr>
          <tr><td>Loading 18+ tools on one agent</td><td>Tool selection accuracy degrades sharply</td><td>4&ndash;5 scoped tools per subagent</td></tr>
          <tr><td>System prompt &ldquo;always respond in JSON&rdquo;</td><td>Probabilistic; syntax errors still occur</td><td>Schema enforcement (structured outputs / tool schema) + validation</td></tr>
        </table>
      </div>

      <div class="card">
        <h2>13 Critical Distinctions</h2>
        <table>
          <tr><th>Option A</th><th>Option B</th><th>Exam Distinction</th></tr>
          <tr><td><code>stop_reason: end_turn</code></td><td><code>stop_reason: tool_use</code></td><td>Task complete vs execute tool &amp; continue loop</td></tr>
          <tr><td><code>tool_choice: any</code></td><td><code>tool_choice: auto</code></td><td>Must call some tool vs may answer in text</td></tr>
          <tr><td><code>~/.claude/CLAUDE.md</code></td><td><code>.claude/CLAUDE.md</code></td><td>Personal (not shared) vs Team (version controlled)</td></tr>
          <tr><td><code>context: fork</code></td><td>Default skill context</td><td>Isolated subagent vs pollutes main conversation</td></tr>
          <tr><td>Syntax errors</td><td>Semantic errors</td><td>Schemas fix syntax; evaluation/review catches semantics</td></tr>
          <tr><td><code>isRetryable: true</code></td><td><code>isRetryable: false</code></td><td>Transient (timeout/429) vs validation/permission/logic</td></tr>
          <tr><td>Batch API</td><td>Real-time API</td><td>50% cheaper, &le;24h, no SLA, no tool loops vs interactive</td></tr>
          <tr><td>Plan Mode</td><td>Direct execution</td><td>Multi-file/architectural vs single-file/clear cause</td></tr>
          <tr><td>Hooks</td><td><code>CLAUDE.md</code> instructions</td><td>Deterministic enforcement vs probabilistic guidance</td></tr>
          <tr><td>Stratified sampling</td><td>Random sampling</td><td>Exposes per-type/field failures vs masks behind average</td></tr>
          <tr><td><code>--resume</code></td><td><code>fork_session</code></td><td>Continue same session vs independent branch</td></tr>
          <tr><td>Access failure (403)</td><td>Valid empty result (<code>[]</code>)</td><td>Different recovery actions; never collapse them</td></tr>
          <tr><td>Token hard stop (100%)</td><td>Token soft warning (~80%)</td><td>Programmatic break vs wrap-up instruction</td></tr>
        </table>
      </div>
    </section>

    <!-- TAB 4: INTUITIVE EXAM TRAINER -->
    <section id="tab-quiz" class="tab-panel">
      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
          <div>
            <h2 style="margin:0;font-size:1.08rem;">Domain Mastery &amp; Exam Readiness (140 Scenario Questions)</h2>
            <p style="margin:2px 0 0;font-size:0.84rem;color:var(--text-muted);">30 Preporato + 50 Ujjwal + 60 Paullarionov Scenario Qs &middot; Passing Bar: 72% &middot; Safe Goal: 85%+</p>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <span id="masteredCountBadge" class="brand-badge">0 / 140 Mastered</span>
            <button class="btn btn-sm" id="toggleListViewBtn" type="button">Switch to List View</button>
          </div>
        </div>
        <div id="masteryGrid" class="mastery-grid"></div>

        <div class="quiz-meta" style="margin-top:8px;margin-bottom:0;">
          <div class="pill-group" id="quickLaunchGroup">
            <button class="pill active" data-preset="baseline5" type="button">5-Q Baseline (1/Domain)</button>
            <button class="pill" data-preset="weakest" type="button">Train Weakest Domain</button>
            <button class="pill" data-preset="missed" type="button">Retry Missed (<span id="missedBadgeCount">0</span>)</button>
            <button class="pill" data-preset="mock30" type="button">30-Q Timed Mock (60m)</button>
            <button class="pill" data-preset="mock60" type="button">60-Q Weighted Exam (120m)</button>
            <button class="pill" data-preset="paul60" type="button">60-Q Paullarionov Exam (120m)</button>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <select id="domainFilter" class="btn btn-sm">
              <option value="all">Custom: All 140 Qs</option>
              <option value="d1">D1: Agentic Architecture</option>
              <option value="d2">D2: Tool Design &amp; MCP</option>
              <option value="d3">D3: Claude Code Config</option>
              <option value="d4">D4: Prompt Eng &amp; Output</option>
              <option value="d5">D5: Context &amp; Reliability</option>
              <option value="missed">Missed Questions Only</option>
            </select>
            <select id="scenarioFilter" class="btn btn-sm">
              <option value="all">All Formats</option>
              <option value="support">Scenario: Retail Support</option>
              <option value="audit">Scenario: Nightly Audit</option>
              <option value="none">Standalone Questions</option>
            </select>
            <span id="timerDisplay" class="brand-badge hidden">60:00</span>
            <button class="btn btn-sm btn-primary hidden" id="submitMockBtn" type="button">Submit Timed Exam</button>
            <button class="btn btn-sm" id="resetQuizBtn" type="button">Reset Session</button>
          </div>
        </div>
      </div>
      <div id="mockSummary" class="callout hidden"></div>
      <div id="quizContainer"></div>
    </section>

    <!-- TAB 5: CHECKLIST -->
    <section id="tab-check" class="tab-panel">
      <div class="card">
        <h2>26-Item Pre-Exam Readiness Checklist</h2>
        <p style="color:var(--text-muted);font-size:0.9rem;">From <code>cca-f/guide.md</code>. You are ready to sit the exam when every item below is honestly checked.</p>
        <div id="checklistContainer"></div>
      </div>
    </section>

    <!-- TAB 6: RESOURCES & REPOS -->
    <section id="tab-resources" class="tab-panel">
      <div class="grid-2">
        <div class="card">
          <h2>Cloned Local Repositories (All Ready)</h2>
          <table>
            <tr><th>Repo Folder</th><th>Best Used For</th></tr>
            <tr><td><code>claude-certification-guide/cca-f/</code></td><td>Primary 10,100-word textbook (<code>guide.md</code>), 30 practice Qs, PDF &amp; EPUB in <code>downloads/</code></td></tr>
            <tr><td><code>repos/claude-architect-labs/</code></td><td>5 subscription-friendly hands-on labs (<code>refund-desk</code>, <code>research-crew</code>, <code>team-repo</code>, <code>pr-reviewer</code>, <code>invoice-extractor</code>) + <code>GLOSSARY.md</code></td></tr>
            <tr><td><code>repos/claude-architect-foundations-study-guide/</code></td><td>Domain-by-domain Markdown notes (<code>Domain_1..5_*.md</code>), 4-week plan, <code>src/agentic_loop.py</code></td></tr>
            <tr><td><code>repos/claude-architect-exam-guide/</code></td><td>Second perspective architectural study guide (<code>exam-preparation-guide.md</code>)</td></tr>
            <tr><td><code>repos/paullarionov-claude-certified-architect/</code></td><td>Community study guide (<code>guide_en.md</code>), <code>practical_test_en.html</code>, Anki deck (<code>anki/practical_test_en.apkg</code>)</td></tr>
          </table>
        </div>

        <div class="card">
          <h2>Official Anthropic &amp; Video Courses</h2>
          <ul>
            <li><a href="https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification" target="_blank" rel="noreferrer">Anthropic Partner Academy: CCA-F Exam Guide &amp; Registration</a> (requires company email in Partner Network)</li>
            <li><a href="https://www.youtube.com/watch?v=-shVeIyObJ0" target="_blank" rel="noreferrer">YouTube: Claude Certified Architect &ndash; Foundations Full Course (Saurav GenAI)</a> &mdash; pairs directly with <code>repos/claude-architect-labs/</code></li>
            <li>Search YouTube: <code>&quot;CCA-F Practice Questions &amp; Explanations&quot;</code> for distractor walkthroughs</li>
            <li>Anthropic Academy (Free):
              <ul>
                <li><a href="https://anthropic.skilljar.com/claude-with-the-anthropic-api" target="_blank" rel="noreferrer">Building with the Claude API</a></li>
                <li><a href="https://anthropic.skilljar.com/introduction-to-subagents" target="_blank" rel="noreferrer">Introduction to Subagents</a></li>
                <li><a href="https://anthropic.skilljar.com/introduction-to-model-context-protocol" target="_blank" rel="noreferrer">Introduction to MCP</a> &amp; <a href="https://anthropic.skilljar.com/model-context-protocol-advanced-topics" target="_blank" rel="noreferrer">MCP Advanced</a></li>
                <li><a href="https://anthropic.skilljar.com/claude-code-101" target="_blank" rel="noreferrer">Claude Code 101</a>, <a href="https://anthropic.skilljar.com/claude-code-in-action" target="_blank" rel="noreferrer">Claude Code in Action</a>, <a href="https://anthropic.skilljar.com/introduction-to-agent-skills" target="_blank" rel="noreferrer">Agent Skills</a></li>
              </ul>
            </li>
            <li>Websites &amp; Mocks:
              <ul>
                <li><a href="https://preporato.com/blog/claude-certified-architect-cheat-sheet-2026" target="_blank" rel="noreferrer">Preporato CCA-F Cheat Sheet</a> &amp; <a href="https://preporato.com/certificates/claude-certified-architect" target="_blank" rel="noreferrer">6 Full-Length Timed Practice Tests</a></li>
                <li>Search: <code>amitgambhir claude certified architect</code> (collapsible cheat sheets + 17 traps)</li>
              </ul>
            </li>
          </ul>
        </div>
      </div>
    </section>
  </main>

  <!-- BUILT-IN READER MODAL -->
  <div id="readerModal" class="modal-backdrop hidden" role="dialog" aria-modal="true">
    <div class="modal-box">
      <div class="modal-head">
        <div style="display:flex;flex-direction:column;gap:2px;min-width:220px;flex:1;">
          <strong id="readerTitle" style="font-size:1rem;">Study Document</strong>
          <code id="readerSource" style="font-size:0.76rem;width:fit-content;"></code>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <select id="readerPicker" class="btn btn-sm"></select>
          <button id="closeReaderBtn" class="btn btn-sm btn-primary" type="button">Close (Esc)</button>
        </div>
      </div>
      <div class="modal-body">
        <div id="readerContent" class="reader-content"></div>
      </div>
    </div>
  </div>

  <script>
    const DATA = {payload_json};
    const STORAGE_KEY = "ccaf_study_hub_v1";

    function defaultState() {{
      return {{
        theme: "dark",
        dayTasks: {{}},
        dayNotes: {{}},
        easyDone: {{}},
        labsDone: {{}},
        checklist: {{}},
        quizAnswers: {{}},
        quizChecked: {{}},
        missedIds: {{}},
        masteredIds: {{}},
        qStats: {{}},
        bestScore: null,
        mockHistory: []
      }};
    }}

    function loadState() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return defaultState();
        return Object.assign(defaultState(), JSON.parse(raw));
      }} catch (e) {{
        return defaultState();
      }}
    }}

    let state = loadState();
    function saveState() {{
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      updateStats();
    }}

    // Theme
    document.documentElement.setAttribute("data-theme", state.theme || "dark");
    document.getElementById("themeBtn").addEventListener("click", () => {{
      state.theme = state.theme === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", state.theme);
      saveState();
    }});

    // Export / Import
    document.getElementById("exportBtn").addEventListener("click", () => {{
      const blob = new Blob([JSON.stringify(state, null, 2)], {{ type: "application/json" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "ccaf-study-progress.json";
      a.click();
    }});
    document.getElementById("importInput").addEventListener("change", (ev) => {{
      const file = ev.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {{
        try {{
          state = Object.assign(defaultState(), JSON.parse(reader.result));
          saveState();
          renderAll();
        }} catch (err) {{
          alert("Invalid JSON progress file.");
        }}
      }};
      reader.readAsText(file);
    }});

    function switchTab(tabId) {{
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabId));
      document.querySelectorAll(".tab-panel").forEach(p => p.classList.toggle("active", p.id === tabId));
      window.scrollTo({{ top: 0, behavior: "smooth" }});
    }}

    document.getElementById("navTabs").addEventListener("click", (e) => {{
      const btn = e.target.closest(".tab-btn");
      if (!btn) return;
      switchTab(btn.dataset.tab);
    }});

    function escapeHtml(s) {{
      return String(s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    // Built-in Reader Modal
    const readerModal = document.getElementById("readerModal");
    const readerPicker = document.getElementById("readerPicker");
    readerPicker.innerHTML = Object.entries(DATA.docs).map(([id, doc]) =>
      `<option value="${{escapeHtml(id)}}">${{escapeHtml(doc.title)}}</option>`
    ).join("");

    function openReader(docId) {{
      const doc = DATA.docs[docId] || DATA.docs["guide_day1"];
      if (!doc) return;
      document.getElementById("readerTitle").textContent = doc.title;
      document.getElementById("readerSource").textContent = doc.source;
      document.getElementById("readerContent").innerHTML = doc.html;
      readerPicker.value = docId in DATA.docs ? docId : "guide_day1";
      readerModal.classList.remove("hidden");
      readerModal.querySelector(".modal-body").scrollTop = 0;
    }}

    function closeReader() {{
      readerModal.classList.add("hidden");
    }}

    document.getElementById("openLibraryBtn").addEventListener("click", () => openReader("guide_day1"));
    document.getElementById("closeReaderBtn").addEventListener("click", closeReader);
    readerPicker.addEventListener("change", () => openReader(readerPicker.value));
    readerModal.addEventListener("click", (e) => {{
      if (e.target === readerModal) closeReader();
    }});
    document.addEventListener("keydown", (e) => {{
      if (e.key === "Escape" && !readerModal.classList.contains("hidden")) closeReader();
    }});

    function isDayComplete(dayNum) {{
      return ["study", "lab", "drill"].every(k => !!state.dayTasks[`d${{dayNum}}_${{k}}`]);
    }}

    function updateStats() {{
      const examDate = new Date("2026-12-30T09:00:00");
      const now = new Date();
      const diffDays = Math.max(0, Math.ceil((examDate - now) / (1000 * 60 * 60 * 24)));
      document.getElementById("countdownVal").textContent = diffDays === 0 ? "EXAM DAY!" : `${{diffDays}} days left`;

      const daysDone = DATA.days.filter(d => isDayComplete(d.day)).length;
      document.getElementById("daysDoneVal").textContent = `${{daysDone}} / ${{DATA.days.length}}`;
      document.getElementById("daysBar").style.width = `${{(daysDone / DATA.days.length) * 100}}%`;

      const easyDone = DATA.easyLessons.filter(l => !!state.easyDone[l.id]).length;
      document.getElementById("easyDoneVal").textContent = `${{easyDone}} / ${{DATA.easyLessons.length}}`;
      document.getElementById("easyBar").style.width = `${{(easyDone / DATA.easyLessons.length) * 100}}%`;

      const labsDone = DATA.labs.filter(l => !!state.labsDone[l.id]).length;
      document.getElementById("labsDoneVal").textContent = `${{labsDone}} / ${{DATA.labs.length}}`;
      document.getElementById("labsBar").style.width = `${{(labsDone / DATA.labs.length) * 100}}%`;

      const checksDone = DATA.checklist.filter((_, idx) => !!state.checklist[idx]).length;
      document.getElementById("checkDoneVal").textContent = `${{checksDone}} / ${{DATA.checklist.length}}`;
      document.getElementById("checkBar").style.width = `${{(checksDone / DATA.checklist.length) * 100}}%`;

      document.getElementById("bestScoreVal").textContent = state.bestScore !== null ? `${{state.bestScore}}%` : "Not taken";
    }}

    // TAB 1: Days
    let activeWeek = "all";
    document.getElementById("weekFilters").addEventListener("click", (e) => {{
      const pill = e.target.closest(".pill");
      if (!pill) return;
      activeWeek = pill.dataset.week;
      document.querySelectorAll("#weekFilters .pill").forEach(p => p.classList.remove("active"));
      pill.classList.add("active");
      renderDays();
    }});

    document.getElementById("jumpTodayBtn").addEventListener("click", () => {{
      activeWeek = "all";
      document.querySelectorAll("#weekFilters .pill").forEach(p => p.classList.toggle("active", p.dataset.week === "all"));
      renderDays();
      const next = DATA.days.find(d => !isDayComplete(d.day)) || DATA.days[0];
      const el = document.getElementById(`day-card-${{next.day}}`);
      if (el) el.scrollIntoView({{ behavior: "smooth", block: "start" }});
    }});

    function renderDocButtons(docs, links, easyDocs) {{
      const easyBtns = (easyDocs || []).map(x =>
        `<button type="button" class="btn btn-sm btn-easy" data-opendoc="${{escapeHtml(x.id)}}">${{escapeHtml(x.label)}}</button>`
      ).join("");
      const docBtns = (docs || []).map(x =>
        `<button type="button" class="btn btn-sm btn-doc" data-opendoc="${{escapeHtml(x.id)}}">${{escapeHtml(x.label)}}</button>`
      ).join("");
      const linkBtns = (links || []).map(x =>
        `<a class="btn btn-sm" href="${{escapeHtml(x.url)}}" target="_blank" rel="noreferrer">${{escapeHtml(x.label)}} &nearr;</a>`
      ).join("");
      if (!easyBtns && !docBtns && !linkBtns) return "";
      return `<div class="doc-btn-row">${{easyBtns}}${{docBtns}}${{linkBtns}}</div>`;
    }}

    function renderDays() {{
      const todayIso = new Date().toISOString().slice(0, 10);
      const container = document.getElementById("daysContainer");
      const filtered = DATA.days.filter(d => activeWeek === "all" || String(d.week) === activeWeek);
      container.innerHTML = filtered.map(d => {{
        const done = isDayComplete(d.day);
        const isToday = d.date === todayIso;
        const sKey = `d${{d.day}}_study`, lKey = `d${{d.day}}_lab`, rKey = `d${{d.day}}_drill`;
        const noteVal = state.dayNotes[d.day] || "";
        const qAct = d.quizAction
          ? `<div class="doc-btn-row"><button type="button" class="btn btn-sm btn-primary" data-quizact='${{escapeHtml(JSON.stringify(d.quizAction))}}'>${{escapeHtml(d.quizAction.label)}}</button></div>`
          : "";
        return `
          <article id="day-card-${{d.day}}" class="day-card ${{done ? "done" : ""}} ${{isToday ? "today" : ""}}">
            <div class="day-head">
              <div class="day-title-wrap">
                <span class="day-num">Day ${{d.day}} &middot; ${{escapeHtml(d.label)}}</span>
                <span class="domain-tag tag-${{d.domainId}}">${{escapeHtml(d.domain)}}</span>
                <h3 class="day-title">${{escapeHtml(d.title)}}</h3>
              </div>
              <span style="font-size:0.82rem;font-weight:700;color:${{done ? "var(--green)" : "var(--text-muted)"}}">
                ${{done ? "Completed (2h)" : "In Progress"}}
              </span>
            </div>
            <div class="blocks-grid">
              <div class="block">
                <div>
                  <label class="block-check">
                    <input type="checkbox" data-daytask="${{sKey}}" ${{state.dayTasks[sKey] ? "checked" : ""}} />
                    <span>Study</span>
                    <span class="block-time">0:00&ndash;0:40 (40m)</span>
                  </label>
                  <div class="block-body">${{escapeHtml(d.study)}}</div>
                </div>
                ${{renderDocButtons(d.studyDocs, d.studyLinks, d.easyDocs)}}
              </div>
              <div class="block">
                <div>
                  <label class="block-check">
                    <input type="checkbox" data-daytask="${{lKey}}" ${{state.dayTasks[lKey] ? "checked" : ""}} />
                    <span>Hands-On Lab</span>
                    <span class="block-time">0:40&ndash;1:30 (50m)</span>
                  </label>
                  <div class="block-body">${{escapeHtml(d.lab)}}</div>
                </div>
                ${{renderDocButtons(d.labDocs, null)}}
              </div>
              <div class="block">
                <div>
                  <label class="block-check">
                    <input type="checkbox" data-daytask="${{rKey}}" ${{state.dayTasks[rKey] ? "checked" : ""}} />
                    <span>Active Recall &amp; Drill</span>
                    <span class="block-time">1:30&ndash;1:50 (20m)</span>
                  </label>
                  <div class="block-body">${{escapeHtml(d.drill)}}</div>
                </div>
                ${{qAct}}
              </div>
              <div class="block">
                <div>
                  <div class="block-check">
                    <span>Recap &amp; Mistake Log</span>
                    <span class="block-time">1:50&ndash;2:00 (10m)</span>
                  </div>
                  <textarea class="note-box" data-daynote="${{d.day}}" placeholder="${{escapeHtml(d.prompt)}}">${{escapeHtml(noteVal)}}</textarea>
                </div>
              </div>
            </div>
          </article>
        `;
      }}).join("");

      container.querySelectorAll("input[data-daytask]").forEach(inp => {{
        inp.addEventListener("change", () => {{
          state.dayTasks[inp.dataset.daytask] = inp.checked;
          saveState();
          renderDays();
        }});
      }});
      container.querySelectorAll("textarea[data-daynote]").forEach(ta => {{
        ta.addEventListener("input", () => {{
          state.dayNotes[ta.dataset.daynote] = ta.value;
          saveState();
        }});
      }});
      container.querySelectorAll("button[data-opendoc]").forEach(btn => {{
        btn.addEventListener("click", () => openReader(btn.dataset.opendoc));
      }});
      container.querySelectorAll("button[data-quizact]").forEach(btn => {{
        btn.addEventListener("click", () => openQuizWith(JSON.parse(btn.dataset.quizact)));
      }});
    }}

    // TAB 1B: Easy Lessons
    let activeEasyDomain = "all";
    document.getElementById("easyFilters").addEventListener("click", (e) => {{
      const pill = e.target.closest(".pill");
      if (!pill) return;
      activeEasyDomain = pill.dataset.edomain;
      document.querySelectorAll("#easyFilters .pill").forEach(p => p.classList.remove("active"));
      pill.classList.add("active");
      renderEasyLessons();
    }});

    document.getElementById("expandAllEasyBtn").addEventListener("click", () => {{
      document.querySelectorAll("#easyContainer details.easy-card").forEach(d => d.open = true);
    }});
    document.getElementById("collapseAllEasyBtn").addEventListener("click", () => {{
      document.querySelectorAll("#easyContainer details.easy-card").forEach(d => d.open = false);
    }});

    function renderEasyLessons() {{
      const container = document.getElementById("easyContainer");
      const items = DATA.easyLessons.filter(l => activeEasyDomain === "all" || l.domain === activeEasyDomain);
      container.innerHTML = items.map((l, i) => {{
        const done = !!state.easyDone[l.id];
        return `
          <details class="easy-card ${{done ? "done" : ""}}" ${{i === 0 ? "open" : ""}}>
            <summary>
              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
                <span class="day-num">Lesson ${{l.num}}</span>
                <span class="domain-tag tag-${{l.domain}}">${{escapeHtml(l.badge)}}</span>
                <strong>${{escapeHtml(l.title)}}</strong>
              </div>
              <label style="display:flex;align-items:center;gap:6px;font-size:0.84rem;font-weight:700;cursor:pointer;" onclick="event.stopPropagation()">
                <input type="checkbox" data-easydone="${{escapeHtml(l.id)}}" ${{done ? "checked" : ""}} style="width:16px;height:16px;accent-color:var(--green);" />
                Understood
              </label>
            </summary>
            <div class="easy-body reader-content">
              ${{l.html}}
            </div>
          </details>
        `;
      }}).join("");

      container.querySelectorAll("input[data-easydone]").forEach(inp => {{
        inp.addEventListener("change", () => {{
          state.easyDone[inp.dataset.easydone] = inp.checked;
          saveState();
          renderEasyLessons();
        }});
      }});
    }}

    // TAB 2: Labs
    function renderLabs() {{
      const container = document.getElementById("labsContainer");
      container.innerHTML = DATA.labs.map(lab => {{
        const done = !!state.labsDone[lab.id];
        return `
          <div class="card" style="${{done ? "border-color:rgba(52,211,153,0.55)" : ""}}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px;">
              <h3 style="margin:0;">${{escapeHtml(lab.name)}}</h3>
              <label style="display:flex;align-items:center;gap:6px;font-size:0.84rem;font-weight:700;cursor:pointer;">
                <input type="checkbox" data-lab="${{lab.id}}" ${{done ? "checked" : ""}} style="width:16px;height:16px;accent-color:var(--green);" />
                Done
              </label>
            </div>
            <div style="font-size:0.83rem;color:var(--text-muted);margin-bottom:8px;">
              <strong>Scenario:</strong> ${{escapeHtml(lab.scenario)}} &middot; <strong>Domains:</strong> ${{escapeHtml(lab.domains)}}<br/>
              <strong>Path:</strong> <code>${{escapeHtml(lab.path)}}</code>
            </div>
            ${{renderDocButtons(lab.docs, null)}}
            <ul style="margin:10px 0;padding-left:18px;font-size:0.88rem;">
              ${{lab.concepts.map(c => `<li>${{escapeHtml(c)}}</li>`).join("")}}
            </ul>
            <pre><code>${{escapeHtml(lab.commands)}}</code></pre>
          </div>
        `;
      }}).join("");

      container.querySelectorAll("input[data-lab]").forEach(inp => {{
        inp.addEventListener("change", () => {{
          state.labsDone[inp.dataset.lab] = inp.checked;
          saveState();
          renderLabs();
        }});
      }});
      container.querySelectorAll("button[data-opendoc]").forEach(btn => {{
        btn.addEventListener("click", () => openReader(btn.dataset.opendoc));
      }});
    }}

    // TAB 4: Intuitive 80-Question Exam Trainer
    let quizMode = "drill"; // "drill" | "mock"
    let listView = false;
    let activePreset = "baseline5";
    let activeDayNum = null;
    let sessionTitle = "5-Question Baseline (1 per Domain)";
    let activeQueue = [];
    let currentCursor = 0;
    let showHint = false;
    let showScorecard = false;
    let timerSeconds = 3600;
    let timerHandle = null;

    const scenarioById = Object.fromEntries((DATA.quiz.scenarios || []).map(s => [s.id, s]));
    const domainNameById = Object.fromEntries((DATA.quiz.domains || []).map(d => [d.id, `${{d.name}} (${{d.weight}}%)`]));
    const qById = Object.fromEntries(DATA.quiz.questions.map(q => [q.id, q]));

    function stopTimer() {{
      if (timerHandle) {{ clearInterval(timerHandle); timerHandle = null; }}
    }}

    function startTimer(seconds) {{
      stopTimer();
      timerSeconds = seconds;
      const disp = document.getElementById("timerDisplay");
      const updateDisp = () => {{
        const m = String(Math.floor(timerSeconds / 60)).padStart(2, "0");
        const s = String(timerSeconds % 60).padStart(2, "0");
        disp.textContent = `${{m}}:${{s}}`;
      }};
      updateDisp();
      timerHandle = setInterval(() => {{
        timerSeconds = Math.max(0, timerSeconds - 1);
        updateDisp();
        if (timerSeconds === 0) {{
          stopTimer();
          submitMock();
        }}
      }}, 1000);
    }}

    function isCorrectAnswer(q, selectedArr) {{
      const expected = [...q.answer].sort().join(",");
      const actual = [...(selectedArr || [])].sort().join(",");
      return expected === actual;
    }}

    function computeDomainStats() {{
      const stats = {{}};
      ["d1", "d2", "d3", "d4", "d5"].forEach(d => {{
        stats[d] = {{ total: 0, mastered: 0, attempts: 0, right: 0 }};
      }});
      DATA.quiz.questions.forEach(q => {{
        const st = stats[q.domain];
        if (!st) return;
        st.total += 1;
        if (state.masteredIds[q.id]) st.mastered += 1;
        const qs = state.qStats[q.id];
        if (qs) {{
          st.attempts += qs.attempts || 0;
          st.right += qs.right || 0;
        }}
      }});
      return stats;
    }}

    function pickWeakestDomain() {{
      const stats = computeDomainStats();
      const order = ["d1", "d3", "d4", "d2", "d5"];
      order.sort((a, b) => {{
        const sa = stats[a], sb = stats[b];
        const accA = sa.attempts ? sa.right / sa.attempts : (sa.mastered / sa.total);
        const accB = sb.attempts ? sb.right / sb.attempts : (sb.mastered / sb.total);
        return accA - accB;
      }});
      return order[0];
    }}

    function renderMasteryStrip() {{
      const stats = computeDomainStats();
      const totalMastered = Object.keys(state.masteredIds).filter(id => qById[id]).length;
      const missedCount = Object.keys(state.missedIds).filter(id => qById[id]).length;
      document.getElementById("masteredCountBadge").textContent = `${{totalMastered}} / ${{DATA.quiz.questions.length}} Mastered`;
      document.getElementById("missedBadgeCount").textContent = String(missedCount);

      const grid = document.getElementById("masteryGrid");
      const shortNames = {{ d1: "D1 · Architecture (27%)", d2: "D2 · Tools & MCP (18%)", d3: "D3 · Claude Code (20%)", d4: "D4 · Prompts & JSON (20%)", d5: "D5 · Context & Rel (15%)" }};
      grid.innerHTML = ["d1", "d2", "d3", "d4", "d5"].map(d => {{
        const s = stats[d];
        const pct = s.attempts ? Math.round((s.right / s.attempts) * 100) : Math.round((s.mastered / s.total) * 100);
        const color = s.attempts === 0 ? "var(--blue)" : pct >= 80 ? "var(--green)" : pct >= 60 ? "var(--yellow)" : "var(--red)";
        return `
          <div class="mastery-cell">
            <div style="font-size:0.75rem;color:var(--text-muted);font-weight:700;">${{shortNames[d]}}</div>
            <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4px;">
              <strong style="font-size:1rem;color:${{color}};">${{s.attempts ? `${{pct}}% acc` : "Not started"}}</strong>
              <span style="font-size:0.76rem;color:var(--text-muted);">${{s.mastered}}/${{s.total}}</span>
            </div>
            <div class="progress-track"><div class="progress-fill" style="width:${{(s.mastered / s.total) * 100}}%;background:${{color}};"></div></div>
          </div>
        `;
      }}).join("");
    }}

    function buildPresetQueue(preset) {{
      const qs = DATA.quiz.questions;
      const byDom = d => qs.filter(q => q.domain === d).map(q => q.id);
      if (preset === "baseline5") {{
        sessionTitle = "Day 1 Diagnostic Baseline (5 Qs: 1 per Domain)";
        return ["d1", "d2", "d3", "d4", "d5"].map(d => byDom(d)[0]).filter(Boolean);
      }}
      if (preset === "d1_set1") {{ sessionTitle = "Domain 1 Drill — Set 1 (5 Qs)"; return byDom("d1").slice(0, 5); }}
      if (preset === "d1_set2") {{ sessionTitle = "Domain 1 Drill — Set 2 (5 Qs)"; return byDom("d1").slice(5, 10); }}
      if (preset === "d2_set1") {{ sessionTitle = "Domain 2 Drill — Set 1 (5 Qs)"; return byDom("d2").slice(0, 5); }}
      if (preset === "d2_set2") {{ sessionTitle = "Domain 2 Drill — Set 2 (5 Qs)"; return byDom("d2").slice(5, 10); }}
      if (preset === "w1_check") {{
        sessionTitle = "Week 1 Checkpoint (10 Qs: D1 + D2)";
        return [...byDom("d1").slice(10, 15), ...byDom("d2").slice(10, 15)];
      }}
      if (preset === "d3_set1") {{ sessionTitle = "Domain 3 Drill — Set 1 (5 Qs)"; return byDom("d3").slice(0, 5); }}
      if (preset === "d3_set2") {{ sessionTitle = "Domain 3 Drill — Set 2 (5 Qs)"; return byDom("d3").slice(5, 10); }}
      if (preset === "d3_set3") {{ sessionTitle = "Domain 3 Drill — Set 3 (6 Qs)"; return byDom("d3").slice(10, 16); }}
      if (preset === "d3_all") {{ sessionTitle = "Domain 3 Full Sweep"; return byDom("d3"); }}
      if (preset === "d4_set1") {{ sessionTitle = "Domain 4 Drill — Set 1 (5 Qs)"; return byDom("d4").slice(0, 5); }}
      if (preset === "d4_set2") {{ sessionTitle = "Domain 4 Drill — Set 2 (5 Qs)"; return byDom("d4").slice(5, 10); }}
      if (preset === "w2_check") {{
        sessionTitle = "Week 2 Checkpoint (10 Qs: D3 + D4)";
        return [...byDom("d3").slice(0, 5), ...byDom("d4").slice(10, 15)];
      }}
      if (preset === "d5_set1") {{ sessionTitle = "Domain 5 Drill — Set 1 (5 Qs)"; return byDom("d5").slice(0, 5); }}
      if (preset === "d5_set2") {{ sessionTitle = "Domain 5 Drill — Set 2 (5 Qs)"; return byDom("d5").slice(5, 10); }}
      if (preset === "d5_all") {{ sessionTitle = "Domain 5 Full Sweep"; return byDom("d5"); }}
      if (preset === "support") {{
        sessionTitle = "Scenario Drill: Customer Support Agent";
        return qs.filter(q => q.scenario === "support").map(q => q.id);
      }}
      if (preset === "audit") {{
        sessionTitle = "Scenario Drill: Nightly Multi-Repo Audit";
        return qs.filter(q => q.scenario === "audit").map(q => q.id);
      }}
      if (preset === "standalone_mix") {{
        sessionTitle = "10-Question Mixed Standalone Drill";
        return ["d1", "d2", "d3", "d4", "d5"].flatMap(d => byDom(d).slice(-2));
      }}
      if (preset === "multi_select") {{
        sessionTitle = "Multi-Select & Hard Scenario Questions";
        const multi = qs.filter(q => q.answer.length > 1).map(q => q.id);
        return [...multi, ...byDom("d1").slice(-2), ...byDom("d4").slice(-2)];
      }}
      if (preset === "missed") {{
        sessionTitle = "Missed Questions Spaced-Repetition Queue";
        return qs.filter(q => !!state.missedIds[q.id]).map(q => q.id);
      }}
      if (preset === "weakest") {{
        const weak = pickWeakestDomain();
        sessionTitle = `Weakest Domain Focus: ${{domainNameById[weak] || weak.toUpperCase()}} (10 Qs)`;
        const pool = byDom(weak);
        const unmastered = pool.filter(id => !state.masteredIds[id]);
        return (unmastered.length >= 5 ? unmastered : pool).slice(0, 10);
      }}
      if (preset === "mock30") {{
        sessionTitle = "30-Question Timed Mock (60 Minutes)";
        return qs.filter(q => q.source.includes("Preporato")).map(q => q.id);
      }}
      if (preset === "mock60") {{
        sessionTitle = "60-Question Weighted Exam Simulation (120 Minutes)";
        // Proportional to official weights: D1=16, D3=12, D4=12, D2=11, D5=9 (total 60)
        return [
          ...byDom("d1").slice(0, 16),
          ...byDom("d2").slice(0, 11),
          ...byDom("d3").slice(0, 12),
          ...byDom("d4").slice(0, 12),
          ...byDom("d5").slice(0, 9),
        ];
      }}
      if (preset === "paul60") {{
        sessionTitle = "Paullarionov 60-Question Scenario Exam (120 Minutes)";
        return qs.filter(q => q.id.startsWith("paul_")).map(q => q.id);
      }}
      return qs.map(q => q.id);
    }}

    function launchPreset(preset, dayNum = null) {{
      activePreset = preset;
      activeDayNum = dayNum;
      showHint = false;
      showScorecard = false;
      currentCursor = 0;

      document.querySelectorAll("#quickLaunchGroup .pill").forEach(p =>
        p.classList.toggle("active", p.dataset.preset === preset)
      );

      activeQueue = buildPresetQueue(preset);
      const isMock = preset === "mock30" || preset === "mock60" || preset === "paul60";
      quizMode = isMock ? "mock" : "drill";

      if (isMock) {{
        activeQueue.forEach(id => {{ delete state.quizAnswers[id]; delete state.quizChecked[id]; }});
        saveState();
        document.getElementById("timerDisplay").classList.remove("hidden");
        document.getElementById("submitMockBtn").classList.remove("hidden");
        document.getElementById("mockSummary").classList.add("hidden");
        startTimer(preset === "mock30" ? 3600 : 7200);
      }} else {{
        stopTimer();
        // Fresh attempt per drill start so user can re-practice cleanly
        activeQueue.forEach(id => {{ delete state.quizAnswers[id]; delete state.quizChecked[id]; }});
        saveState();
        document.getElementById("timerDisplay").classList.add("hidden");
        document.getElementById("submitMockBtn").classList.add("hidden");
        document.getElementById("mockSummary").classList.add("hidden");
      }}
      renderQuiz();
    }}

    function applyCustomFilters() {{
      stopTimer();
      quizMode = "drill";
      activePreset = "custom";
      activeDayNum = null;
      showHint = false;
      showScorecard = false;
      currentCursor = 0;
      document.querySelectorAll("#quickLaunchGroup .pill").forEach(p => p.classList.remove("active"));
      document.getElementById("timerDisplay").classList.add("hidden");
      document.getElementById("submitMockBtn").classList.add("hidden");
      document.getElementById("mockSummary").classList.add("hidden");

      const dFilter = document.getElementById("domainFilter").value;
      const sFilter = document.getElementById("scenarioFilter").value;
      activeQueue = DATA.quiz.questions.filter(q => {{
        if (dFilter === "missed" && !state.missedIds[q.id]) return false;
        if (dFilter !== "all" && dFilter !== "missed" && q.domain !== dFilter) return false;
        if (sFilter === "none" && q.scenario) return false;
        if (sFilter !== "all" && sFilter !== "none" && q.scenario !== sFilter) return false;
        return true;
      }}).map(q => q.id);
      sessionTitle = `Custom Filter (${{activeQueue.length}} Qs)`;
      renderQuiz();
    }}

    function openQuizWith(act) {{
      switchTab("tab-quiz");
      listView = false;
      document.getElementById("toggleListViewBtn").textContent = "Switch to List View";
      launchPreset(act.preset || "baseline5", act.dayNum || null);
    }}

    document.getElementById("quickLaunchGroup").addEventListener("click", (e) => {{
      const pill = e.target.closest(".pill");
      if (!pill) return;
      launchPreset(pill.dataset.preset, null);
    }});

    document.getElementById("domainFilter").addEventListener("change", applyCustomFilters);
    document.getElementById("scenarioFilter").addEventListener("change", applyCustomFilters);

    document.getElementById("toggleListViewBtn").addEventListener("click", () => {{
      listView = !listView;
      document.getElementById("toggleListViewBtn").textContent = listView ? "Switch to Focus Mode (1 Q)" : "Switch to List View";
      renderQuiz();
    }});

    document.getElementById("resetQuizBtn").addEventListener("click", () => {{
      if (activePreset === "custom") applyCustomFilters();
      else launchPreset(activePreset, activeDayNum);
    }});

    function recordAttempt(q, ok) {{
      state.qStats[q.id] = state.qStats[q.id] || {{ attempts: 0, right: 0 }};
      state.qStats[q.id].attempts += 1;
      if (ok) {{
        state.qStats[q.id].right += 1;
        state.masteredIds[q.id] = true;
        delete state.missedIds[q.id];
      }} else {{
        state.missedIds[q.id] = true;
        delete state.masteredIds[q.id];
      }}
    }}

    function submitMock() {{
      stopTimer();
      let totalCorrect = 0;
      const byDomain = {{}};
      activeQueue.forEach(id => {{
        const q = qById[id];
        const ok = isCorrectAnswer(q, state.quizAnswers[id] || []);
        state.quizChecked[id] = true;
        recordAttempt(q, ok);
        if (ok) totalCorrect += 1;
        byDomain[q.domain] = byDomain[q.domain] || {{ right: 0, total: 0 }};
        byDomain[q.domain].total += 1;
        if (ok) byDomain[q.domain].right += 1;
      }});
      const pct = activeQueue.length ? Math.round((totalCorrect / activeQueue.length) * 100) : 0;
      if (state.bestScore === null || pct > state.bestScore) state.bestScore = pct;
      showScorecard = true;
      saveState();

      const summary = document.getElementById("mockSummary");
      const breakdown = Object.entries(byDomain).map(([d, v]) =>
        `<span><strong>${{escapeHtml(d.toUpperCase())}}:</strong> ${{v.right}}/${{v.total}} (${{Math.round((v.right / v.total) * 100)}}%)</span>`
      ).join(" &middot; ");
      summary.innerHTML = `
        <strong>Exam Result: ${{totalCorrect}} / ${{activeQueue.length}} (${{pct}}%)</strong> &mdash; ${{pct >= 72 ? "PASS BAR CLEARED (safe goal 85%+)" : "Below 72% pass bar — review missed questions below"}}<br/>
        <span style="font-size:0.86rem;">${{breakdown}}</span>
      `;
      summary.classList.remove("hidden");
      renderQuiz();
    }}

    document.getElementById("submitMockBtn").addEventListener("click", submitMock);

    function renderQuestionCard(q, numLabel) {{
      const selected = state.quizAnswers[q.id] || [];
      const checked = !!state.quizChecked[q.id];
      const multi = q.answer.length > 1;
      const scen = q.scenario ? scenarioById[q.scenario] : null;
      const ok = checked ? isCorrectAnswer(q, selected) : false;

      return `
        <div class="q-card" data-qid="${{q.id}}">
          <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
            <span class="domain-tag tag-${{q.domain}}">${{escapeHtml(numLabel)}} &middot; ${{escapeHtml(domainNameById[q.domain] || q.domain)}}</span>
            <span style="font-size:0.78rem;color:var(--text-muted);font-weight:700;">
              ${{escapeHtml(q.source)}} &middot; ${{multi ? `Select ${{q.answer.length}}` : "Select 1"}}
            </span>
          </div>
          ${{scen ? `<div class="q-scenario"><strong>Scenario: ${{escapeHtml(scen.title)}}</strong><br/>${{escapeHtml(scen.text)}}</div>` : ""}}
          <p style="font-weight:600;margin-top:0;font-size:1.01rem;">${{escapeHtml(q.stem)}}</p>
          ${{q.code ? `<pre><code>${{escapeHtml(q.code)}}</code></pre>` : ""}}
          ${{!checked && !listView ? `
            <div style="margin-bottom:10px;">
              <button type="button" class="btn btn-sm" id="toggleHintBtn">${{showHint ? "Hide Exam Shortcut Hint" : "Need a nudge? Show Exam Shortcut"}}</button>
              ${{showHint ? `<div class="hint-box"><strong>Exam Shortcut:</strong> ${{escapeHtml(q.shortcutHint || "")}}</div>` : ""}}
            </div>
          ` : ""}}
          <div style="margin-top:10px;">
            ${{Object.entries(q.options).map(([key, text]) => {{
              const isSel = selected.includes(key);
              const isAns = q.answer.includes(key);
              let cls = "opt-btn";
              if (checked) {{
                if (isAns) cls += " correct";
                else if (isSel) cls += " wrong";
              }} else if (isSel) {{
                cls += " selected";
              }}
              return `
                <button type="button" class="${{cls}}" data-opt="${{key}}">
                  <strong>${{key.toUpperCase()}})</strong>
                  <span>${{escapeHtml(text)}}</span>
                </button>
              `;
            }}).join("")}}
          </div>
          ${{quizMode === "drill" && !checked ? `<button type="button" class="btn btn-primary" data-check="${{q.id}}" ${{selected.length === 0 ? "disabled" : ""}}>Check Answer</button>` : ""}}
          ${{checked ? `
            <div class="exp-box">
              <strong style="color:${{ok ? "var(--green)" : "var(--red)"}}">
                ${{ok ? "Correct!" : `Incorrect (Right Answer: ${{q.answer.map(x => x.toUpperCase()).join(", ")}})`}}
              </strong>
              <p style="margin:6px 0 10px;">${{escapeHtml(q.explanation)}}</p>
              <button type="button" class="btn btn-sm btn-easy" data-opendoc="${{escapeHtml(q.easyLessonId || "easy_01")}}">Review Related Easy Lesson</button>
            </div>
          ` : ""}}
        </div>
      `;
    }}

    function bindQuestionCardEvents(container) {{
      container.querySelectorAll(".q-card").forEach(card => {{
        const qId = card.dataset.qid;
        const q = qById[qId];
        const maxPick = q.answer.length;

        card.querySelectorAll("button[data-opt]").forEach(btn => {{
          btn.addEventListener("click", () => {{
            if (state.quizChecked[qId]) return;
            const key = btn.dataset.opt;
            let cur = state.quizAnswers[qId] ? [...state.quizAnswers[qId]] : [];
            if (maxPick === 1) {{
              cur = [key];
            }} else {{
              if (cur.includes(key)) cur = cur.filter(x => x !== key);
              else if (cur.length < maxPick) cur.push(key);
            }}
            state.quizAnswers[qId] = cur;
            saveState();
            renderQuiz();
          }});
        }});

        const chkBtn = card.querySelector("button[data-check]");
        if (chkBtn) {{
          chkBtn.addEventListener("click", () => {{
            const sel = state.quizAnswers[qId] || [];
            if (sel.length === 0) return;
            state.quizChecked[qId] = true;
            const ok = isCorrectAnswer(q, sel);
            recordAttempt(q, ok);
            saveState();
            renderQuiz();
          }});
        }}
      }});

      container.querySelectorAll("button[data-opendoc]").forEach(btn => {{
        btn.addEventListener("click", () => openReader(btn.dataset.opendoc));
      }});
      const hintBtn = container.querySelector("#toggleHintBtn");
      if (hintBtn) {{
        hintBtn.addEventListener("click", () => {{ showHint = !showHint; renderQuiz(); }});
      }}
    }}

    function renderScorecardBlock() {{
      const total = activeQueue.length;
      let right = 0;
      const byDom = {{}};
      const missedHere = [];
      activeQueue.forEach(id => {{
        const q = qById[id];
        const ok = isCorrectAnswer(q, state.quizAnswers[id] || []);
        if (ok) right += 1;
        else missedHere.push(id);
        byDom[q.domain] = byDom[q.domain] || {{ right: 0, total: 0 }};
        byDom[q.domain].total += 1;
        if (ok) byDom[q.domain].right += 1;
      }});
      const pct = total ? Math.round((right / total) * 100) : 0;
      const bdHtml = Object.entries(byDom).map(([d, v]) =>
        `<span class="domain-tag tag-${{d}}">${{d.toUpperCase()}}: ${{v.right}}/${{v.total}} (${{Math.round((v.right / v.total) * 100)}}%)</span>`
      ).join(" ");

      return `
        <div class="card" style="border-color:${{pct >= 72 ? "var(--green)" : "var(--yellow)"}};">
          <h2 style="margin-top:0;">Session Scorecard: ${{right}} / ${{total}} (${{pct}}%)</h2>
          <p style="margin:4px 0 12px;color:var(--text-muted);">
            ${{pct >= 85 ? "Exam-ready score! Keep going." : pct >= 72 ? "Passed the 72% bar — aim for 85%+ by reviewing the missed items." : "Below 72% — open the related Easy Lessons on any misses and retry them now."}}
          </p>
          <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;">${{bdHtml}}</div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;">
            ${{missedHere.length ? `<button type="button" class="btn btn-primary" id="retryMissedHereBtn">Retry ${{missedHere.length}} Missed From This Drill</button>` : ""}}
            ${{activeDayNum ? `<button type="button" class="btn btn-easy" id="markDayDrillDoneBtn">Mark Day ${{activeDayNum}} Drill Complete &check;</button>` : ""}}
            <button type="button" class="btn" id="reviewQuestionsBackBtn">Back to Question Review</button>
          </div>
        </div>
      `;
    }}

    function renderQuiz() {{
      renderMasteryStrip();
      const container = document.getElementById("quizContainer");

      if (activeQueue.length === 0) {{
        container.innerHTML = `<div class="card"><strong>Zero questions in this queue!</strong> Great job — either your Missed Queue is empty or no questions match the filter. Try <strong>Train Weakest Domain</strong> or <strong>60-Q Full Exam Sim</strong> above.</div>`;
        return;
      }}

      if (listView) {{
        container.innerHTML = activeQueue.map((id, i) => renderQuestionCard(qById[id], `Q${{i + 1}} of ${{activeQueue.length}}`)).join("");
        bindQuestionCardEvents(container);
        return;
      }}

      if (showScorecard && quizMode === "drill") {{
        container.innerHTML = renderScorecardBlock();
        const retryBtn = document.getElementById("retryMissedHereBtn");
        if (retryBtn) {{
          retryBtn.addEventListener("click", () => {{
            activeQueue = activeQueue.filter(id => !isCorrectAnswer(qById[id], state.quizAnswers[id] || []));
            activeQueue.forEach(id => {{ delete state.quizAnswers[id]; delete state.quizChecked[id]; }});
            currentCursor = 0;
            showScorecard = false;
            saveState();
            renderQuiz();
          }});
        }}
        const markBtn = document.getElementById("markDayDrillDoneBtn");
        if (markBtn) {{
          markBtn.addEventListener("click", () => {{
            state.dayTasks[`d${{activeDayNum}}_drill`] = true;
            saveState();
            renderDays();
            markBtn.textContent = `Day ${{activeDayNum}} Drill Marked Complete!`;
            markBtn.disabled = true;
          }});
        }}
        const backBtn = document.getElementById("reviewQuestionsBackBtn");
        if (backBtn) {{
          backBtn.addEventListener("click", () => {{ showScorecard = false; currentCursor = 0; renderQuiz(); }});
        }}
        return;
      }}

      currentCursor = Math.max(0, Math.min(currentCursor, activeQueue.length - 1));
      const q = qById[activeQueue[currentCursor]];
      const checkedCount = activeQueue.filter(id => !!state.quizChecked[id]).length;
      const answeredCount = activeQueue.filter(id => (state.quizAnswers[id] || []).length > 0).length;

      const dotsHtml = activeQueue.map((id, idx) => {{
        const chk = !!state.quizChecked[id];
        const ans = (state.quizAnswers[id] || []).length > 0;
        let cls = "q-dot";
        if (idx === currentCursor) cls += " current";
        else if (chk) cls += isCorrectAnswer(qById[id], state.quizAnswers[id] || []) ? " right" : " wrong";
        else if (ans) cls += " answered";
        return `<button type="button" class="${{cls}}" data-jump="${{idx}}">${{idx + 1}}</button>`;
      }}).join("");

      const allChecked = checkedCount === activeQueue.length;
      container.innerHTML = `
        <div class="card" style="padding:14px 18px;margin-bottom:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <strong>${{escapeHtml(sessionTitle)}}</strong>
            <span style="font-size:0.84rem;color:var(--text-muted);">
              Question ${{currentCursor + 1}} of ${{activeQueue.length}} &middot; ${{quizMode === "mock" ? `${{answeredCount}}/${{activeQueue.length}} answered` : `${{checkedCount}}/${{activeQueue.length}} checked`}}
            </span>
          </div>
          <div class="progress-track" style="margin:8px 0;"><div class="progress-fill" style="width:${{((currentCursor + 1) / activeQueue.length) * 100}}%;"></div></div>
          <div class="q-dots">${{dotsHtml}}</div>
        </div>
        ${{renderQuestionCard(q, `Q${{currentCursor + 1}} / ${{activeQueue.length}}`)}}
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
          <button type="button" class="btn" id="prevQBtn" ${{currentCursor === 0 ? "disabled" : ""}}>&larr; Previous</button>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            ${{quizMode === "drill" && allChecked ? `<button type="button" class="btn btn-primary" id="finishDrillBtn">View Scorecard &rarr;</button>` : ""}}
            ${{currentCursor < activeQueue.length - 1
              ? `<button type="button" class="btn btn-primary" id="nextQBtn">Next Question &rarr;</button>`
              : (quizMode === "drill"
                  ? `<button type="button" class="btn btn-primary" id="finishDrillBtn">Finish &amp; See Scorecard</button>`
                  : `<button type="button" class="btn btn-primary" id="finishMockFooterBtn">Submit Timed Exam</button>`)}}
          </div>
        </div>
      `;

      bindQuestionCardEvents(container);
      container.querySelectorAll("button[data-jump]").forEach(b => {{
        b.addEventListener("click", () => {{ currentCursor = Number(b.dataset.jump); showHint = false; renderQuiz(); }});
      }});
      const prev = document.getElementById("prevQBtn");
      if (prev) prev.addEventListener("click", () => {{ if (currentCursor > 0) {{ currentCursor -= 1; showHint = false; renderQuiz(); }} }});
      const next = document.getElementById("nextQBtn");
      if (next) next.addEventListener("click", () => {{ if (currentCursor < activeQueue.length - 1) {{ currentCursor += 1; showHint = false; renderQuiz(); }} }});
      const fin = document.getElementById("finishDrillBtn");
      if (fin) fin.addEventListener("click", () => {{ showScorecard = true; renderQuiz(); }});
      const finM = document.getElementById("finishMockFooterBtn");
      if (finM) finM.addEventListener("click", submitMock);
    }}

    // Initialize dynamic filter labels & default 5-question Baseline on first load
    (function initFilterCounts() {{
      const counts = computeDomainStats();
      const df = document.getElementById("domainFilter");
      df.querySelector('option[value="all"]').textContent = `Custom: All ${{DATA.quiz.questions.length}} Qs`;
      df.querySelector('option[value="d1"]').textContent = `D1: Agentic Architecture (${{counts.d1.total}} Qs)`;
      df.querySelector('option[value="d2"]').textContent = `D2: Tool Design & MCP (${{counts.d2.total}} Qs)`;
      df.querySelector('option[value="d3"]').textContent = `D3: Claude Code Config (${{counts.d3.total}} Qs)`;
      df.querySelector('option[value="d4"]').textContent = `D4: Prompt Eng & Output (${{counts.d4.total}} Qs)`;
      df.querySelector('option[value="d5"]').textContent = `D5: Context & Reliability (${{counts.d5.total}} Qs)`;
    }})();
    activeQueue = buildPresetQueue("baseline5");

    // TAB 5: Checklist
    function renderChecklist() {{
      const container = document.getElementById("checklistContainer");
      container.innerHTML = DATA.checklist.map((item, idx) => {{
        const checked = !!state.checklist[idx];
        return `
          <label class="check-row ${{checked ? "checked" : ""}}">
            <input type="checkbox" data-chk="${{idx}}" ${{checked ? "checked" : ""}} />
            <span>${{escapeHtml(item)}}</span>
          </label>
        `;
      }}).join("");
      container.querySelectorAll("input[data-chk]").forEach(inp => {{
        inp.addEventListener("change", () => {{
          state.checklist[inp.dataset.chk] = inp.checked;
          saveState();
          renderChecklist();
        }});
      }});
    }}

    function renderAll() {{
      updateStats();
      renderDays();
      renderEasyLessons();
      renderLabs();
      renderQuiz();
      renderChecklist();
    }}

    renderAll();
  </script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes) with {len(docs)} embedded docs")


if __name__ == "__main__":
    main()
