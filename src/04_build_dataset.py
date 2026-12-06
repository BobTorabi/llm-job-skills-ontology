"""Teacher labels -> chat JSONL files for QLoRA (train / val / test).

PURPOSE: turn grounded teacher extractions into supervised examples for the student model.
Key choices: split BY COMPANY, context dropout (30%), short evidence, skills in text order.
Input : a postings table and a skills table (one row per posting x skill), here as pandas DataFrames.
"""
import json

import numpy as np
import pandas as pd

SEED, DROP_RATE, MAX_CHARS, EVIDENCE_WORDS = 42, 0.3, 10_000, 12

SYSTEM_PROMPT = (
    "You are an expert in Data Science job analysis. Read the job posting and list ALL skills it requires. "
    "For each skill give: skill (short canonical name, lower case), type (hard, tool, knowledge or soft), "
    "level (Basic, Intermediate, Advanced or Expert), requirement (required or preferred) and "
    "evidence (a short exact quote from the posting). Answer only with JSON: {\"skills\": [...]}.")


def user_message(job):
    return (f"Title: {job.title}\nSeniority: {job.seniority}\nIndustry: {job.industry}\n"
            f"Country: {job.country}\n\nPosting:\n{job.description}")


def build(jobs: pd.DataFrame, skills: pd.DataFrame, out_dir="out/dataset"):
    jobs = jobs.copy()
    jobs["description"] = jobs["description"].str[:MAX_CHARS]
    skills = skills[skills["grounded"] != "none"].copy()             # never teach hallucinations

    # short evidence (first 12 words) + order skills by where the evidence appears in the text
    skills["evidence"] = skills["evidence"].str.extract(r"^\s*((?:\S+\s+){0,%d}\S+)" % (EVIDENCE_WORDS - 1))[0]
    skills = skills.merge(jobs[["jobKey", "description"]], on="jobKey")
    skills["pos"] = [t.find(e) for t, e in zip(skills["description"], skills["evidence"])]
    skills = skills[skills["pos"] >= 0].sort_values(["jobKey", "pos"])

    # split by company: boilerplate of one employer must not appear in two splits
    rng = np.random.default_rng(SEED)
    companies = jobs["companyName"].fillna(jobs["jobKey"]).drop_duplicates().sample(frac=1, random_state=SEED).tolist()
    n = len(companies)
    split_of = {c: "train" if i < 0.8 * n else "val" if i < 0.9 * n else "test" for i, c in enumerate(companies)}
    jobs["split"] = jobs["companyName"].fillna(jobs["jobKey"]).map(split_of)

    # context dropout: in 30% of training rows the model does not see seniority + industry
    hide = (jobs["split"] == "train") & (rng.random(len(jobs)) < DROP_RATE)
    jobs.loc[hide, ["seniority", "industry"]] = "Not given"

    target = skills.groupby("jobKey").apply(lambda g: json.dumps(
        {"skills": g[["skill", "type", "level", "requirement", "evidence"]].to_dict("records")}, ensure_ascii=False))
    jobs = jobs.merge(target.rename("target"), left_on="jobKey", right_index=True)

    for split in ["train", "val", "test"]:
        with open(f"{out_dir}/{split}.jsonl", "w", encoding="utf-8") as f:
            for job in jobs[jobs["split"] == split].itertuples():
                f.write(json.dumps({"messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message(job)},
                    {"role": "assistant", "content": job.target}]}, ensure_ascii=False) + "\n")
    print(jobs["split"].value_counts())
