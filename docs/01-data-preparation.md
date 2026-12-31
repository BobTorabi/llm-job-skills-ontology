# Chapter 1 · Data preparation: from raw scrapes to one clean table

[← README](../README.md) · Chapter 1 of 9 · [Home](../README.md)

**In this chapter**
- how to merge several job boards into one clean, traceable table
- why removals should be logged rather than deleted
- how a simple hash finds the same ad posted on different sites

## The goal
The aim is one analytical table with one clean row per real job ad. The postings were scraped from **Indeed, Glassdoor and LinkedIn** in **Australia, Canada, the UK and the US**. The scope is five data roles: Data Scientist, Data Analyst, Data Engineer, ML Engineer and BI Analyst.

## The flow

```mermaid
flowchart TD
    A[Raw postings<br/>3 boards × 4 countries]:::inp --> B[Remove empty / short descriptions<br/>&lt; 200 characters]
    B --> C[Remove duplicate IDs inside a source<br/>keep longest, then latest]
    C --> D[Remove the same ad on several boards<br/>SHA-256 of title + description]
    D --> E[Clean text<br/>HTML · invisible Unicode · whitespace]
    E --> F[Map titles to 5 roles<br/>ordered regex rules]
    F --> G[Normalise seniority + company sector]
    G --> H[(dbo.Jobs_Final)]:::core
    B & C & D & F -. logged .-> X[Excluded table<br/>rowKey, reason]:::out
    classDef inp fill:#DFEBFC,stroke:#4E91F0,color:#1F1F1F;
    classDef core fill:#156082,stroke:#156082,color:#fff;
    classDef out fill:#FBE3D6,stroke:#E97132,color:#1F1F1F;
```

## Five decisions worth copying

1. **Log removals instead of deleting them.** Every removed row goes to `Excluded(rowKey, reason)`. A single `GROUP BY reason` then produces the removal funnel that reviewers usually ask for. See [`sql/01_data_prep.sql`](../sql/01_data_prep.sql).
2. **Detect cross-platform duplicates with a hash.** The same ad often appears on both LinkedIn and Indeed. Hashing `lower(title) | lower(description)` catches most of these in one pass. The hash also shows how much the platforms overlap.
3. **Map roles from the title, not the description.** Descriptions contain a lot of boilerplate. On a sample, description keywords gave the wrong role for about half of the ads. Ordered regex rules applied to the normalised title worked better:

   ```python
   RULES = [  # first match wins, so the order of the rules matters
       ("OUT",            r"\bbusiness (systems |process )?analyst\b|\brecruit\w*|\blecturer\b"),
       ("Data Scientist", r"\bdata scien\w*"),
       ("ML Engineer",    r"\bmachine learning\b|\bmlops\b|\bai engineer\b|\bnlp\b|\bllms?\b"),
       ("Data Engineer",  r"\bdata engineer\w*|\banalytics engineer\w*|\betl\b"),
       # ...
   ]
   ```
   Titles that match no rule go to a small REVIEW queue. Titles that are still unclear after review are marked OUT, so the in-scope counts are a conservative lower bound.
4. **Assign sector to the company, not the posting.** Compute it per company, using a robust key: `companyId`, else `companyUrl`, else `companyName`. Placeholder IDs such as `0` need to be excluded. Raw labels are mapped to 11 sector groups with keyword rules, and only the leftovers go to an LLM.
5. **Write new tables and never overwrite old ones.** Name them `Jobs_Step2`, `Jobs_Step3_v2`, and so on. Every number in the thesis can then be traced back to a table.

## Output schema (simplified)

| column | example |
|---|---|
| `jobKey` | `LinkedIn\|3812345` (= `scrapeSource\|Id`) |
| `title`, `descriptionClean` | job title, cleaned text |
| `role` | `Data Engineer` |
| `experienceLevel` | `Entry` · `Mid` · `Senior` · `Lead` |
| `companySector` | `Financial Services & Insurance` |
| `country` | `United Kingdom` |

Synthetic rows are in [`examples/sample_postings.jsonl`](../examples/sample_postings.jsonl).

---

### Key takeaways
- Clean data mostly comes down to traceability. Every number should lead back to a table.
- Title-based rules work better than description keywords for role mapping.
- To run it: `sql/00_schema.sql`, then `sql/01_data_prep.sql`.

**Next chapter: [LLM skill extraction](02-llm-skill-extraction.md)**
