"""Blind pairwise LLM judging with position swap (fine-tuned model vs base model).

PURPOSE: a second evaluation that does not depend on the teacher's labels.
A model wins a posting only if a judge picks it in BOTH orders (A/B and B/A); otherwise it is a tie.
`ask(judge, prompt) -> str` is any function that calls a judge model (see docs/03-azure-ai-foundry.md).
"""
import json
import random

JUDGE_PROMPT = '''You are an expert in labour-market analysis. Two systems extracted skills from the same job posting.
Each line is: skill | type | level | required/preferred | evidence.

Decide which answer is better overall:
1. Correctness: the skills are really asked for in the posting (no invented skills).
2. Completeness: the important skills of the posting are covered.
3. Level and required/preferred are reasonable for the posting.
4. Evidence quotes come from the posting text.
5. The output is usable (valid, clean list).
Do not prefer an answer only because it is longer.

JOB POSTING:
{posting}

ANSWER A:
{a}

ANSWER B:
{b}

Reply with JSON only: {{"winner": "A" or "B" or "tie", "reason": "one short sentence"}}'''


def show(answer):
    """Format a model answer for the judge; invalid JSON is shown as-is (the judge sees what the system produced)."""
    try:
        skills = json.loads(answer[answer.index("{"): answer.rindex("}") + 1])["skills"]
        return "\n".join(f"- {s['skill']} | {s['type']} | {s['level']} | {s['requirement']} | \"{s['evidence']}\""
                         for s in skills)
    except Exception:
        return "[OUTPUT IS NOT VALID JSON]\n" + answer[:4000]


def verdict(ask, judge, posting, ft_answer, base_answer, ft_is_A):
    a, b = (ft_answer, base_answer) if ft_is_A else (base_answer, ft_answer)
    text = ask(judge, JUDGE_PROMPT.format(posting=posting, a=show(a), b=show(b)))
    w = json.loads(text[text.index("{"): text.rindex("}") + 1])["winner"]
    return {"A": "finetuned" if ft_is_A else "base", "B": "base" if ft_is_A else "finetuned"}.get(w, "tie")


def judge_posting(ask, judge, posting, ft_answer, base_answer, rng=random.Random(42)):
    ft_is_A = rng.random() < 0.5
    v1 = verdict(ask, judge, posting, ft_answer, base_answer, ft_is_A)        # pass 1
    v2 = verdict(ask, judge, posting, ft_answer, base_answer, not ft_is_A)    # pass 2, order swapped
    return v1 if v1 == v2 else "tie"                                          # inconsistent -> tie


# Afterwards: win rate + 95% CI per judge, a sign test (wins vs losses), and Cohen's kappa between judges.
