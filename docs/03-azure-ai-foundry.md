# Chapter 3 · Azure AI Foundry: from zero to a working Python call

[← LLM skill extraction](02-llm-skill-extraction.md) · Chapter 3 of 9 · [Home](../README.md)

> 🎯 **In this chapter you will learn**
> - how to create a project and deploy a model on ai.azure.com
> - how to call it from Python with the standard OpenAI SDK
> - how to run cheap Batch jobs and keep costs under control

This project's teacher model, embedding model and LLM judges all ran on **Azure AI Foundry** (`ai.azure.com`). This page is the short guide I wish I had on day one.

> ⚠️ Azure portal screens change often. The menu names below match late 2026. If a button has moved, search for it by name in the portal.

```mermaid
flowchart LR
    A[ai.azure.com<br/>sign in] --> B[Create project] --> C[Model catalog<br/>Deploy] --> D[Deployment<br/>name + type]
    D --> E[Endpoint + key<br/>→ .env]:::core --> F[Python<br/>OpenAI SDK]
    D -.-> G[Quota + cost<br/>monitoring]:::warn
    classDef core fill:#156082,color:#fff,stroke:#156082;
    classDef warn fill:#FBE3D6,stroke:#E97132,color:#1F1F1F;
```

## Step 1: Create a project
1. Go to **https://ai.azure.com** and sign in with an account that has an Azure subscription. Students can use *Azure for Students* credit.
2. Click **+ Create project**. Choose a name, a **resource group** and a **region**. The region decides which models and how much quota you get; *East US 2* and *Sweden Central* usually have the widest catalog.

## Step 2: Deploy a model
1. In the project, open **Model catalog** and search for the model (for example `gpt-5.4-mini`, `text-embedding-3-large`, or a partner model such as Claude or DeepSeek).
2. Click **Deploy** and pick the deployment type:
   - **Standard / Global Standard**: real-time calls. Use it for pilots, judges and re-ranking.
   - **Global Batch**: about 50% cheaper, results within 24 hours. Use it for the full extraction run.
3. Give the deployment a short **name**, for example `extractor`. Your code uses the deployment name, not the model name.

## Step 3: Copy the endpoint and key
Open **Models + endpoints** → your deployment and copy the **Target URI / endpoint** and the **Key** into a local `.env` (never commit it):

```bash
AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com/openai/v1/
AZURE_OPENAI_API_KEY=<your-key>
EXTRACTOR_DEPLOYMENT=extractor
```

## Step 4: Call it from Python
The `/openai/v1/` endpoint works with the **standard OpenAI SDK**, so no Azure-specific client is needed:

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=os.environ["AZURE_OPENAI_API_KEY"])
r = client.chat.completions.create(
    model=os.environ["EXTRACTOR_DEPLOYMENT"],          # the deployment name
    messages=[{"role": "user", "content": "Reply with the word OK."}])
print(r.choices[0].message.content)
```

## Step 5: Run a Batch job
```python
f = client.files.create(file=open("batch_in_part01.jsonl", "rb"), purpose="batch")
b = client.batches.create(input_file_id=f.id, endpoint="/chat/completions", completion_window="24h")
# later…
b = client.batches.retrieve(b.id)        # status: validating → in_progress → completed
out = client.files.content(b.output_file_id).text   # one JSON result per line
```
Each input line looks like [`examples/batch_request.jsonl`](../examples/batch_request.jsonl). Its `custom_id` (we use the `jobKey`) is how you match results back to postings.

## Step 6: Partner models as judges
Claude and DeepSeek deployments in Foundry have their own endpoints:
- **DeepSeek** works through the same OpenAI SDK, pointed at its endpoint.
- **Claude** can be called with a plain HTTP `POST` to `<endpoint>/v1/messages` (Anthropic Messages format), so no extra package is needed.

## Cost and quota checklist ✅
- [ ] Test on **1 item**, then **20**, then run everything.
- [ ] Prefer **Batch** for anything above a few hundred calls.
- [ ] Use **low reasoning effort** for extraction; save higher effort for hard judgments.
- [ ] Cache every response to disk, so re-running a notebook never pays twice.
- [ ] Check **Quotas** (tokens per minute) before a big run, and set a **budget alert** in *Cost Management*.

---

### ✅ Key takeaways
- Your code talks to a **deployment name**, not a model name.
- Use Batch for anything large: about half the price and no rate-limit headaches.
- Test on 1 item, then 20, then everything.

**Next chapter → [ESCO linking](04-esco-linking.md)**
