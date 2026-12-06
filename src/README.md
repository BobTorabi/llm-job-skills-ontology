# Code: run in this order

Each script is a short, commented version of the thesis notebooks. The number in the file name is the order in the pipeline.

| # | Script | Input → Output | Where it runs | Chapter |
|---|---|---|---|---|
| 0 | [`../sql/`](../sql/) | raw postings → `Jobs_Final` | SQL Server | [1](../docs/01-data-preparation.md) |
| 1 | `01_extract_skills.py` | postings → skills JSONL (teacher LLM) | laptop + Azure | [2](../docs/02-llm-skill-extraction.md) |
| 2 | `02_link_esco.py` | skill names → ESCO URI + relation | laptop + Azure | [4](../docs/04-esco-linking.md) |
| 3 | `03_build_ontology.py` | skills → role / industry graph (GraphML) | laptop, no API | [5](../docs/05-ontology.md) |
| 4 | `04_build_dataset.py` | teacher labels → train / val / test JSONL | laptop | [6](../docs/06-distillation-qlora-ollama.md) |
| 5 | `05_train_qlora.py` | JSONL → LoRA adapter (Llama-3.1-8B) | Kaggle T4 GPU (free) | [6](../docs/06-distillation-qlora-ollama.md) |
| 6 | `06_judge_pairwise.py` | fine-tuned vs base answers → verdicts | laptop + Azure | [7](../docs/07-evaluation-without-humans.md) |

`prompts.py` is not a step. It is the shared module (prompt, JSON schema, evidence check) that step 1 imports.

```mermaid
flowchart LR
    S[(sql/)] --> A[01 extract] --> B[02 link ESCO] --> C[03 ontology]
    A --> D[04 dataset] --> E[05 train QLoRA] --> F[06 judges]
```
