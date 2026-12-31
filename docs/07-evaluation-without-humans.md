# Chapter 7 · Evaluation without human raters

[← Distillation, QLoRA and Ollama](06-distillation-qlora-ollama.md) · Chapter 7 of 9 · [Home](../README.md)

**In this chapter**
- how to evaluate an LLM system when human annotators are not available
- how to check whether an LLM judge can be trusted
- how position-swapped pairwise judging removes bias

Hiring expert annotators was not possible for this project. Trusting an LLM judge without checking it is not convincing either. The design below handles both problems: each instrument is first validated against human gold labels, and only then used on the project's own data.

```mermaid
flowchart LR
    subgraph A [Trust the instruments]
      E1[E1 · Benchmark<br/>extractor vs human gold<br/>SkillSpan · P/R/F1]:::h --> E2[E2 · Judge calibration<br/>judges vs human gold<br/>Cohen's κ]:::h
    end
    subgraph B [Measure our own data]
      E3[E3 · Two judges<br/>correct · grounded · level<br/>+ completeness]:::c --> E4[E4 · Automatic<br/>grounding · coverage]
      E4 --> E5[E5 · Level validity<br/>level vs seniority]
      E5 --> E6[E6 · External validity<br/>vs ESCO profiles]
    end
    E2 --> E3
    classDef h fill:#4E91F0,color:#fff,stroke:#4E91F0;
    classDef c fill:#156082,color:#fff,stroke:#156082;
```

| Layer | Question | Method |
|---|---|---|
| **E1** | Does the extractor agree with humans? | Run the same prompt on the public SkillSpan test set, which has human-annotated job postings. Align predicted strings to the gold spans, and report strict and relaxed P, R and F1. |
| **E2** | Can the judges be trusted? | Ask each LLM judge to label SkillSpan candidate spans, then compare the judges with the human labels using Cohen's κ. Gwet's AC1 is also reported, because κ is unstable when almost everything is labelled "correct". |
| **E3** | How good are the project's own extractions? | Two calibrated judges from different model families (Claude Sonnet 5 and DeepSeek-V4-Pro) score each skill for correctness, grounding and level. They also list missing skills and rate completeness from 1 to 5. |
| **E4** | Cheap automatic checks | Share of exact or fuzzy grounded quotes, valid JSON, and ESCO coverage. No API cost. |
| **E5** | Are levels meaningful? | At the posting level, does the mean skill level rise with seniority (Entry to Lead)? Measured with Spearman's ρ. This test only means something because seniority was hidden from the extractor. |
| **E6** | Do role profiles make sense externally? | Compare each role's skill profile with the five ESCO occupation profiles. The matching occupation should be the most similar, especially on distinctive skills: a role's share minus the average share across roles. |

## Comparing two models: blind pairwise judging
To compare the fine-tuned model with the base model, each judge sees a posting and two anonymous answers, labelled A and B in random order. The same pair is then judged again with the order swapped. A model wins only if it wins both times. Otherwise the result is a tie. This removes position bias (Zheng et al., 2023, *Judging LLM-as-a-judge*).

```mermaid
flowchart LR
    P[Posting + 2 anonymous answers] --> J1[Pass 1: A, B]
    P --> J2[Pass 2: B, A]
    J1 & J2 --> Q{Same winner<br/>both times?}
    Q -- yes --> W[Winner]:::c
    Q -- no --> T[Tie]:::t
    classDef c fill:#156082,color:#fff,stroke:#156082;
    classDef t fill:#FBE3D6,stroke:#E97132,color:#1F1F1F;
```

Results are reported as the win rate with a 95% confidence interval, a sign test, and κ between the two judges. Code: [`src/06_judge_pairwise.py`](../src/06_judge_pairwise.py). Sample output: [`examples/judge_verdicts.jsonl`](../examples/judge_verdicts.jsonl).

All scores are in [Chapter 9 · Results](09-results.md).

---

### Key takeaways
- Validate an instrument before using it: benchmark first, then your own data.
- Two judges from different model families, plus a position swap, make a sound design.
- To run it: `src/06_judge_pairwise.py`.

**Next chapter: [Lessons learned](08-lessons-learned.md)**
