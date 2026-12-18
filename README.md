<div align="center">

# 🧭 LLM Job–Skill Ontology

### A fine-tuned Skill-Extraction Engine for job postings: built with teacher LLM labels, distillation and QLoRA, and evaluated against a general LLM and a static taxonomy

[![License: MIT](https://img.shields.io/badge/code-MIT-156082.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-4E91F0.svg)](LICENSE-docs)
![Python](https://img.shields.io/badge/python-3.11-1F1F1F.svg)
![Azure AI Foundry](https://img.shields.io/badge/Azure-AI%20Foundry-0078D4.svg)
![Llama 3.1 8B](https://img.shields.io/badge/student-Llama--3.1--8B%20QLoRA-E97132.svg)
![ESCO](https://img.shields.io/badge/taxonomy-ESCO%20v1.2-8E5CD9.svg)

</div>

---

> **What this is.** I built this as part of my PhD in IT Management. It is a **Skill-Extraction Engine**: a small, fine-tuned open model (Llama-3.1-8B, QLoRA) that reads a job posting and returns its **skills, proficiency levels, required/preferred status and verbatim evidence**. It runs locally, with no API cost. A large LLM labels the postings once as a *teacher*, and the engine learns from those labels. On Data Science roles, the engine **doubles the F1 of a general LLM** and far exceeds a static taxonomy (ESCO, used here only as a starting point and baseline). Its outputs are aggregated into an industry-aware skills graph.
>
> **What this is not.** This is not a dump of thousands of lines of thesis code. It is the **story and the recipe**: the design decisions, the prompts, condensed code for each stage, and synthetic examples you can learn from and reuse.

<p align="center"><img src="assets/pipeline.png" width="100%" alt="End-to-end pipeline"></p>

## ✨ Why this might interest you

| If you are… | You will find… |
|---|---|
| **An ML / NLP engineer** | A production-style **LLM extraction pipeline** with strict JSON schemas, evidence grounding, the Batch API, and a **teacher → student distillation** to an 8B model on a free GPU |
| **A researcher** | A **6-layer evaluation design with no human raters**: a public benchmark, calibrated LLM judges, position-swapped pairwise judging, and validity tests |
| **An HR-tech / people-analytics person** | A way to turn raw postings into a **skills graph per role × industry**, able to surface **emerging skills** that static taxonomies miss |
| **New to Azure AI Foundry** | A [step-by-step guide](docs/03-azure-ai-foundry.md) to deploy a model on **ai.azure.com** and call it from Python, including Batch jobs and cost control |

## 🗺️ The journey, step by step

| # | Stage | The key idea | Read |
|---|---|---|---|
| 1 | **Data preparation** | 3 job boards × 4 countries → one clean table; no row deleted, every removal logged | [docs/01](docs/01-data-preparation.md) |
| 2 | **LLM skill extraction** | Prompt + strict JSON schema + verbatim evidence quote; 2 pilot rounds before the full Batch run | [docs/02](docs/02-llm-skill-extraction.md) |
| ☁️ | **Azure AI Foundry guide** | From `ai.azure.com` to a working Python call in about 15 minutes | [docs/03](docs/03-azure-ai-foundry.md) |
| 3 | **ESCO linking** | Embeddings find 5 candidates; a cheap LLM picks *exact / close / broader / none* | [docs/04](docs/04-esco-linking.md) |
| 4 | **Industry-aware ontology** | Role → skill and role × industry → skill edges, tested with a permutation test | [docs/05](docs/05-ontology.md) |
| 5 | **Distillation + QLoRA + Ollama** | One paid labelling run → a local 8B model with no further API cost | [docs/06](docs/06-distillation-qlora-ollama.md) |
| 6 | **Evaluation without humans** | Validate the instruments on human gold first, then use them on your own data | [docs/07](docs/07-evaluation-without-humans.md) |
| 💡 | **Lessons learned** | What I would do the same way and what I would change | [docs/08](docs/08-lessons-learned.md) |
| 📊 | **Results** | F1 explained, model vs base vs ESCO, ontology size, judge verdicts | [docs/09](docs/09-results.md) |

## 🧱 Tech stack

`Python` · `pandas` · `SQL Server` · `OpenAI SDK on Azure AI Foundry` (GPT-5.4-mini as teacher, Batch API, embeddings) · `Claude Sonnet 5` + `DeepSeek-V4-Pro` as judges · `Unsloth` + `TRL` (QLoRA) · `Kaggle T4 GPU` · `llama.cpp / GGUF` · `Ollama` · `networkx` / `GraphML` (Gephi) · `ESCO v1.2`

## 📂 Repository map

```
├── docs/                 # 9 chapters: the step-by-step guide (start here)
├── sql/                  # step 0: table schema + cleaning / de-duplication
│   ├── 00_schema.sql
│   └── 01_data_prep.sql
├── src/                  # steps 1-6, numbered in run order (see src/README.md)
│   ├── prompts.py              # shared: prompt + JSON schema + evidence check
│   ├── 01_extract_skills.py    # teacher LLM extraction (pilot or Batch API)
│   ├── 02_link_esco.py         # embedding retrieval + LLM re-ranking
│   ├── 03_build_ontology.py    # role / industry / skill graph + permutation test
│   ├── 04_build_dataset.py     # teacher labels → chat JSONL for fine-tuning
│   ├── 05_train_qlora.py       # Unsloth QLoRA on Llama-3.1-8B (Kaggle)
│   └── 06_judge_pairwise.py    # blind A/B judging with position swap
├── examples/             # SYNTHETIC JSONL/CSV samples showing every data format
├── deploy/Modelfile      # Ollama recipe for the fine-tuned GGUF
└── assets/               # figures
```

## 🚀 Quick start (5 minutes, using the synthetic samples)

```bash
git clone https://github.com/BobTorabi/llm-job-skills-ontology.git
cd llm-job-skills-ontology
pip install -r requirements.txt
cp .env.example .env          # add your Azure AI Foundry endpoint + key

# 1) extract skills from the 3 synthetic postings (3 small API calls)
python src/01_extract_skills.py --input examples/sample_postings.jsonl --out out/skills.jsonl

# 2) build a small ontology graph from the synthetic extraction output (no API)
python src/03_build_ontology.py --skills examples/extraction_output.jsonl
```

> 💡 No Azure account? You can still read every input and output format in [`examples/`](examples/).

## 🔒 About the data and the results

- **No real postings are shared.** The original scraped postings cannot be redistributed under the job boards' terms of use, so every example in this repo is **synthetic**: realistic, but written for this repo.
- **Results are public.** Scores, the ontology's size and the judges' verdicts are explained step by step in [Chapter 9 · Results](docs/09-results.md).

## 🤝 Contributing

Questions, fixes and ideas are welcome.

- **Start here:** the [Roadmap](https://github.com/BobTorabi/llm-job-skills-ontology/issues/2) lists planned work, and [`good first issue`](https://github.com/BobTorabi/llm-job-skills-ontology/labels/good%20first%20issue) lists small tasks.
- **Ask or suggest:** [Discussions](https://github.com/BobTorabi/llm-job-skills-ontology/discussions). Suggested prompt changes go there too.
- **Report or propose:** [Issues](https://github.com/BobTorabi/llm-job-skills-ontology/issues).
- **Read first:** [CONTRIBUTING](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md) and the [security policy](SECURITY.md).

## 🎓 Academic context

This repo comes from my PhD research on **Skills Intelligence**, which follows the **Design Science Research** methodology (Peffers et al., 2007; Hevner et al., 2004). The research question in short: *how can a job–skill ontology be built from labour-market data with machine learning, and kept up to date?*

If you use ideas or code from this repo, please cite it (see [`CITATION.cff`](CITATION.cff)).

## 👤 Author

**Bob (Babak) Boutorabi**: PhD candidate in IT Management, working on skills intelligence, LLM applications and data products.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-bob--boutorabi-0A66C2?logo=linkedin)](https://www.linkedin.com/in/bob-boutorabi/)

If this repo gave you an idea, I'd love to hear about it. Open an issue, start a discussion or message me on LinkedIn. **A ⭐ helps other people find it.**

## 📜 License

Code: [MIT](LICENSE) · Documentation and figures: [CC BY 4.0](LICENSE-docs)
