# Chapter 6 · Distillation: a free local model that does the teacher's job

[← Industry-aware ontology](05-ontology.md) · Chapter 6 of 9 · [Home](../README.md)

**In this chapter**
- what knowledge distillation is and why it saves money
- how to build a fine-tuning dataset that does not leak information between splits
- how to fine-tune an 8B model on a free GPU and serve it on a CPU

## The idea
Paying a large API model every time new postings arrive does not scale, and it sends the data to a third party. So the large model is used once, as a teacher. Its grounded labels then train a small open student: Llama-3.1-8B-Instruct with QLoRA, on a free Kaggle T4 GPU. The student is quantised and served by Ollama on an ordinary CPU server.

```mermaid
flowchart LR
    T[Teacher LLM<br/>labels once]:::h --> L[Grounded labels] --> D[Chat JSONL<br/>train / val / test]
    D --> Q[QLoRA<br/>Kaggle T4, free]
    Q --> A[LoRA adapter]:::c --> G[Merge + GGUF q4_k_m] --> O[(Ollama on CPU<br/>no API cost)]:::db
    classDef h fill:#4E91F0,color:#fff,stroke:#4E91F0;
    classDef c fill:#156082,color:#fff,stroke:#156082;
    classDef db fill:#C097F8,stroke:#8E5CD9,color:#1F1F1F;
```

## Building the dataset: four details that matter

| Detail | Why |
|---|---|
| Keep only grounded teacher labels | The student should not learn the teacher's hallucinations. |
| Split by company (80 / 10 / 10) | Companies reuse boilerplate across their ads. A random split would leak that boilerplate into the test set. |
| Context dropout: hide seniority and industry in 30% of training examples | The model learns to use context when it is given, and to cope when it is not. An ablation later measures the effect. |
| Order skills by the position of their evidence in the text, and keep quotes to 12 words or fewer | The target becomes predictable and short, which means fewer tokens and less to memorise. |

A synthetic training example is in [`examples/train_example.jsonl`](../examples/train_example.jsonl). It uses the ordinary chat format that Unsloth and TRL read directly:

```json
{"messages": [
  {"role": "system", "content": "You are an expert in Data Science job analysis… Answer only with JSON."},
  {"role": "user", "content": "Title: Data Engineer\nSeniority: Mid\nIndustry: Retail\nCountry: Canada\n\nPosting:\n…"},
  {"role": "assistant", "content": "{\"skills\": [{\"skill\": \"python\", \"type\": \"tool\", …}]}"}]}
```

## Training recipe (fits a 16 GB T4)

| Setting | Value |
|---|---|
| Base model | `unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit` |
| LoRA | r = 16, α = 16, all attention and MLP projections |
| Sequence length | 4096. The roughly 5% of longer examples are dropped, so no answer is cut off. |
| Batch | 1, with gradient accumulation of 8 |
| Learning rate and schedule | 2e-4, linear, 20 warm-up steps, AdamW 8-bit |
| Epochs | 1. One round was enough for a task that is mostly format plus domain knowledge, and it was cheaper. |
| Loss | Computed on the assistant answer only (`train_on_responses_only`) |

Tip: run `MAX_STEPS = 30` first to measure the minutes per step and estimate the full epoch. Kaggle sessions time out, so save checkpoints and use `resume_from_checkpoint=True`.

Code: [`src/05_train_qlora.py`](../src/05_train_qlora.py)

## Serving it locally
1. Load the base model and the adapter, then run `save_pretrained_gguf(..., quantization_method="q4_k_m")`. The result is about 5 GB.
2. Write a [`Modelfile`](../deploy/Modelfile) with the Llama-3.1 chat template, the same system prompt used in training, `temperature 0` and a large `num_ctx`.
3. Run `ollama create skills-extractor -f Modelfile`, then call `http://localhost:11434/api/chat` with `"format": "json"`.

## How the student is evaluated
On the held-out test companies, three systems are compared against the teacher labels: the fine-tuned student, the base Llama model with the same prompt, and the static ESCO occupation profile. The metrics are micro P, R and F1, level accuracy, valid-JSON rate and grounding rate. A paired Wilcoxon test is run on per-posting F1. Blind pairwise judges give a second check that does not depend on the teacher (see [Evaluation](07-evaluation-without-humans.md)).

---

### Key takeaways
- Pay the large model once, then run a small model at no cost.
- Split by company, and train on the answer only.
- To run it: `src/04_build_dataset.py`, then `src/05_train_qlora.py` on Kaggle, then `deploy/Modelfile`.

**Next chapter: [Evaluation without humans](07-evaluation-without-humans.md)**
