# Chapter 1 · Data preparation: from raw scrapes to one clean table

[← README](../README.md) · Chapter 1 of 9 · [Home](../README.md)

> 🎯 **In this chapter you will learn**
> - how to merge several job boards into one clean, traceable table
> - why you should log removals instead of deleting rows
> - how a simple hash finds the same ad posted on different sites

## The goal
Turn job postings scraped from **Indeed, Glassdoor and LinkedIn** in **Australia, Canada, the UK and the US** into a single analytical table with one clean row per real job ad. The scope is **5 data roles**: Data Scientist, Data Analyst, Data Engineer, ML Engineer and BI Analyst.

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

1. **Never delete; log instead.** Every removed row goes to `Excluded(rowKey, reason)`. One `GROUP BY reason` then gives you the *removal funnel* table that reviewers always ask for. → [`sql/01_data_prep.sql`](../sql/01_data_prep.sql)
2. **Detect cross-platform duplicates with a hash.** The same ad often appears on LinkedIn *and* Indeed. Hashing `lower(title) | lower(description)` catches it in one pass. A side benefit: the hash shows how much the platforms overlap.
3. **Map roles from the title, not the description.** Descriptions are full of boilerplate. On a sample, description keywords gave the wrong role for about half the ads. Ordered regex rules on the normalised title work well:

   ```python
   RULES = [  # first match wins → the order of the rules matters
       ("OUT",            r"\bbusiness (systems |process )?analyst\b|\brecruit\w*|\blecturer\b"),
       ("Data Scientist", r"\bdata scien\w*"),
       ("ML Engineer",    r"\bmachine learning\b|\bmlops\b|\bai engineer\b|\bnlp\b|\bllms?\b"),
       ("Data Engineer",  r"\bdata engineer\w*|\banalytics engineer\w*|\betl\b"),
       # ...
   ]
   ```
   Titles that match no rule go to a small **REVIEW** queue. Titles still unclear after review are marked **OUT**, so in-scope counts are a conservative lower bound.
4. **Sector belongs to the company, not the posting.** Compute it per company, with a robust key (`companyId` → else `companyUrl` → else `companyName`; watch out for placeholder ids like `0`). Map raw labels to 11 sector groups with keyword rules, and send only the leftovers to an LLM.
5. **Write new tables; never overwrite.** Name them `Jobs_Step2`, `Jobs_Step3_v2`, … Every number in the thesis can then be traced to a table.

## Output schema (simplified)

| column | example |
|---|---|
| `jobKey` | `LinkedIn\|3812345` (= `scrapeSource\|Id`) |
| `title`, `descriptionClean` | job title, cleaned text |
| `role` | `Data Engineer` |
| `experienceLevel` | `Entry` · `Mid` · `Senior` · `Lead` |
| `companySector` | `Financial Services & Insurance` |
| `country` | `United Kingdom` |

See [`examples/sample_postings.jsonl`](../examples/sample_postings.jsonl) for synthetic rows.

---

### ✅ Key takeaways
- Clean data is mostly a matter of **traceability**: every number should lead back to a table.
- Title-based rules beat description keywords for role mapping.
- Run it yourself: `sql/00_schema.sql` then `sql/01_data_prep.sql`.

**Next chapter → [LLM skill extraction](02-llm-skill-extraction.md)**
