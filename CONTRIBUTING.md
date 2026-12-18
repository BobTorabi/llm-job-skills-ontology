# Contributing

Thanks for looking at this repo. It is the public version of a PhD pipeline, so the most useful contributions are fixes that make the pipeline easier to run and understand, clearer docs, and better examples.

## Before you start

- Check the [Roadmap issue](https://github.com/BobTorabi/llm-job-skills-ontology/issues/2) for work that is already planned. Comment on an item to claim it.
- For questions, use [Discussions](https://github.com/BobTorabi/llm-job-skills-ontology/discussions). For bugs and concrete tasks, use [Issues](https://github.com/BobTorabi/llm-job-skills-ontology/issues).

## Data and secrets: hard rules

- **No real job postings**, not even a few lines. Every example must be synthetic.
- **No API keys, endpoints, `.env` files or credentials.** Use `.env.example` for the variable names only.
- If you accidentally commit either, tell the maintainer through a private report (see [SECURITY.md](SECURITY.md)) before doing anything else.

## Prompts: suggest, do not PR

The teacher prompt (`src/prompts.py`) and the student prompt (`src/04_build_dataset.py`, mirrored in `deploy/Modelfile`) change the model's outputs. For that reason, **pull requests that change prompts or the schema are not accepted.**

If you think a prompt can be better, open a Discussion or an issue with:
- the current prompt text (or the line number),
- your proposed wording,
- a short example posting (synthetic) and the output you expect.

The maintainer applies accepted changes and bumps `PROMPT_VERSION`.

## Setting up

```bash
pip install -r requirements.txt
python src/03_build_ontology.py --skills examples/extraction_output.jsonl
```

The last command needs no API key. It is the smoke test for every change: if it fails, your change is not ready.

Scripts import `prompts.py` directly, so run them as `python src/<file>.py` from the repo root.

## Making a change

1. Fork the repo, or create a branch if you have write access.
2. Keep each pull request to one logical change.
3. Run the smoke test above, and any script you touched on the synthetic examples.
4. Update the relevant chapter in `docs/` if behaviour or outputs change.
5. Open the pull request and fill in the template.

### Commit messages

Short imperative subject, for example `Fix evidence key in 04_build_dataset`. Explain the why in the body when it is not obvious.

## Review

The maintainer aims to reply within a week. Quiet weeks happen; a polite ping on the pull request is fine after that.

## Code of conduct

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licensing of contributions

By contributing, you agree that code contributions are licensed under the [MIT License](LICENSE) and documentation contributions under [CC BY 4.0](LICENSE-docs).
