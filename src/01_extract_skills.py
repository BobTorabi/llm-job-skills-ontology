"""Skill extraction: direct calls for a pilot, or Azure Batch API files for the full run.

PURPOSE
  pilot :  python src/01_extract_skills.py --input examples/sample_postings.jsonl --out out/skills.jsonl
  batch :  python src/01_extract_skills.py --input postings.jsonl --make-batch out/batch      (writes JSONL parts to upload)
Each result line = {"jobKey", "model", "prompt_version", "skills": [...]} + grounding status per skill.
Results are appended and cached: re-running skips postings already done (a crash costs nothing).
"""
import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from prompts import PROMPT_VERSION, build_body, grounding

load_dotenv()
DEPLOY = os.getenv("EXTRACTOR_DEPLOYMENT", "extractor")


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_pilot(postings, out_path):
    client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=os.environ["AZURE_OPENAI_API_KEY"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = {r["jobKey"] for r in read_jsonl(out_path)} if out_path.exists() else set()
    with open(out_path, "a", encoding="utf-8") as f:
        for p in postings:
            if p["jobKey"] in done:
                continue
            r = client.chat.completions.create(**build_body(DEPLOY, p["title"], p["description"]))
            skills = json.loads(r.choices[0].message.content)["skills"]
            for s in skills:                                   # evidence check, in code
                s["grounded"], s["grounding_score"] = grounding(s["evidence_quote"], p["description"])
            f.write(json.dumps({"jobKey": p["jobKey"], "model": DEPLOY, "prompt_version": PROMPT_VERSION,
                                "skills": skills}, ensure_ascii=False) + "\n")
            print(f"{p['jobKey']}: {len(skills)} skills")


def make_batch_files(postings, prefix, part_size=800):
    """One line per posting; custom_id = jobKey is how results are matched back later."""
    prefix.parent.mkdir(parents=True, exist_ok=True)
    for n, start in enumerate(range(0, len(postings), part_size), 1):
        path = Path(f"{prefix}_part{n:02d}.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for p in postings[start:start + part_size]:
                f.write(json.dumps({"custom_id": p["jobKey"], "method": "POST", "url": "/chat/completions",
                                    "body": build_body(DEPLOY, p["title"], p["description"])}) + "\n")
        print("written", path)
    # next: client.files.create(purpose="batch") + client.batches.create(...)  -> see docs/03-azure-ai-foundry.md


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default="out/skills.jsonl")
    ap.add_argument("--make-batch", help="prefix for Batch API input files instead of direct calls")
    a = ap.parse_args()
    data = read_jsonl(a.input)
    if a.make_batch:
        make_batch_files(data, Path(a.make_batch))
    else:
        run_pilot(data, Path(a.out))
