import re
import sys
import json
from collections import Counter
from pathlib import Path
from datetime import datetime


STOP_WORDS = {
    "the", "and", "or", "a", "an", "to", "of", "in", "on", "for", "with",
    "is", "are", "be", "as", "by", "at", "from", "this", "that", "will",
    "you", "your", "we", "our", "their", "they", "it", "into", "about",
    "across", "using", "use", "used", "work", "working", "team", "teams",
    "role", "responsibilities", "requirements", "experience", "skills",
    "ability", "strong", "including", "such", "etc", "can", "may", "must",
    "have", "has", "had", "more", "other", "related", "within",
    "looking", "involves", "include", "includes", "also", "well", "both",
    "all", "not", "but", "who", "how", "what", "when", "where", "its",
    "new", "good", "great", "key", "high", "low", "fast", "best"
}

SECTION_PATTERNS = {
    "required": re.compile(
        r"(required|must.have|minimum|qualifications?|you.have|you.bring)", re.I
    ),
    "preferred": re.compile(
        r"(preferred|nice.to.have|bonus|plus|desirable|ideally)", re.I
    ),
    "responsibilities": re.compile(
        r"(responsibilit|what.you.will|duties|you.will|your.role|you.ll)", re.I
    ),
}


def read_text(file_path: str) -> str:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    return path.read_text(encoding="utf-8")


def tokenize(text: str) -> list:
    text = text.lower()
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#-]*", text)
    return [w for w in words if w not in STOP_WORDS and len(w) > 2]


def extract_keywords(text: str, top_n: int = 40) -> list:
    counts = Counter(tokenize(text))
    return counts.most_common(top_n)


def extract_bigrams(text: str, top_n: int = 20) -> list:
    """Extract adjacent two-word phrases after stop-word removal."""
    tokens = tokenize(text)
    bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)]
    return Counter(bigrams).most_common(top_n)


def detect_jd_sections(text: str) -> dict:
    """Split JD lines into named sections based on header patterns."""
    sections = {k: [] for k in SECTION_PATTERNS}
    sections["other"] = []
    current = "other"
    for line in text.splitlines():
        for section, pattern in SECTION_PATTERNS.items():
            if pattern.search(line):
                current = section
                break
        sections[current].append(line)
    return {k: "\n".join(v) for k, v in sections.items()}


def document_stats(text: str, label: str) -> dict:
    all_words = re.findall(r"\b\w+\b", text.lower())
    tokens = tokenize(text)
    freq = Counter(tokens)
    top = freq.most_common(1)
    return {
        "label": label,
        "total_words": len(all_words),
        "unique_keywords": len(set(tokens)),
        "top_keyword": top[0][0] if top else "n/a",
        "top_keyword_count": top[0][1] if top else 0,
    }


def calculate_match(jd_kw, resume_kw, jd_bi, resume_bi):
    """
    Weighted scoring:
      matched keyword  = 1 point
      matched bigram   = 2 points  (harder to match, more specific)
    """
    jd_terms = {t for t, _ in jd_kw}
    resume_terms = {t for t, _ in resume_kw}
    jd_phrases = {p for p, _ in jd_bi}
    resume_phrases = {p for p, _ in resume_bi}

    matched_kw = sorted(jd_terms & resume_terms)
    missing_kw = sorted(jd_terms - resume_terms)
    matched_ph = sorted(jd_phrases & resume_phrases)
    missing_ph = sorted(jd_phrases - resume_phrases)

    max_points = len(jd_terms) * 1 + len(jd_phrases) * 2
    earned = len(matched_kw) * 1 + len(matched_ph) * 2
    score = round(earned / max_points * 100, 2) if max_points > 0 else 0.0

    return score, matched_kw, missing_kw, matched_ph, missing_ph


