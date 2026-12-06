# 3 · ESCO linking: embeddings propose, an LLM decides

[← Azure AI Foundry](03-azure-ai-foundry.md) · Next: [Evaluation without humans →](05-evaluation-without-humans.md)

## The problem
The LLM writes skills the way postings do: *"power bi"*, *"stakeholder mgmt"*, *"data modelling"*. **ESCO** (the EU's multilingual skills taxonomy) writes them as concepts with verb phrases: *"use Microsoft Power BI"*, *"manage stakeholder relationships"*. Linking the two gives every skill a stable URI, a definition and a place in a hierarchy.

## Two steps: first normalise, then link

```mermaid
flowchart LR
    R[Raw names] --> N[Rule cleaning<br/>UK→US, lower-case]
    N --> M[Merge near-duplicates<br/>cosine ≥ 0.92 → most frequent form]
    M --> E[Top-5 ESCO candidates<br/>embedding similarity]
    DB[(ESCO v1.2<br/>labels + alt labels)]:::db --> E
    E --> L[[LLM re-ranker]]:::core
    L --> Q{relation}
    Q -- exact / close / broader --> Y[Linked to ESCO URI]:::ok
    Q -- none --> NEW[New skill<br/>candidate emerging skill]:::new
    classDef core fill:#156082,color:#fff,stroke:#156082;
    classDef db fill:#C097F8,stroke:#8E5CD9;
    classDef ok fill:#D7F6F3,stroke:#156082;
    classDef new fill:#FBE3D6,stroke:#E97132;
```

### Why embeddings alone were not enough
Short skill names compared with long ESCO phrases get **low cosine scores even when they mean the same thing**. A single threshold either misses true links or accepts merely *related* ones. So embeddings only **retrieve** candidates, and a small LLM **decides**:

```text
You link skill phrases from job postings to the ESCO skills taxonomy.
Given a skill phrase and up to 5 ESCO candidates, choose the candidate with the SAME meaning:
- exact:   same skill (synonym or spelling variant)
- close:   nearly the same skill, small difference in scope or wording
- broader: an ESCO concept that clearly includes the skill as a specific case
- none:    no candidate fits. Do not choose a merely related or overlapping skill.
```
The answer is again a strict JSON schema: `{"choice": 0-5, "relation": "exact|close|broader|none"}`. See [`examples/esco_rerank.jsonl`](../examples/esco_rerank.jsonl).

### Spend the LLM budget on the head of the distribution
Skill frequencies have a long tail. The LLM re-ranks only skills above a **minimum frequency**, which covers most occurrences. The rare tail is linked only when the embedding similarity is very high, and is otherwise kept as *unlinked*.

### "none" is a feature, not a failure
A skill with no ESCO equivalent (a new tool, a recent technique) is exactly what a *dynamic* ontology should surface. These skills form the **"new"** group in the ontology.

Code: [`src/esco_link.py`](../src/esco_link.py)
