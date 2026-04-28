# ATS and Keyword Matching Context

## What is ATS?

Applicant Tracking Systems (ATS) are used by most companies to filter resumes before a human reads them. They primarily perform exact string matching between job description keywords and resume text.

## Why exact matching matters

ATS systems do not infer meaning. If a JD says "NLP" and a resume says "natural language processing," many systems treat these as different terms. Exact keyword presence is what gets a resume past the filter.

## Common failure patterns

- Using synonyms instead of the JD's exact terms
- Describing responsibilities with different phrasing than the JD uses
- Omitting section headers like "Skills" that ATS parsers look for
- Burying key terms deep in paragraph text rather than bullet points

## Keyword weighting heuristics

Recruiters and ATS systems typically weight keywords by location:
- Job title / Role name: highest priority
- Required qualifications section: high priority
- Preferred / nice-to-have section: medium priority
- General responsibilities: lower priority

## How this skill maps to ATS logic

The `match_auditor.py` script simulates the deterministic layer of ATS matching:
1. It extracts the exact keywords and phrases from both documents
2. It identifies which JD terms are present or absent in the resume
3. It weights multi-word phrases more heavily (they are more specific signals)
4. It attempts to detect the "required" section of the JD for priority weighting

## Limitations vs. real ATS systems

- Real ATS systems may stem words (e.g., "managed" matches "management")
- Some systems understand acronym expansions; this script does not
- Resume formatting (PDF parsing artifacts) can affect real ATS but not this script
- This script is a proxy, not a guaranteed predictor of ATS outcomes
