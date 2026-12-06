"""ESCO linking = embedding retrieval (recall) + LLM re-ranking (precision).

PURPOSE: give each canonical skill an ESCO URI and a relation type (exact / close / broader / none).
Inputs : list of canonical skill names + ESCO v1.2 `skills_en.csv` (free download from esco.ec.europa.eu).
Condensed from the thesis notebooks: caching, parallel calls and SQL writing are left out.
"""
import json
import os

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], api_key=os.environ["AZURE_OPENAI_API_KEY"])
EMBED = os.getenv("EMBEDDING_DEPLOYMENT", "embedding")
LLM = os.getenv("RERANK_DEPLOYMENT", "extractor")


def embed(texts):
    vecs = []
    for i in range(0, len(texts), 1000):
        r = client.embeddings.create(model=EMBED, input=texts[i:i + 1000])
        vecs += [d.embedding for d in r.data]
    v = np.array(vecs, dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)          # unit vectors -> dot product = cosine


# 1) ESCO labels: preferred label + every alternative label point to the same concept URI
esco = pd.read_csv("skills_en.csv")
rows = [(r.conceptUri, r.preferredLabel) for r in esco.itertuples()]
rows += [(r.conceptUri, alt.strip()) for r in esco.itertuples() if isinstance(r.altLabels, str)
         for alt in r.altLabels.split("\n") if alt.strip()]
labels = pd.DataFrame(rows, columns=["uri", "label"])
pref = dict(zip(esco.conceptUri, esco.preferredLabel))
desc = dict(zip(esco.conceptUri, esco.description.fillna("")))
E_LAB = embed(labels["label"].tolist())


def top5(skill_vec):
    """Best 5 distinct ESCO concepts for one skill (several labels can point to the same concept)."""
    sims = E_LAB @ skill_vec
    out = []
    for i in np.argsort(-sims):
        uri = labels.uri[i]
        if uri not in [u for u, _ in out]:
            out.append((uri, float(sims[i])))
        if len(out) == 5:
            return out


# 2) LLM re-ranker with a strict schema
SYS = """You link skill phrases from job postings to the ESCO skills taxonomy.
Given a skill phrase and up to 5 ESCO candidates, choose the candidate with the SAME meaning:
- exact: same skill (synonym or spelling variant)
- close: nearly the same skill, small difference in scope or wording
- broader: an ESCO concept that clearly includes the skill as a specific case
- none: no candidate fits. Do not choose a merely related or overlapping skill.
Return choice = candidate number (1-5), or 0 with relation none."""
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["choice", "relation"],
          "properties": {"choice": {"type": "integer", "enum": [0, 1, 2, 3, 4, 5]},
                         "relation": {"type": "string", "enum": ["exact", "close", "broader", "none"]}}}


def rerank(skill, cands):
    msg = f"SKILL: {skill}\nCANDIDATES:\n" + "\n".join(
        f"{i}. {pref[u]} - {desc[u][:200]}" for i, (u, _) in enumerate(cands, 1))
    r = client.chat.completions.create(
        model=LLM, reasoning_effort="low",
        messages=[{"role": "system", "content": SYS}, {"role": "user", "content": msg}],
        response_format={"type": "json_schema", "json_schema": {"name": "esco_link", "schema": SCHEMA, "strict": True}})
    o = json.loads(r.choices[0].message.content)
    if o["relation"] == "none" or o["choice"] == 0:
        return {"skill": skill, "relation": "none", "escoUri": None}
    uri = cands[o["choice"] - 1][0]
    return {"skill": skill, "relation": o["relation"], "escoUri": uri, "escoLabel": pref[uri]}


if __name__ == "__main__":
    skills = ["power bi", "stakeholder management", "dbt", "data modeling"]
    for s, v in zip(skills, embed(skills)):
        print(json.dumps(rerank(s, top5(v))))
