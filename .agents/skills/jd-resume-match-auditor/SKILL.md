---
name: jd-resume-match-auditor
description: Performs deterministic keyword and phrase-level analysis between a job description and a resume. Extracts single keywords and multi-word phrases from both documents, computes a weighted match score (phrases count 2×, keywords 1×), detects the JD's required-qualification section, and generates a structured Markdown report plus a JSON summary. Use this skill when the user wants to evaluate how well a resume matches a specific job posting, identify missing keywords or phrases, or produce a repeatable ATS-style match report.
---

# JD Resume Match Auditor

## When to use this skill

Use this skill when the user:
- Provides a job description and a resume and wants a match analysis
- Asks how well their resume fits a specific job posting
- Wants to identify missing keywords or phrases from their resume
- Requests a structured, repeatable JD-resume match report
- Wants to understand which JD terms are absent from their resume

## When not to use this skill

Do not use this skill when:
- The user only wants general career advice without a specific JD
- The user asks for a full resume rewrite without a target JD
- The input is not a job description or resume
- The user expects a guarantee of ATS passage, interview success, or hiring

## Expected inputs

Two plain-text files:
- `samples/sample_jd.txt` — the job description
- `samples/sample_resume.txt` — the resume

To use different files, pass their paths directly to the script.

## What the script does

`match_auditor.py` performs the deterministic parts of the workflow that a language model cannot do reliably or consistently:

1. Reads and cleans both input files
2. Tokenizes text and removes stop words
3. Extracts the top 40 single keywords by frequency from each document
4. Extracts the top 20 two-word phrases (bigrams) from each document
5. Computes set intersection and set difference for both keywords and phrases
6. Applies weighted scoring: matched keyword = 1 pt, matched phrase = 2 pts
7. Attempts to detect the JD's "Required" section and lists its top keywords
8. Computes document statistics: total words, unique keywords, top keyword
9. Writes a Markdown report to the output path
10. Writes a JSON summary to the same path with `.json` extension

## Why the script is necessary

This script is genuinely load-bearing, not decorative:

- **Exact counts**: word and phrase frequencies are calculated by the script. If you ask a language model to count occurrences, it will produce different numbers on different runs and may hallucinate terms that are not present.
- **Reproducibility**: the same two input files always produce the exact same score, keyword lists, and report. A model cannot guarantee this.
- **Set arithmetic**: the matched and missing keyword lists are computed by exact set intersection and difference. A model approximates; the script computes.
- **Weighted scoring**: the 2× phrase weighting requires arithmetic that the script performs precisely.
- **JSON output**: the script produces a machine-readable JSON summary alongside the Markdown report, enabling downstream programmatic use.

See `references/ats-context.md` for background on why exact matching matters in ATS systems.

## Instructions for the agent

1. If input files are not already present, ask the user for the JD and resume text and save them to `samples/sample_jd.txt` and `samples/sample_resume.txt`.
2. Run the script:

```bash
python .agents/skills/jd-resume-match-auditor/scripts/match_auditor.py \
  samples/sample_jd.txt \
  samples/sample_resume.txt \
  output/match_report.md
```

3. Read `output/match_report.md`.
4. Summarize the score, matched keywords and phrases, and top missing terms.
5. Suggest specific improvements based on the missing keywords — especially any from the Required section.
6. Do not claim the skill can predict interview or hiring outcomes.

## Expected output format

The agent's final answer should include:
- The weighted match score (%)
- Top matched keywords and phrases
- The most important missing keywords (prioritize Required-section terms)
- A brief interpretation (strong / moderate / weak)
- Concrete resume improvement suggestions

## Limitations

- Exact string matching only — synonyms and paraphrases are not detected
- Section detection uses simple heuristics; some JDs may not be classified correctly
- A high match score is not a guarantee of ATS passage or interview success
- Multi-word phrase matching depends on adjacent meaningful words after stop-word removal
