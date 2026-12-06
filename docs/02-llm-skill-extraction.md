# Chapter 2 · LLM skill extraction: prompt + schema + evidence

[← Data preparation](01-data-preparation.md) · Chapter 2 of 9 · [Home](../README.md)

> 🎯 **In this chapter you will learn**
> - how to write an extraction prompt that gives consistent, structured answers
> - how strict JSON schemas remove parsing work
> - how evidence quotes make hallucinations measurable

## Why an LLM and not NER/BERT?
The original research proposal planned a classic NER + BERT pipeline. An LLM with a strict output schema gives four things in **one** call: the skill, its **type**, its **proficiency level**, and whether it is **required or preferred**. It also needs no annotated training corpus. The cost was a few dollars with the Batch API.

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
- **Types**: `tool` (Python, Power BI), `hard` (data modelling, A/B testing), `knowledge` (GDPR, finance domain), `soft` (stakeholder management).
- **Levels**: `Basic / Intermediate / Advanced / Expert`. This is the *Singapore Skills Framework* scale collapsed to 4 levels, with **cue words** for each level (*"exposure to"* → Basic, *"strong"* → Advanced, *"thought leader"* → Expert).
- **`level_source`**: `explicit` when the text gives a cue for *that* skill, `inferred` otherwise. Later analyses can then trust or discount each level.
- **7 rules**, learned the hard way: no degrees, certifications or personality traits; one atomic skill per item; **merge facets** (*written + verbal communication → communication*); canonical English names; at most 35 items.

The full prompt is in [`src/prompts.py`](../src/prompts.py).

### 2. The schema makes parsing a non-issue
With `response_format = json_schema` and `strict: true`, every answer is valid JSON with enum-checked fields, so there is no regex post-processing.

```json
{"skill": "dbt", "type": "tool", "level": "Intermediate", "level_source": "explicit",
 "requirement": "preferred", "evidence_quote": "experience with dbt is a plus"}
```

### 3. The evidence quote makes hallucinations measurable
The model must copy **verbatim** a span of up to 20 words. Code then checks that the span really exists in the posting (exact match, else fuzzy `partial_ratio ≥ 90`). Hallucination becomes a number you can report instead of a worry.

### 4. A subtle point: don't leak the label you will test against
The posting's **seniority is deliberately not sent** to the model. Later, the **E5** test checks whether extracted levels rise with seniority. If the model had seen the seniority, that test would be circular.

## Pilot first, batch second

```mermaid
flowchart LR
    A[20 postings<br/>4 per role] --> B[Read every output]
    B --> C[Fix prompt<br/>v1 → v2]
    C --> A
    C ==> D[[Full run with the<br/>Azure Batch API]]:::core
    classDef core fill:#156082,color:#fff,stroke:#156082;
```

- **Pilot v1 → v2** fixed: degrees counted as skills, *"curiosity"* extracted as a skill, *written* and *verbal communication* split into two skills, and Expert used too often.
- **The same request builder** (`build_body`) serves both the direct pilot call and the Batch JSONL line, so the pilot really tests what the full run will do.
- The **Batch API** costs about half the price of direct calls, has no rate-limit juggling, and returns results within 24 hours (usually much faster).

One line of a Batch input file (synthetic) is in [`examples/batch_request.jsonl`](../examples/batch_request.jsonl), and the corresponding output is in [`examples/extraction_output.jsonl`](../examples/extraction_output.jsonl).

## Engineering habits that saved time
- **Cache + resume**: append each result to a JSONL file and skip `jobKey`s already done. A crash then costs nothing.
- **Version everything**: each row carries `model` and `prompt_version`.
- **Split files**: Batch input split into parts of a few hundred to a thousand lines stays under the token-quota limits.

---

### ✅ Key takeaways
- Prompt + schema + evidence = output you can **trust and measure**.
- Pilot on a small sample, read every output, then scale with the Batch API.
- Run it yourself: `python src/01_extract_skills.py --input examples/sample_postings.jsonl`.

**Next chapter → [Azure AI Foundry guide](03-azure-ai-foundry.md)**
