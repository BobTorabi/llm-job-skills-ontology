# Chapter 5 · An industry-aware job–skill ontology

[← ESCO linking](04-esco-linking.md) · Chapter 5 of 8 · [Home](../README.md)

> 🎯 **In this chapter you will learn**
> - how skill mentions become a property graph
> - how to test statistically whether industries really need different skills
> - how to export the result for Gephi or Neo4j

## From skill mentions to a graph
Every grounded mention is a fact: *posting X (role, industry, seniority) requires skill Y at level L, required or preferred*. Aggregating these facts gives a **property graph**:

```mermaid
graph LR
    R([Role]):::r -- "REQUIRES<br/>weight · mean level · % required" --> S((Skill)):::s
    I([Industry]):::i -- "REQUIRES_IN_INDUSTRY" --> S
    R -. "role × industry cell" .- I
    S -- IN_GROUP --> G([Skill group<br/>ESCO level 1])
    S -- "ESCO_EXACT / CLOSE / BROADER" --> E([ESCO concept URI]):::e
    classDef r fill:#DFEBFC,stroke:#4E91F0,color:#1F1F1F;
    classDef i fill:#FBE3D6,stroke:#E97132,color:#1F1F1F;
    classDef s fill:#156082,color:#fff,stroke:#156082;
    classDef e fill:#C097F8,stroke:#8E5CD9,color:#1F1F1F;
```

| Edge property | Meaning |
|---|---|
| `share` | % of the role's postings that mention the skill |
| `mean_level`, `modal_level` | typical proficiency (1 = Basic … 4 = Expert) |
| `pct_required` | how often it is *required* rather than *preferred* |

**Inclusion rule:** an edge is kept if the skill appears in **at least 5 postings and at least 1%** of the role's postings. For role × industry cells, only cells with enough postings are used.

## Is "industry-aware" real or noise? Test it.
Before claiming that industries need different skills, test it with a **permutation test**:
1. For each role, compute the **Jensen–Shannon divergence** between each industry's skill distribution and the rest of the same role.
2. Shuffle the industry labels between postings 1,000 times to get the null distribution.
3. Report `observed / null mean` and a permutation p-value per role.

Industry-specific skills are those whose share in a role × industry cell is clearly higher than the role average.

## Before vs after: ESCO vs this ontology
For each role, compare the ESCO occupation's skill list (*before*) with the ontology's skills (*after*): how many ESCO skills the postings confirm, and how many **new** skills appear (skills with no ESCO link, often recent tools).

## Exports
- `nodes.csv` / `edges.csv` (synthetic sample: [`examples/ontology_edges.csv`](../examples/ontology_edges.csv))
- `ontology.graphml`, which opens directly in **Gephi** or loads into **Neo4j**
- SQL tables `Onto_RoleSkill` and `Onto_RoleIndustrySkill` for the prototype application

Code: [`src/03_build_ontology.py`](../src/03_build_ontology.py)

---

### ✅ Key takeaways
- An ontology here is just **well-aggregated facts with clear thresholds**.
- Claim "industry-aware" only after a permutation test supports it.
- Run it yourself: `python src/03_build_ontology.py --skills examples/extraction_output.jsonl`.

**Next chapter → [Distillation + QLoRA + Ollama](06-distillation-qlora-ollama.md)**
