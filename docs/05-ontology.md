# Chapter 5 · An industry-aware job–skill ontology

[← ESCO linking](04-esco-linking.md) · Chapter 5 of 9 · [Home](../README.md)

**In this chapter**
- how skill mentions become a property graph
- how to test statistically whether industries really need different skills
- how to export the result for Gephi or Neo4j

## From skill mentions to a graph
Each grounded mention is a fact: posting X (with a role, an industry and a seniority) requires skill Y at level L, either required or preferred. Aggregating these facts gives a property graph.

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
| `share` | Percentage of the role's postings that mention the skill |
| `mean_level`, `modal_level` | Typical proficiency (1 = Basic … 4 = Expert) |
| `pct_required` | How often the skill is required rather than preferred |

**Inclusion rule:** an edge is kept if the skill appears in at least 5 postings and in at least 1% of the role's postings. For role × industry cells, only cells with enough postings are used.

## Testing whether "industry-aware" is real
Before claiming that industries need different skills, test the claim with a permutation test:
1. For each role, compute the Jensen–Shannon divergence between each industry's skill distribution and the rest of the same role.
2. Shuffle the industry labels across postings 1,000 times to build the null distribution.
3. Report `observed / null mean` and a permutation p-value for each role.

Industry-specific skills are those whose share in a role × industry cell is clearly higher than the role average.

## Before and after: ESCO against this ontology
For each role, compare the ESCO occupation's skill list (before) with the ontology's skills (after). Count how many ESCO skills the postings confirm, and how many new skills appear. New skills are those with no ESCO link, often recent tools.

## Exports
- `nodes.csv` and `edges.csv`. A synthetic sample is in [`examples/ontology_edges.csv`](../examples/ontology_edges.csv).
- `ontology.graphml`, which opens directly in Gephi or loads into Neo4j.
- The SQL tables `Onto_RoleSkill` and `Onto_RoleIndustrySkill`, used by the prototype application.

Code: [`src/03_build_ontology.py`](../src/03_build_ontology.py)

---

### Key takeaways
- An ontology here is a set of well-aggregated facts with clear thresholds.
- Claim that industries differ only after a permutation test supports it.
- To run it: `python src/03_build_ontology.py --skills examples/extraction_output.jsonl`.

**Next chapter: [Distillation, QLoRA and Ollama](06-distillation-qlora-ollama.md)**