def generate_report(jd_path: str, resume_path: str, output_path: str):
    jd_text = read_text(jd_path)
    resume_text = read_text(resume_path)

    jd_kw = extract_keywords(jd_text)
    resume_kw = extract_keywords(resume_text)
    jd_bi = extract_bigrams(jd_text)
    resume_bi = extract_bigrams(resume_text)

    score, matched_kw, missing_kw, matched_ph, missing_ph = calculate_match(
        jd_kw, resume_kw, jd_bi, resume_bi
    )

    jd_stats = document_stats(jd_text, "JD")
    resume_stats = document_stats(resume_text, "Resume")

    sections = detect_jd_sections(jd_text)
    required_kw = extract_keywords(sections["required"], top_n=10) if sections["required"].strip() else []

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    # ── Markdown report ───────────────────────────────────────────────────────
    lines = []
    lines.append("# JD Resume Match Report\n")
    lines.append(f"_Generated: {timestamp}_\n")

    lines.append("## Match Score\n")
    lines.append(f"**{score}%**\n")
    lines.append(
        "> Scoring method: each matched keyword = 1 pt, "
        "each matched phrase = 2 pts. "
        f"Earned {len(matched_kw) + len(matched_ph) * 2} / "
        f"{len({t for t, _ in jd_kw}) + len({p for p, _ in jd_bi}) * 2} possible points.\n"
    )

    lines.append("## Document Statistics\n")
    for stat in [jd_stats, resume_stats]:
        lines.append(
            f"- **{stat['label']}**: {stat['total_words']} total words, "
            f"{stat['unique_keywords']} unique keywords after stop-word removal, "
            f"top keyword: `{stat['top_keyword']}` ({stat['top_keyword_count']}×)"
        )

    lines.append("\n## Matched Keywords\n")
    lines.extend([f"- {w}" for w in matched_kw] or ["- No direct keyword matches found."])

    lines.append("\n## Matched Phrases\n")
    lines.extend([f"- {p}" for p in matched_ph] or ["- No multi-word phrase matches found."])

    lines.append("\n## Missing JD Keywords (top 20)\n")
    lines.extend([f"- {w}" for w in missing_kw[:20]] or ["- None."])

    lines.append("\n## Missing JD Phrases (top 10)\n")
    lines.extend([f"- {p}" for p in missing_ph[:10]] or ["- None."])

    if required_kw:
        lines.append("\n## Required-Section Keywords\n")
        lines.append("_Keywords detected specifically in the JD's required/qualifications section:_\n")
        lines.extend([f"- {w} ({c}×)" for w, c in required_kw])

    lines.append("\n## Interpretation\n")
    if score >= 70:
        lines.append("Strong match. The resume covers most key terms and phrases from the JD.")
    elif score >= 40:
        lines.append("Moderate match. Several important JD keywords and phrases are absent.")
    else:
        lines.append("Weak match. The resume needs significant revision to target this JD.")

    lines.append("\n## Suggested Next Steps\n")
    lines.append("- Prioritize missing keywords from the Required section of the JD.")
    lines.append("- Incorporate missing phrases (exact tool or methodology names) into bullet points.")
    lines.append("- Add measurable outcomes to existing bullet points.")
    lines.append("- Only include truthful and relevant experience — do not keyword-stuff.")

    lines.append("\n## Limitations\n")
    lines.append("- Exact string matching only — synonyms and paraphrases are not detected.")
    lines.append("- A high score does not guarantee ATS passage or interview success.")
    lines.append("- Section detection uses simple heuristics and may misclassify some JDs.")

    md_text = "\n".join(lines)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md_text, encoding="utf-8")

    # ── JSON summary (machine-readable companion) ─────────────────────────────
    summary = {
        "generated_at": datetime.now().isoformat(),
        "score_percent": score,
        "scoring_method": "keywords=1pt, phrases=2pt",
        "jd_stats": jd_stats,
        "resume_stats": resume_stats,
        "matched_keywords": matched_kw,
        "missing_keywords": missing_kw[:20],
        "matched_phrases": matched_ph,
        "missing_phrases": missing_ph[:10],
        "required_section_keywords": [w for w, _ in required_kw],
    }
    json_path = out.with_suffix(".json")
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    return score, matched_kw, missing_kw, matched_ph, missing_ph


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python match_auditor.py <jd_file> <resume_file> <output_file>")
        sys.exit(1)

    try:
        score, matched_kw, missing_kw, matched_ph, missing_ph = generate_report(
            sys.argv[1], sys.argv[2], sys.argv[3]
        )
        json_path = Path(sys.argv[3]).with_suffix(".json")
        print(f"Report  : {sys.argv[3]}")
        print(f"JSON    : {json_path}")
        print(f"Score   : {score}%")
        print(f"Matched keywords ({len(matched_kw)}): {', '.join(matched_kw[:8])}")
        print(f"Matched phrases  ({len(matched_ph)}): {', '.join(matched_ph[:5])}")
        print(f"Missing keywords ({len(missing_kw)}): {', '.join(missing_kw[:8])}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
