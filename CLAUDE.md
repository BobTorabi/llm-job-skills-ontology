# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A condensed, public version of a PhD pipeline: LLM skill extraction from job postings → ESCO linking → industry-aware job-skill ontology → distillation into a local Llama-3.1-8B (QLoRA) → pairwise LLM judging. The `docs/` chapters are the narrative; `src/` holds short, commented versions of the thesis notebooks, not the full thesis code. All data in `examples/` is synthetic. Real postings are never committed.

## Commands

Python 3.11 (per the README badge). No pyproject, no test suite, no linter, no CI.

```bash
pip install -r requirements.txt        # core pipeline; fine-tuning needs `pip install unsloth` on Kaggle only
cp .env.example .env                   # Azure AI Foundry endpoint, key, deployment names (never commit .env)

# Offline smoke test (no API calls): the only command that runs without Azure
python src/03_build_ontology.py --skills examples/extraction_output.jsonl

# Teacher extraction, direct calls (needs .env); writes out/skills.jsonl, resumes by skipping done jobKeys
python src/01_extract_skills.py --input examples/sample_postings.jsonl --out out/skills.jsonl

# Batch API input files only (submission code is not in the repo; see docs/03-azure-ai-foundry.md)
python src/01_extract_skills.py --input postings.jsonl --make-batch out/batch

# Ontology with the thesis thresholds (the script's defaults are lowered for the tiny synthetic data)
python src/03_build_ontology.py --skills out/skills.jsonl --min-postings 5 --min-share 0.01 --out out/ontology
```

There is no single-test command because there are no tests. "Verify" a change by running the offline `03` command and checking that the output graph still builds.

Scripts import their sibling `prompts.py` directly, so run them as `python src/<file>.py` from the repo root, not from inside another directory.

## Architecture: the big picture

**The pipeline is a chain of file or table handoffs.** Each step reads one artifact and writes a new one, so every number can be traced back. In the thesis the artifacts are SQL Server tables (`sql/00_schema.sql`); in this repo they are JSONL and CSV files:

```
sql/ (raw → Jobs_Final)
  → 01_extract_skills.py   (teacher LLM, per posting)
      → 02_link_esco.py    (skill name → ESCO URI)
      → 03_build_ontology.py (role / role×industry → skill graph, GraphML)
      → 04_build_dataset.py  (teacher labels → train/val/test chat JSONL)
          → 05_train_qlora.py (Kaggle T4 only; LoRA adapter)
              → deploy/Modelfile (GGUF → Ollama, local student model)
      → 06_judge_pairwise.py (student vs base answers → win/tie verdicts)
```

**`src/prompts.py` is the shared contract.** It holds the teacher `SYSTEM_PROMPT`, the strict JSON `SCHEMA`, `build_body()` (the Chat Completions body, used for both direct calls and Batch lines so they match exactly), and `grounding()`, the code-side check that the evidence quote really appears in the posting. Changing the prompt or schema changes the teacher's output, so bump `PROMPT_VERSION`.

**Grounding gates the data.** `01` tags each skill `grounded` = `exact` | `fuzzy` | `none`. `03` and `04` drop `none` rows, so hallucinated skills never reach the ontology or the training set.

**Data keys that tie steps together:**
- `jobKey` = `scrapeSource|Id`, the join key from `Jobs_Final` through every output.
- Each extraction line is `{jobKey, skills: [...]}`. `03` also needs `role` and `industry` at the posting level. `examples/extraction_output.jsonl` shows this shape.

**Teacher and student are deliberately different prompts.** The teacher prompt lives in `prompts.py`. The student is trained on the shorter prompt in `04_build_dataset.py`, and `deploy/Modelfile` must reuse that same text. Don't assume they match when you edit one.

**Training-data design in `04`:** split by company (not by row) to avoid boilerplate leakage across splits; 30% context dropout on train rows (seniority and industry replaced with `"Not given"`) so the model learns to extract without that context; evidence cut to 12 words; skills ordered by where they appear in the text.

**Evaluation in `06` is blind and position-swapped.** The student wins a posting only if the judge prefers it in both A/B orders; otherwise it is a tie. The judge is an injected `ask(judge, prompt)` callable, so it is not tied to one provider.

## Known gaps (verified by reading the code)

- **Evidence key mismatch.** `01` writes `evidence_quote` (the schema field name). `04` and `06` read `evidence`. Rename the key before running `04` or `06` on real `01` output, or they will fail.
- **`01` output lacks `role` and `industry`.** `03` reads `r["role"]` directly, so pilot output will raise `KeyError` until those fields are added upstream. The synthetic example has them added by hand.
- **`02_link_esco.py` is not a standalone CLI.** It loads `skills_en.csv` (ESCO v1.2, downloaded separately) and creates its Azure client at import time, so importing it needs `.env` and the CSV in the working directory. The docs' "run it yourself" line assumes both.
- **`04` and `06` have no CLI.** They are functions over DataFrames or callables. `05` runs only in a Kaggle notebook (hard-coded `/kaggle/input` and `/kaggle/working` paths).
- **`sql/` targets SQL Server (T-SQL)**, which is not in `requirements.txt`; no DB driver is declared.
