# Examples (all synthetic)

Every file here was **written for this repo**: the companies, postings and numbers are fictional. They show the **format** of each step's input and output, so you can understand the pipeline without access to the original data.

| File | Step | What it shows |
|---|---|---|
| `sample_postings.jsonl` | input | 3 fictional postings (one row of `Jobs_Final` each) |
| `batch_request.jsonl` | 2 | one line of an Azure Batch API input file |
| `extraction_output.jsonl` | 2 | teacher LLM output: skill, type, level, level_source, requirement, evidence, grounding |
| `esco_rerank.jsonl` | 3 | the LLM re-ranker picking from 5 ESCO candidates (including `broader` and `none`) |
| `train_example.jsonl` | 5 | one chat example for QLoRA (with context dropout: seniority/industry = "Not given") |
| `judge_verdicts.jsonl` | 4 | pairwise judge records over two passes: one consistent win and one tie caused by position bias |
| `ontology_edges.csv` | 6 | the edge types of the ontology graph (shares are illustrative, not results) |

> The ESCO URIs ending in `EXAMPLE-…` are placeholders, not real ESCO concepts.
