# Chapter 3 · Azure AI Foundry: from zero to a working Python call

[← LLM skill extraction](02-llm-skill-extraction.md) · Chapter 3 of 9 · [Home](../README.md)

> 🎯 **In this chapter you will learn**
> - how to create a project and deploy a model on ai.azure.com
> - how to call it from Python with the standard OpenAI SDK
> - what a JSONL batch file looks like, line by line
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

## Step 5: Ask for structured JSON (so you never parse free text)
Add a **JSON schema** to the call. With `strict: True`, the model can only answer in that exact shape:

```python
schema = {"type": "object", "additionalProperties": False, "required": ["skills"],
          "properties": {"skills": {"type": "array", "items": {"type": "string"}}}}

r = client.chat.completions.create(
    model=os.environ["EXTRACTOR_DEPLOYMENT"],
    messages=[{"role": "user", "content": "List the skills in: 'We need strong Python and SQL.'"}],
    response_format={"type": "json_schema",
                     "json_schema": {"name": "skills", "schema": schema, "strict": True}})
print(r.choices[0].message.content)        # → {"skills": ["Python", "SQL"]}
```

## Step 6: Run thousands of calls with the Batch API

Direct calls are fine for 20 postings. For thousands, the **Batch API** is better: you upload **one file with all requests**, Azure processes them in the background, and you download **one file with all answers**. It costs about half as much and has no rate-limit juggling.

### 6.1 What is a JSONL file?
**JSONL** (JSON Lines) is a text file with **one complete JSON object per line**. There are no commas between lines and no surrounding `[ ]`. A batch input file with three postings looks like this when opened in a text editor (lines shortened here):

```text
{"custom_id": "LinkedIn|1001", "method": "POST", "url": "/chat/completions", "body": {"model": "extractor-batch", "messages": [...]}}
{"custom_id": "Indeed|2002",   "method": "POST", "url": "/chat/completions", "body": {"model": "extractor-batch", "messages": [...]}}
{"custom_id": "Glassdoor|3003","method": "POST", "url": "/chat/completions", "body": {"model": "extractor-batch", "messages": [...]}}
```

### 6.2 One input line, unfolded
Here is the first line from above, pretty-printed and annotated. In the real file it sits on **one line**.

```jsonc
{
  "custom_id": "LinkedIn|1001",          // YOUR id → used to match the answer back to the posting
  "method": "POST",
  "url": "/chat/completions",            // which API to call
  "body": {                              // exactly what you would send in a normal call
    "model": "extractor-batch",          // the deployment name (type: Global Batch)
    "messages": [
      {"role": "system", "content": "You are an expert labour-market analyst. Extract the skills ..."},
      {"role": "user",   "content": "JOB TITLE: Data Analyst\n\nJOB POSTING:\nWe need strong SQL ..."}
    ],
    "response_format": {"type": "json_schema", "json_schema": {"name": "job_skills", "strict": true, "schema": {"...": "..."}}},
    "max_completion_tokens": 8000
  }
}
```

### 6.3 One output line, unfolded
Azure returns a JSONL file with one line per request, **not necessarily in the same order**, which is why `custom_id` matters:

```jsonc
{
  "custom_id": "LinkedIn|1001",
  "response": {
    "status_code": 200,
    "body": {
      "choices": [{
        "message": {
          "content": "{\"skills\": [{\"skill\": \"SQL\", \"level\": \"Advanced\", \"evidence_quote\": \"strong SQL\"}]}"
        }                                // ↑ the model's answer: a JSON *string*, so json.loads() it
      }],
      "usage": {"prompt_tokens": 1450, "completion_tokens": 610}
    }
  },
  "error": null                          // filled instead of "response" if this line failed
}
```

### 6.4 The life of a batch job

```mermaid
sequenceDiagram
    participant Y as Your script
    participant A as Azure AI Foundry
    Y->>A: 1. upload batch_in.jsonl (purpose = "batch")
    Y->>A: 2. create batch job (input_file_id)
    loop every few minutes
        Y->>A: 3. status?
        A-->>Y: validating → in_progress → completed
    end
    Y->>A: 4. download output_file_id
    A-->>Y: batch_out.jsonl (one answer per line)
    Note over Y: 5. match answers by custom_id, save to CSV / SQL
```

### 6.5 The code, end to end

```python
import json, time

# 1) build the input file: one request per posting
postings = [{"jobKey": "LinkedIn|1001", "title": "Data Analyst", "description": "We need strong SQL ..."}]
with open("batch_in.jsonl", "w", encoding="utf-8") as f:
    for p in postings:
        body = {"model": "extractor-batch",
                "messages": [{"role": "system", "content": "Extract the skills ..."},
                             {"role": "user", "content": f"JOB TITLE: {p['title']}\n\nJOB POSTING:\n{p['description']}"}]}
        f.write(json.dumps({"custom_id": p["jobKey"], "method": "POST",
                            "url": "/chat/completions", "body": body}) + "\n")

# 2) upload + start the job
file = client.files.create(file=open("batch_in.jsonl", "rb"), purpose="batch")
job = client.batches.create(input_file_id=file.id, endpoint="/chat/completions", completion_window="24h")

# 3) wait (you can also close the notebook and check later with the job id)
while (job := client.batches.retrieve(job.id)).status not in ("completed", "failed", "expired", "cancelled"):
    print(job.status, job.request_counts); time.sleep(60)

# 4) download and 5) match answers back to postings by custom_id
results = {}
for line in client.files.content(job.output_file_id).text.splitlines():
    r = json.loads(line)
    results[r["custom_id"]] = json.loads(r["response"]["body"]["choices"][0]["message"]["content"])
print(results["LinkedIn|1001"])
```

The full version, with prompt, schema and file splitting, is in [`src/01_extract_skills.py`](../src/01_extract_skills.py). Synthetic files: [input line](../examples/batch_request.jsonl) · [parsed output](../examples/extraction_output.jsonl).

### 6.6 Common problems
| Symptom | Cause | Fix |
|---|---|---|
| Job fails at *validating* | Wrong deployment type, or `model` in the file ≠ deployment name | Deploy the model as **Global Batch** and use exactly that name |
| *Token limit / quota exceeded* | File too large for your enqueued-token quota | Split into parts of a few hundred lines and submit them one after another |
| Some lines missing in the output | Individual requests failed | Read the error file (`job.error_file_id`), then resubmit only the missing `custom_id`s |
| `json.loads` error on the answer | No schema was used | Add `response_format` with `strict: true` (Step 5) |

## Step 7: Partner models as judges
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
- A batch file is just **one request per line**; `custom_id` brings each answer back to its posting.
- Test on 1 item, then 20, then everything.

**Next chapter → [ESCO linking](04-esco-linking.md)**
