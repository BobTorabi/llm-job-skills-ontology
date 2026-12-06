# 4 · Evaluation without human raters

[← ESCO linking](04-esco-linking.md) · Next: [Distillation + QLoRA →](06-distillation-qlora-ollama.md)

Hiring expert annotators was not possible. Simply *trusting* an LLM judge is not convincing either. The design below gets around both problems: **first validate each instrument against human gold labels, then use it on your own data.**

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

| Layer | Question | How |
|---|---|---|
| **E1** | Does the extractor agree with humans? | Run the **same prompt** on the public **SkillSpan** test set (human-annotated job postings). Align predicted strings to gold spans; report strict and relaxed P / R / F1. |
| **E2** | Can the judges be trusted? | Ask each LLM judge to label SkillSpan candidate spans, then compare with the human labels using **Cohen's κ**. Use **Gwet's AC1** too, because κ is unstable when almost everything is "correct". |
| **E3** | How good are *our* extractions? | **Two calibrated judges from different model families** (Claude Sonnet 5, DeepSeek-V4-Pro) score each skill: *correct*, *grounded*, *level OK*. They also list missing skills and rate completeness from 1 to 5. |
| **E4** | Cheap automatic checks | Share of exact or fuzzy grounded quotes, valid JSON, ESCO coverage. No API cost. |
| **E5** | Are levels meaningful? | At the posting level, does the **mean skill level** rise with **seniority** (Entry → Lead)? Spearman ρ. This only works because seniority was **hidden** from the extractor. |
| **E6** | Do role profiles make sense externally? | Compare each role's skill profile with the five ESCO occupation profiles. The matching occupation should be the most similar, especially on **distinctive** skills (a role's share minus the average across roles). |

### Comparing two models: blind pairwise judging
To compare the fine-tuned model with the base model, each judge sees a posting and two **anonymous** answers (A / B in random order), and the same pair is judged **again with the order swapped**. A model wins only if it wins **both times**; otherwise the result is a tie. This removes **position bias** (Zheng et al., 2023, *Judging LLM-as-a-judge*).

```mermaid
flowchart LR
    P[Posting + 2 anonymous answers] --> J1[Pass 1: A, B]
    P --> J2[Pass 2: B, A]
    J1 & J2 --> Q{Same winner<br/>both times?}
    Q -- yes --> W[Winner]:::c
    Q -- no --> T[Tie]:::t
    classDef c fill:#156082,color:#fff,stroke:#156082;
    classDef t fill:#FBE3D6,stroke:#E97132;
```

Report the **win rate with a 95% CI**, a **sign test**, and **κ between the two judges**. Code: [`src/judge_pairwise.py`](../src/judge_pairwise.py) · sample output: [`examples/judge_verdicts.jsonl`](../examples/judge_verdicts.jsonl)

> 📌 Scores will be added after the thesis is published.
