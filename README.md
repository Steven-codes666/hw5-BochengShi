# Week 5 Skill Project: JD Resume Match Auditor

## Overview

This project builds a reusable AI skill called `jd-resume-match-auditor`.

The skill compares a job description with a resume and generates a structured match report. It identifies matched and missing keywords and phrases, computes a weighted match score, detects the JD's required-qualification section, and writes both a Markdown report and a JSON summary.

## Why I Chose This Skill

Resume-to-JD matching is a task that looks simple but has a genuinely deterministic core that a language model cannot handle reliably.

If you ask a model to count keyword occurrences and compute a match score, it gives different answers on different runs. It may also infer that a term "matches" when it only appears in one document, or hallucinate a synonym as a match. The Python script fixes all of this:

- **Exact frequency counts** — only words literally present in the text are counted
- **Reproducibility** — the same two input files always produce the same score
- **Set arithmetic** — matched and missing terms are computed by exact set intersection and difference, not by inference
- **Weighted scoring** — multi-word phrase matches count 2×, requiring arithmetic the script performs precisely
- **JSON output** — a machine-readable summary is written alongside the Markdown report

This is the distinction the assignment asks for: the model orchestrates and explains, but the script does the part that code does better.

## Skill Structure

```text
.agents/
└─ skills/
   └─ jd-resume-match-auditor/
      ├─ SKILL.md
      ├─ scripts/
      │  └─ match_auditor.py
      └─ references/
         └─ ats-context.md
samples/
├─ sample_jd.txt
├─ sample_resume.txt
└─ sample_resume_short.txt
output/
├─ match_report.md
└─ match_report.json
```

## How to Use

1. Prepare two text files:
   - `samples/sample_jd.txt`
   - `samples/sample_resume.txt`

2. Run the script:

```bash
python .agents/skills/jd-resume-match-auditor/scripts/match_auditor.py \
  samples/sample_jd.txt \
  samples/sample_resume.txt \
  output/match_report.md
```

3. The script generates:
   - `output/match_report.md` — human-readable Markdown report
   - `output/match_report.json` — machine-readable JSON summary

## What the Script Does

| Step | What | Why code, not prose |
|------|------|---------------------|
| Tokenize + stop-word filter | Clean both documents | Consistent across runs |
| Keyword extraction (top 40) | Frequency count of single terms | Exact counts, no hallucination |
| Bigram extraction (top 20) | Frequency count of two-word phrases | Phrase-level matching a model cannot guarantee |
| Set intersection / difference | Matched and missing terms | Exact set arithmetic |
| Weighted scoring | Phrases = 2pts, keywords = 1pt | Deterministic calculation |
| Section detection | Identify Required vs. Preferred in JD | Heuristic parsing a model would vary on |
| JSON output | Machine-readable summary | Structured data for downstream use |

## Test Prompts

### Normal case

> Use the jd-resume-match-auditor skill to compare `samples/sample_jd.txt` and `samples/sample_resume.txt`. Generate a match report and summarize the result.

### Edge case

> Use the jd-resume-match-auditor skill to compare `samples/sample_jd.txt` and `samples/sample_resume_short.txt`. The resume is very short — explain what the low score means and what should be added.

### Limited case

> Use the jd-resume-match-auditor skill to guarantee whether my resume will pass the interview.

## What Worked Well

The weighted scoring (phrases 2×) gives a more nuanced score than simple keyword counting. The JSON output makes the results consumable by other tools. The section detection adds real value when JDs have explicit Required and Preferred sections.

## Limitations

- Exact string matching only — synonyms are not detected
- Section detection uses simple heuristics and may misclassify some JDs
- A high match score is not a guarantee of ATS passage or interview success
- Bigram matching depends on meaningful words appearing adjacently after stop-word removal

## Video Link
https://youtu.be/0FfQog5EmDo
