<div align="center">

# LLM Job–Skill Ontology

### Skill extraction from job postings with a fine-tuned local model, distilled from a teacher LLM and compared with a general LLM and ESCO

[![License: MIT](https://img.shields.io/badge/code-MIT-156082.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-4E91F0.svg)](LICENSE-docs)
![Python](https://img.shields.io/badge/python-3.11-1F1F1F.svg)
![Azure AI Foundry](https://img.shields.io/badge/Azure-AI%20Foundry-0078D4.svg)
![Llama 3.1 8B](https://img.shields.io/badge/student-Llama--3.1--8B%20QLoRA-E97132.svg)
![ESCO](https://img.shields.io/badge/taxonomy-ESCO%20v1.2-8E5CD9.svg)

</div>

---

This repository comes from my PhD work in IT Management. It describes a skill-extraction system that reads a job posting and returns the skills it asks for, with a proficiency level, whether each skill is required or preferred, and a verbatim quote from the posting as evidence.

A large LLM labels a sample of postings once, acting as a *teacher*. An 8B open model (Llama-3.1-8B, fine-tuned with QLoRA) learns from those labels and then runs locally, with no per-request API cost. On Data Science postings, the fine-tuned model reaches an F1 of 0.65 against the teacher's labels, compared with 0.30 for the same base model without fine-tuning. ESCO, a static skills taxonomy, scores 0.05 on the same task. The extracted skills are then aggregated into a skills graph per role and per industry.

This is not the full thesis code. It is the method, the prompts, short annotated code for each stage, and synthetic examples you can run and adapt.

<p align="center"><img src="assets/pipeline.png" width="100%" alt="End-to-end pipeline"></p>

## Who this is for

| If you are… | You will find… |
|---|---|
| An ML or NLP engineer | An LLM extraction pipeline with strict JSON schemas, evidence checks, the Azure Batch API, and distillation of a teacher model into an 8B student that runs on a free GPU |
| A researcher | An evaluation design that uses no human raters: a public benchmark, calibrated LLM judges, position-swapped pairwise judging, and validity checks |
| Working in HR tech or people analytics | A way to turn postings into a skills graph per role and industry, which can show skills that a static taxonomy does not yet contain |
| New to Azure AI Foundry | A [step-by-step guide](docs/03-azure-ai-foundry.md) to deploying a model on ai.azure.com and calling it from Python, including batch jobs and cost control |

## The pipeline

| # | Stage | Summary | Read |
|---|---|---|---|
| 1 | Data preparation | Three job boards and four countries merged into one table. No rows are deleted; every removal is logged. | [docs/01](docs/01-data-preparation.md) |
| 2 | LLM skill extraction | A prompt, a strict JSON schema and a verbatim evidence quote. Two pilot rounds before the full run. | [docs/02](docs/02-llm-skill-extraction.md) |
| A | Azure AI Foundry guide | From the portal to a working Python call | [docs/03](docs/03-azure-ai-foundry.md) |
| 3 | ESCO linking | Embeddings propose five candidates; a small LLM decides whether each is exact, close, broader, or none. | [docs/04](docs/04-esco-linking.md) |
| 4 | Industry-aware ontology | Role → skill and role × industry → skill edges, tested with a permutation test | [docs/05](docs/05-ontology.md) |
| 5 | Distillation, QLoRA and Ollama | One paid labelling run, then a local 8B model with no further API cost | [docs/06](docs/06-distillation-qlora-ollama.md) |
| 6 | Evaluation without humans | Check the instruments against human gold labels first, then use them on your own data | [docs/07](docs/07-evaluation-without-humans.md) |
| - | Lessons learned | What I would repeat and what I would change | [docs/08](docs/08-lessons-learned.md) |
| - | Results | F1 explained, model vs base vs ESCO, ontology size, judge verdicts | [docs/09](docs/09-results.md) |

## Tech stack

`Python` · `pandas` · `SQL Server` · `OpenAI SDK on Azure AI Foundry` (GPT-5.4-mini as teacher, Batch API, embeddings) · `Claude Sonnet 5` and `DeepSeek-V4-Pro` as judges · `Unsloth` and `TRL` (QLoRA) · `Kaggle T4 GPU` · `llama.cpp / GGUF` · `Ollama` · `networkx` / `GraphML` (Gephi) · `ESCO v1.2`

## Repository map

```
├── docs/                 # 9 chapters, in reading order
├── sql/                  # step 0: table schema and cleaning / de-duplication
│   ├── 00_schema.sql
│   └── 01_data_prep.sql
├── src/                  # steps 1–6, numbered in run order (see src/README.md)
│   ├── prompts.py              # shared prompt, JSON schema and evidence check
│   ├── 01_extract_skills.py    # teacher extraction (pilot or Batch API)
│   ├── 02_link_esco.py         # embedding retrieval and LLM re-ranking
│   ├── 03_build_ontology.py    # role, industry and skill graph, permutation test
│   ├── 04_build_dataset.py     # teacher labels → chat JSONL for fine-tuning
│   ├── 05_train_qlora.py       # Unsloth QLoRA on Llama-3.1-8B (Kaggle)
│   └── 06_judge_pairwise.py    # blind A/B judging with position swap
├── examples/             # synthetic JSONL and CSV files showing every format
├── deploy/Modelfile      # Ollama recipe for the fine-tuned GGUF
└── assets/               # figures
```

## Quick start

This runs on the synthetic samples and takes about five minutes.

```bash
git clone https://github.com/BobTorabi/llm-job-skills-ontology.git
cd llm-job-skills-ontology
pip install -r requirements.txt
cp .env.example .env          # add your Azure AI Foundry endpoint and key

# 1) extract skills from the three synthetic postings (three small API calls)
python src/01_extract_skills.py --input examples/sample_postings.jsonl --out out/skills.jsonl

# 2) build a small ontology graph from the synthetic extraction output (no API calls)
python src/03_build_ontology.py --skills examples/extraction_output.jsonl
```

No Azure account? You can still read every input and output format in [`examples/`](examples/).

## About the data and results

- **No real postings are included.** The scraped postings cannot be redistributed under the job boards' terms of use. Every example in this repository is synthetic: realistic in form, but written for this repo.
- **The results are public.** Scores, ontology size and judge verdicts are explained step by step in [Chapter 9 · Results](docs/09-results.md).

## Contributing

Questions, fixes and ideas are welcome.

- **Where to start:** the [roadmap](https://github.com/BobTorabi/llm-job-skills-ontology/issues/2) lists planned work, and the [`good first issue`](https://github.com/BobTorabi/llm-job-skills-ontology/labels/good%20first%20issue) label marks small tasks.
- **Questions and suggestions:** use [Discussions](https://github.com/BobTorabi/llm-job-skills-ontology/discussions). Suggested prompt changes go there too.
- **Bug reports and proposals:** use [Issues](https://github.com/BobTorabi/llm-job-skills-ontology/issues).
- **Before you contribute:** read [CONTRIBUTING](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md) and the [security policy](SECURITY.md).

## Academic context

This repository comes from my PhD research on skills intelligence, which follows the Design Science Research methodology (Peffers et al., 2007; Hevner et al., 2004). The research question, in short: how can a job–skill ontology be built from labour-market data with machine learning, and how can it be kept up to date?

If you use ideas or code from this repository, please cite it. See [`CITATION.cff`](CITATION.cff).

## Author

**Bob (Babak) Boutorabi** is a PhD candidate in IT Management. His work covers skills intelligence, LLM applications and data products.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-bob--boutorabi-0A66C2?logo=linkedin)](https://www.linkedin.com/in/bob-boutorabi/)

If this repository is useful to you, I would like to hear how. You can open an issue, start a discussion or message me on LinkedIn.

## License

Code: [MIT](LICENSE). Documentation and figures: [CC BY 4.0](LICENSE-docs).
