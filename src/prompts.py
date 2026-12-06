"""Extraction prompt, strict JSON schema, request builder and evidence (grounding) check.

PURPOSE: one shared module, so the pilot calls and the Batch API send exactly the same request.
"""
import re
import unicodedata

from rapidfuzz import fuzz

PROMPT_VERSION = "v2"

SYSTEM_PROMPT = """You are an expert labour-market analyst. Extract the skills a job posting requires from the candidate, with a proficiency level for each.

SKILL TYPES
- tool: a named software, platform, programming language or library (e.g. Python, SQL, Power BI, AWS, Spark, dbt).
- hard: a technical method or technique not tied to one product (e.g. data modelling, ETL design, A/B testing).
- knowledge: domain or theoretical knowledge (e.g. financial services domain, GDPR, probability theory).
- soft: interpersonal or cognitive skill (e.g. communication, stakeholder management, problem solving).

PROFICIENCY LEVELS (Singapore Skills Framework levels collapsed to 4)
- Basic: exposure or familiarity; "nice to have", "basic understanding", "exposure to"; works under guidance.
- Intermediate: applies the skill independently; "experience with", "proficient", "working knowledge"; about 1-3 years.
- Advanced: "strong", "advanced", "extensive", "deep knowledge", "proven"; designs or guides others; about 4-7 years.
- Expert: "expert", "mastery", "subject matter expert", "thought leader"; sets standards or strategy; about 8+ years.
level_source = "explicit" when the text gives a cue for THAT skill; "inferred" when you infer it from the overall expectations.

REQUIREMENT
- required: stated as required, or needed to perform a listed responsibility.
- preferred: "nice to have", "desirable", "a plus", "preferred", "bonus", "an asset".

RULES
1. Extract only skills expected from the candidate. Ignore company description, benefits and legal/EEO text.
2. Do NOT extract: degree subjects, certifications, security clearance, work rights, travel, personality traits
   (patience, curiosity, passion), job titles, team or company names, or vague phrases ("large datasets").
3. Extract domain knowledge only when the posting asks for knowledge or experience of it.
4. One atomic skill per item ("Python or R" -> two items). Facets of one skill -> ONE general skill
   (written + verbal communication -> communication).
5. Use a short canonical English name. Never put levels, years or adjectives in the name.
6. evidence_quote: copy a short span (max 20 words) VERBATIM from the posting body. Do not paraphrase.
7. No duplicate skills. At most 35 items. Return an empty list if the posting names no skills.
"""

_ITEM = {
    "type": "object",
    "properties": {
        "skill": {"type": "string"},
        "type": {"type": "string", "enum": ["hard", "tool", "knowledge", "soft"]},
        "level": {"type": "string", "enum": ["Basic", "Intermediate", "Advanced", "Expert"]},
        "level_source": {"type": "string", "enum": ["explicit", "inferred"]},
        "requirement": {"type": "string", "enum": ["required", "preferred"]},
        "evidence_quote": {"type": "string"},
    },
    "required": ["skill", "type", "level", "level_source", "requirement", "evidence_quote"],
    "additionalProperties": False,
}
SCHEMA = {"type": "object", "properties": {"skills": {"type": "array", "items": _ITEM}},
          "required": ["skills"], "additionalProperties": False}


def build_body(model, title, description, effort="low"):
    """Chat Completions body - identical for a direct call and for one Batch API line.
    Seniority is deliberately NOT sent, so the later level-vs-seniority test is not circular."""
    return {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                     {"role": "user", "content": f"JOB TITLE: {title}\n\nJOB POSTING:\n{description}"}],
        "reasoning_effort": effort,
        "response_format": {"type": "json_schema",
                            "json_schema": {"name": "job_skills", "schema": SCHEMA, "strict": True}},
        "max_completion_tokens": 8000,
    }


def _norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = s.replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip()


def grounding(quote, text, threshold=90.0):
    """Is the evidence quote really in the posting?  -> ("exact" | "fuzzy" | "none", score)"""
    q, t = _norm(quote), _norm(text)
    if not q:
        return "none", 0.0
    if q in t:
        return "exact", 100.0
    score = fuzz.partial_ratio(q, t)
    return ("fuzzy" if score >= threshold else "none"), round(score, 1)
