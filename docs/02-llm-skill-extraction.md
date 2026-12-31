# Chapter 2 · LLM skill extraction: prompt, schema and evidence

[← Data preparation](01-data-preparation.md) · Chapter 2 of 9 · [Home](../README.md)

**In this chapter**
- how to write an extraction prompt that gives consistent, structured answers
- how a strict JSON schema removes the need for parsing work
- how evidence quotes make hallucinations measurable

## Why an LLM and not NER or BERT?
The original research proposal planned a classic NER and BERT pipeline. An LLM with a strict output schema returns four things in one call: the skill, its type, its proficiency level, and whether it is required or preferred. It also needs no annotated training corpus. The labelling cost a few dollars using the Batch API.

## The anatomy of one call

```mermaid
flowchart LR
    P[Prompt<br/>4 types · 4 levels · 7 rules] --> M
    J[Job posting<br/>title + text] --> M
    S[Strict JSON schema] --> M
    M[[Teacher LLM<br/>GPT-5.4-mini]]:::core --> G{Evidence quote<br/>found in text?}
    G -- exact / fuzzy ≥ 90 --> O[Grounded skill]:::ok
    G -- no --> X[Flagged · excluded<br/>from training]:::bad
    classDef core fill:#156082,color:#fff,stroke:#156082;
    classDef ok fill:#D7F6F3,stroke:#156082,color:#1F1F1F;
    classDef bad fill:#FBE3D6,stroke:#E97132,color:#1F1F1F;
```

### 1. The prompt defines a small, explicit vocabulary
- **Types:** `tool` (Python, Power BI), `hard` (data modelling, A/B testing), `knowledge` (GDPR, finance domain), `soft` (stakeholder management).
- **Levels:** Basic, Intermediate, Advanced, Expert. This is the Singapore Skills Framework scale reduced to four levels, with cue words for each one: "exposure to" maps to Basic, "strong" to Advanced, and "thought leader" to Expert.
- **`level_source`:** `explicit` when the text gives a cue for that particular skill, `inferred` otherwise. Later analyses can then trust or discount each level separately.
- **Seven rules**, learned from the pilot runs: no degrees, certifications or personality traits; one atomic skill per item; merge facets (written and verbal communication become *communication*); canonical English names; at most 35 items.

The full prompt is in [`src/prompts.py`](../src/prompts.py).

### 2. The schema makes parsing unnecessary
With `response_format = json_schema` and `strict: true`, every answer is valid JSON with enum-checked fields. No regex post-processing is needed.

```json
{"skill": "dbt", "type": "tool", "level": "Intermediate", "level_source": "explicit",
 "requirement": "preferred", "evidence_quote": "experience with dbt is a plus"}
```

### 3. The evidence quote makes hallucinations measurable
The model must copy, word for word, a span of up to 20 words from the posting. Code then checks that the span exists in the posting: first an exact match, otherwise a fuzzy `partial_ratio ≥ 90`. Hallucination becomes a rate that can be reported, instead of a general worry.

### 4. Do not leak the label you will test against
The posting's seniority is deliberately not sent to the model. The later **E5** test checks whether extracted levels rise with seniority. If the model had seen the seniority, that test would be circular.

## Pilot first, batch second

```mermaid
flowchart LR
    A[20 postings<br/>4 per role] --> B[Read every output]
    B --> C[Fix prompt<br/>v1 → v2]
    C --> A
    C ==> D[[Full run with the<br/>Azure Batch API]]:::core
    classDef core fill:#156082,color:#fff,stroke:#156082;
```

- **Pilot v1 → v2** fixed these problems: degrees were counted as skills, "curiosity" was extracted as a skill, written and verbal communication were split into two skills, and Expert was used too often.
- **One request builder** (`build_body`) serves both the direct pilot calls and the Batch JSONL lines, so the pilot tests what the full run will actually do.
- The Batch API costs about half as much as direct calls, avoids rate-limit handling, and returns results within 24 hours (usually sooner).

A synthetic line from a Batch input file is in [`examples/batch_request.jsonl`](../examples/batch_request.jsonl). The matching output is in [`examples/extraction_output.jsonl`](../examples/extraction_output.jsonl).

## Engineering habits that saved time
- **Cache and resume.** Each result is appended to a JSONL file, and `jobKey`s that are already done are skipped. A crash then costs nothing.
- **Version everything.** Each row carries `model` and `prompt_version`.
- **Split the files.** Batch input is split into parts of a few hundred to a thousand lines, which keeps them under the token-quota limits.

---

### Key takeaways
- A prompt, a schema and an evidence quote together produce output that can be checked and measured.
- Pilot on a small sample, read every output, then scale up with the Batch API.
- To run it: `python src/01_extract_skills.py --input examples/sample_postings.jsonl`.

**Next chapter: [Azure AI Foundry guide](03-azure-ai-foundry.md)**
