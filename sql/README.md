# SQL: database schema and data preparation

Run the files in this order:

| File | What it does |
|---|---|
| `00_schema.sql` | Creates all tables of the pipeline, with a comment on every column |
| `01_data_prep.sql` | Cleans and de-duplicates `Jobs_Work` and logs every removal in `Excluded` |

## How the tables connect

```mermaid
erDiagram
    Jobs_Work ||--o| Excluded : "removed rows (with reason)"
    Jobs_Work ||--o| Jobs_Final : "clean rows"
    Jobs_Final ||--o{ JobSkills : "jobKey = scrapeSource|Id"
    JobSkills }o--|| SkillEscoLink : "skill_canon"
    JobSkills }o--o{ Onto_RoleSkill : "aggregated by role"
    JobSkills }o--o{ Onto_RoleIndustrySkill : "aggregated by role x industry"
```

A synthetic row of `Jobs_Final` is in [`examples/sample_postings.jsonl`](../examples/sample_postings.jsonl). Synthetic `JobSkills` rows are in [`examples/extraction_output.jsonl`](../examples/extraction_output.jsonl).
