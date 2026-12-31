# Chapter 9 · Results

[← Lessons learned](08-lessons-learned.md) · Chapter 9 of 9 · [Home](../README.md)

**In this chapter**
- how to read precision, recall, F1 and agreement scores such as Cohen's κ
- how the fine-tuned 8B model compares with the base model and with ESCO
- what two LLM judges concluded once position bias was controlled

---

## 1. How to read the numbers

Imagine a posting where the reference lists 10 skills and a model predicts 8. Of those 8, six are in the reference.

| Metric | Question it answers | Formula | Example |
|---|---|---|---|
| Precision (P) | Of what the model said, how much is right? | correct / predicted | 6 / 8 = 0.75 |
| Recall (R) | Of what it should have found, how much did it find? | correct / reference | 6 / 10 = 0.60 |
| F1 | One balanced score (harmonic mean of P and R) | 2·P·R / (P + R) | 0.67 |

- **Micro-averaging:** correct, predicted and reference skills are counted over all postings, and P, R and F1 are computed once from those totals.
- **Strict and relaxed** (benchmark only): strict means the predicted span must match the human span exactly. Relaxed means overlapping spans count.
- **Cohen's κ:** agreement between two raters after chance agreement is removed. By the Landis and Koch scale: 0.21–0.40 is fair, 0.41–0.60 moderate, 0.61–0.80 substantial, and above 0.80 almost perfect.
- **Gwet's AC1:** like κ, but stable when nearly every item gets the same label. κ can look low even when raters agree 95% of the time. This is the kappa paradox.
- **p-value:** the probability of a difference this large if the two systems were actually equal. Below 0.05 is usually called significant.

In the model comparison (section 4), skills are matched exactly after lower-casing and singularising the last word. Near-variants therefore count as errors, and the scores should be read as a lower bound.

---

## 2. Can the instruments be trusted? (E1–E3)

**E1: teacher LLM against human gold.** Public SkillSpan test set: 65 documents, 2,265 human-labelled spans.

| Matching | Precision | Recall | F1 |
|---|---|---|---|
| Relaxed | 0.831 | 0.537 | 0.653 |
| Strict | 0.400 | 0.294 | 0.339 |

When the teacher names a skill, it is usually right (P = 0.83). Strict scores are low because SkillSpan labels long clauses, while the prompt asks for short canonical names such as "stakeholder management".

**E2: LLM judges against human gold** (3,551 candidate spans)

| Judge | Accuracy | Cohen's κ vs humans |
|---|---|---|
| Claude Sonnet 5 | 0.855 | 0.690 (substantial) |
| DeepSeek-V4-Pro | 0.887 | 0.751 (substantial) |

The two judges agree with each other at κ = 0.814.

**E3: two judges score the project's own extractions** (100 postings, 2,873 skills)

| | Claude | DeepSeek | Agreement (Gwet's AC1) |
|---|---|---|---|
| Skill is correct | 0.991 | 0.955 | 0.953 |
| Evidence is grounded | 0.992 | 0.992 | 0.990 |
| Level is plausible | 0.940 | 0.938 | 0.897 |

---

## 3. The ontology

| Item | Value |
|---|---|
| Roles · industries · role × industry cells | 5 · 10 · 35 |
| Skills | 875: 516 linked to ESCO (59%), 359 new (41%) |
| Role → skill edges · role × industry → skill edges | 1,826 · 3,766 |

**ESCO (before) against the ontology (after)**

| Role | ESCO occupation skills | Ontology skills | % not in ESCO |
|---|---|---|---|
| Data Scientist | 97 | 360 | 33.9% |
| Data Analyst | 67 | 291 | 25.1% |
| Data Engineer | 28 | 378 | 35.7% |
| ML Engineer (ESCO: AI engineer) | 89 | 454 | 44.1% |
| BI (ESCO: BI manager) | 59 | 343 | 31.2% |

The top skills missing from the ESCO occupation profiles are *power bi, data governance, data quality, aws, databricks, ci/cd* and *snowflake*.

**Do industries really differ?** For every role, the industry skill profiles differ more than chance would produce. The observed-to-shuffled divergence ratio is between 1.25 and 1.30, and 1.62 for ML Engineers. The permutation p-value is 0.005, the smallest possible with 200 permutations. Each role has a shared core and an industry-specific periphery.

---

## 4. Fine-tuned model against base model and ESCO

The test set is 444 held-out postings from companies the model never saw. The reference is the teacher's labels.

| System | Valid JSON | Skills / posting | Precision | Recall | **F1** | Level accuracy | Grounded evidence |
|---|---|---|---|---|---|---|---|
| ESCO occupation profile | n/a | 65.7 | 0.035 | 0.094 | 0.051 | n/a | n/a |
| Base Llama-3.1-8B | 75.5% | 19.4 | 0.354 | 0.265 | 0.303 | 0.564 | 92.3% |
| **Fine-tuned (ours)** | **99.8%** | 28.6 | **0.617** | **0.680** | **0.647** | **0.791** | **99.8%** |

- **Significance** (paired Wilcoxon test on per-posting F1): fine-tuned against base, p ≈ 10⁻⁷³. Fine-tuned against ESCO, p ≈ 10⁻⁷⁴.
- **Levels:** always answering "Intermediate" would score 0.55. The base model barely beats that (0.56). The fine-tuned model reaches 0.79.

| Level distribution | Basic | Intermediate | Advanced | Expert |
|---|---|---|---|---|
| Teacher | 10.0% | 55.3% | 33.7% | 1.1% |
| Fine-tuned | 8.2% | 54.7% | 36.6% | 0.5% |
| Base | 9.2% | 71.3% | 8.3% | 7.1% |

The fine-tuned model reproduces the teacher's level distribution. The base model concentrates on "Intermediate" and over-uses "Expert".

**Ablation (150 postings):** hiding seniority and industry from the input made no difference (F1 0.641 against 0.642). That information is already in the posting text, and context dropout during training made the model robust to missing fields.

**Speed:** about 49 seconds per posting on a free T4 GPU, with no API cost.

---

## 5. Blind pairwise LLM judges (independent of the teacher)

100 postings, 20 per role. Each pair of answers was judged twice, with the order swapped. A model wins only if the judge picks it both times.

| Judge | Fine-tuned wins | Base wins | Ties | Share of decisive verdicts for fine-tuned | Self-consistency | Sign test p |
|---|---|---|---|---|---|---|
| Claude Sonnet 5 | 68 | 6 | 21 | 92% | 78% | 2·10⁻¹⁴ |
| DeepSeek-V4-Pro | 33 | 8 | 59 | 80% | 41% | 1·10⁻⁴ |

- **Position bias is real.** In a single pass, DeepSeek picked "Answer A" 78% of the time. Swapping the order turns those inconsistent verdicts into ties instead of false wins.
- **Agreement between the judges** on final verdicts: κ = 0.29 (fair). It is pulled down by DeepSeek's many ties. Both judges prefer the fine-tuned model in 34% of postings, and both prefer the base model in 3%.
- **What the judges wrote:** base answers were often cut off or invalid JSON, and they listed benefits such as gym membership and pension as "soft skills". Fine-tuned answers had cleaner evidence and better level and required-or-preferred labels.

---

### Key takeaways
- One paid labelling run produced a free 8B model with double the base model's F1 (0.65 against 0.30). It almost always returns valid, grounded output.
- A static taxonomy covers only part of current demand. 41% of the skills in postings are not in ESCO, and skill profiles differ by industry.
- LLM judges are useful only after calibration and with a position swap. Even then, the judges differ in reliability.

**End of the chapters. [Back to the README](../README.md).**
