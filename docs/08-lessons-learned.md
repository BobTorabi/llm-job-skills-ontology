# Chapter 8 · Lessons learned

[← Evaluation without humans](07-evaluation-without-humans.md) · Chapter 8 of 9 · [Home](../README.md)

Ten things I would tell anyone starting a similar project:

1. **Pilot on 20 items and read every output yourself.** The two pilot rounds changed the prompt more than any later analysis did.
2. **Ask for evidence, then check it in code.** One extra field turns "the LLM might hallucinate" into a number you can report.
3. **Hide from the model whatever you plan to validate against.** Seniority was left out of the extraction prompt, so the level-versus-seniority test stays meaningful.
4. **Use the same request builder for the pilot and for production.** Otherwise the pilot tests something different.
5. **Use embeddings for recall and an LLM for precision.** Retrieval followed by re-ranking worked better than any single similarity threshold for taxonomy linking.
6. **Validate the judge before trusting it.** Calibrate LLM judges on human-labelled data, use two judges from different model families, and swap the answer positions.
7. **Split by company, not by row.** Boilerplate leaks across postings from the same employer.
8. **Distil once and run locally afterwards.** One paid labelling run and a free GPU session gave a model with no cost per new posting.
9. **Log instead of deleting.** An `Excluded(rowKey, reason)` table and step-suffixed table names made every number in the thesis traceable.
10. **Keep notebooks simple, with small cells that each print something.** Debugging then means asking which cell printed the wrong number, rather than guessing.

## What I would do differently
- Choose the taxonomy-linking strategy earlier. The embedding-only attempt cost one round trip.
- Store token usage for every call from day one, which makes cost reporting easy.
- Plan the update loop (scheduled scraping and periodic retraining) as code from the start, rather than only as a design.

## Ideas for further work
- Run the same pipeline on other job families (cybersecurity, product management) or in other languages. ESCO is multilingual.
- Track skill trends over time with monthly snapshots of the ontology.
- Build a skills-gap tool that compares a CV's extracted skills with the role × industry profile.
- Replace the single teacher with an ensemble of teachers, and distil their agreement.

Questions and ideas are welcome. Open an issue, or reach out on [LinkedIn](https://www.linkedin.com/in/bob-boutorabi/).

---

**Next chapter: [Results](09-results.md)**
