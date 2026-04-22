#!/usr/bin/env python3
"""
doc_maker.py — Generate per-year PDF documents from used_questions.json.

For each year 2011–2025 (skipping years with no data), writes:
  out/YYYY_qs.pdf

Each PDF contains four sections separated by page breaks:
  1. NATS TOSSUPS   — ACF Nationals tossups
  2. CO TOSSUPS     — Chicago Open tossups
  3. NATS BONUSES   — ACF Nationals bonuses
  4. CO BONUSES     — Chicago Open bonuses
"""

import json
import os
import sys
from weasyprint import HTML

DATA_FILE = "used_questions.json"
OUT_DIR = "out"

CSS = """
@page {
    margin: 1in;
    @bottom-center {
        content: counter(page);
        font-size: 10pt;
    }
}

body {
    font-family: Georgia, serif;
    font-size: 11pt;
    line-height: 1.5;
    color: #111;
}

h1 {
    font-size: 20pt;
    font-weight: bold;
    text-align: center;
    margin: 0 0 24pt 0;
    letter-spacing: 2px;
    text-transform: uppercase;
    border-bottom: 2px solid #333;
    padding-bottom: 6pt;
}

.section {
    page-break-before: always;
}

.section:first-child {
    page-break-before: avoid;
}

.question-block {
    margin-bottom: 18pt;
    padding: 8pt 10pt;
    border-left: 3px solid #888;
    background: #fafafa;
}

.question-meta {
    font-size: 8.5pt;
    color: #666;
    margin-bottom: 4pt;
}

.question-text {
    margin-bottom: 6pt;
}

.answer-line {
    font-weight: bold;
    margin-top: 4pt;
}

.answer-label {
    font-style: italic;
    font-weight: normal;
    color: #333;
}

/* Bonus-specific */
.bonus-leadin {
    margin-bottom: 6pt;
}

.bonus-part {
    margin: 6pt 0 2pt 12pt;
}

.bonus-part-label {
    font-weight: bold;
}

.bonus-answer {
    margin: 0 0 4pt 12pt;
    font-weight: bold;
}

/* Honour the original bold/underline/italic formatting from the source HTML */
b { font-weight: bold; }
i { font-style: italic; }
u { text-decoration: underline; }
"""


def meta_label(q: dict) -> str:
    parts = []
    if q.get("category"):
        parts.append(q["category"])
    if q.get("subcategory"):
        parts.append(q["subcategory"])
    pkt = q.get("packet", "")
    num = q.get("number", "")
    if pkt and num:
        parts.append(f"Packet {pkt} / #{num}")
    return " · ".join(parts)


def render_tossup(q: dict) -> str:
    text = q.get("question", q.get("question_sanitized", ""))
    answer = q.get("answer", q.get("answer_sanitized", ""))
    meta = meta_label(q)
    return (
        f'<div class="question-block">'
        f'<div class="question-meta">{meta}</div>'
        f'<div class="question-text">{text}</div>'
        f'<div class="answer-line"><span class="answer-label">ANSWER: </span>{answer}</div>'
        f"</div>"
    )


def render_bonus(b: dict) -> str:
    leadin = b.get("leadin", b.get("leadin_sanitized", ""))
    parts = b.get("parts", b.get("parts_sanitized", []))
    answers = b.get("answers", b.get("answers_sanitized", []))
    meta = meta_label(b)

    html = (
        f'<div class="question-block">'
        f'<div class="question-meta">{meta}</div>'
        f'<div class="bonus-leadin">{leadin}</div>'
    )
    for i, (part, ans) in enumerate(zip(parts, answers)):
        label = ["[10]", "[10]", "[10]"][i] if i < 3 else f"[Part {i+1}]"
        html += (
            f'<div class="bonus-part"><span class="bonus-part-label">{label}</span> {part}</div>'
            f'<div class="bonus-answer"><span class="answer-label">ANSWER: </span>{ans}</div>'
        )
    html += "</div>"
    return html


def build_section_html(title: str, questions: list, render_fn, first: bool = False) -> str:
    cls = "section" + ("" if not first else " first-section")
    body = "\n".join(render_fn(q) for q in questions)
    return (
        f'<div class="{cls}">'
        f"<h1>{title}</h1>"
        f"{body}"
        f"</div>"
    )


def build_year_html(year: int, data: dict) -> str:
    nats_key = f"{year} ACF Nationals"
    co_key = f"{year} Chicago Open"

    nats = data.get(nats_key, {})
    co = data.get(co_key, {})

    nats_tossups = nats.get("tossups", [])
    co_tossups = co.get("tossups", [])
    nats_bonuses = nats.get("bonuses", [])
    co_bonuses = co.get("bonuses", [])

    sections = []

    if nats_tossups:
        sections.append(build_section_html(
            f"{year} NATS TOSSUPS", nats_tossups, render_tossup, first=(len(sections) == 0)
        ))
    if co_tossups:
        sections.append(build_section_html(
            f"{year} CO TOSSUPS", co_tossups, render_tossup, first=(len(sections) == 0)
        ))
    if nats_bonuses:
        sections.append(build_section_html(
            f"{year} NATS BONUSES", nats_bonuses, render_bonus, first=(len(sections) == 0)
        ))
    if co_bonuses:
        sections.append(build_section_html(
            f"{year} CO BONUSES", co_bonuses, render_bonus, first=(len(sections) == 0)
        ))

    if not sections:
        return None

    body = "\n".join(sections)
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
{CSS}
</style>
</head>
<body>
{body}
</body>
</html>"""


def main():
    print(f"Loading {DATA_FILE}...")
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)

    years = range(2011, 2026)
    for year in years:
        out_path = os.path.join(OUT_DIR, f"{year}_qs.pdf")
        print(f"  {year} → {out_path}", end="", flush=True)

        html_str = build_year_html(year, data)
        if html_str is None:
            print("  [no data, skipped]")
            continue

        HTML(string=html_str).write_pdf(out_path)
        size_kb = os.path.getsize(out_path) // 1024
        print(f"  ({size_kb} KB)")

    print("Done.")


if __name__ == "__main__":
    main()
