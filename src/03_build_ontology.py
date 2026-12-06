"""Build the industry-aware job-skill ontology from extracted skills and export it as a graph.

PURPOSE: aggregate (posting -> skill) facts into Role -> Skill and Role x Industry -> Skill edges,
test whether industries really differ (permutation test), and write CSV + GraphML (opens in Gephi).

Try it offline:  python src/03_build_ontology.py --skills examples/extraction_output.jsonl
(the synthetic file is tiny, so thresholds are lowered with --min-postings 1 by default here)
"""
import argparse
import json
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

LEVEL = {"Basic": 1, "Intermediate": 2, "Advanced": 3, "Expert": 4}


def load(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        for s in r["skills"]:
            if s.get("grounded", "exact") != "none":
                rows.append({"jobKey": r["jobKey"], "role": r["role"], "industry": r.get("industry"),
                             "skill": s["skill"].lower(), "type": s["type"], "level": LEVEL[s["level"]],
                             "required": s["requirement"] == "required", "escoUri": s.get("escoUri")})
    return pd.DataFrame(rows).drop_duplicates(["jobKey", "skill"])


def profile(d, keys, min_postings, min_share):
    n = d.groupby(keys).jobKey.nunique().rename("n_postings")
    p = d.groupby(keys + ["skill"]).agg(n=("jobKey", "nunique"), mean_level=("level", "mean"),
                                        pct_required=("required", "mean")).reset_index().merge(n.reset_index(), on=keys)
    p["share"] = p["n"] / p["n_postings"]
    return p[(p["n"] >= min_postings) & (p["share"] >= min_share)].round(3)


def jsd(p, q):
    p, q = p / p.sum(), q / q.sum(); m = (p + q) / 2
    kl = lambda a, b: np.sum(a[a > 0] * np.log2(a[a > 0] / b[a > 0]))
    return (kl(p, m) + kl(q, m)) / 2


def industry_effect(d, role, n_perm=1000, seed=42):
    """Mean JSD (industry vs rest of the role), observed vs shuffled industry labels."""
    r = d[d.role == role].dropna(subset=["industry"])
    m = pd.crosstab(r.jobKey, r.skill)
    ind = r.drop_duplicates("jobKey").set_index("jobKey").industry.reindex(m.index)

    def stat(labels):
        return np.mean([jsd(m[labels == i].sum().values + 1e-9, m[labels != i].sum().values + 1e-9)
                        for i in labels.unique()])
    obs = stat(ind)
    rng = np.random.default_rng(seed)
    null = [stat(pd.Series(rng.permutation(ind.values), index=ind.index)) for _ in range(n_perm)]
    return obs, float(np.mean(np.array(null) >= obs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skills", required=True)
    ap.add_argument("--min-postings", type=int, default=1)      # thesis: 5
    ap.add_argument("--min-share", type=float, default=0.0)     # thesis: 0.01
    ap.add_argument("--out", default="out/ontology")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    d = load(a.skills)
    role_skill = profile(d, ["role"], a.min_postings, a.min_share)
    role_ind_skill = profile(d.dropna(subset=["industry"]), ["role", "industry"], a.min_postings, a.min_share)

    G = nx.MultiDiGraph()
    for r in role_skill.itertuples():
        G.add_node(r.role, label="Role"); G.add_node(r.skill, label="Skill")
        G.add_edge(r.role, r.skill, type="REQUIRES", share=r.share, mean_level=r.mean_level)
    for r in role_ind_skill.itertuples():
        G.add_node(r.industry, label="Industry")
        G.add_edge(r.industry, r.skill, type="REQUIRES_IN_INDUSTRY", role=r.role, share=r.share)
    for s, uri in d.dropna(subset=["escoUri"]).drop_duplicates("skill")[["skill", "escoUri"]].values:
        G.add_node(uri, label="ESCO"); G.add_edge(s, uri, type="ESCO_LINK")

    role_skill.to_csv(out / "role_skill.csv", index=False)
    role_ind_skill.to_csv(out / "role_industry_skill.csv", index=False)
    nx.write_graphml(G, out / "ontology.graphml")
    print(f"nodes {G.number_of_nodes()} | edges {G.number_of_edges()} -> {out}/ontology.graphml (open in Gephi)")
    print(role_skill.sort_values(["role", "share"], ascending=[True, False]).groupby("role").head(5).to_string(index=False))
    # On real data: for role in roles: print(role, industry_effect(d, role))
