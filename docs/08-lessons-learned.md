# Chapter 8 · Lessons learned

[← Evaluation without humans](07-evaluation-without-humans.md) · Chapter 8 of 8 · [Home](../README.md)

Ten things I would tell anyone starting a similar project:

1. **Pilot on 20 items, and read every output yourself.** The two pilot rounds changed the prompt more than any later analysis did.
2. **Ask for evidence, then check it in code.** One extra field turns "the LLM might hallucinate" into a number you can report.
3. **Hide from the model whatever you plan to validate against.** Seniority was left out of the extraction prompt, so the level-vs-seniority test stays meaningful.
4. **Use the same request builder for the pilot and for production.** Otherwise the pilot is testing something else.
5. **Use embeddings for recall and an LLM for precision.** Retrieval plus re-ranking beat any single similarity threshold for taxonomy linking.
6. **Validate the judge before you trust the judge.** Calibrate LLM judges on human-labelled data, use two judges from different families, and swap answer positions.
7. **Split by company, not by row.** Boilerplate leaks across postings from the same employer.
8. **Distil once and run locally forever.** A single paid labelling run plus a free GPU session gave a model that costs nothing per new posting.
9. **Never delete; log.** An `Excluded(rowKey, reason)` table and step-suffixed tables made every number in the thesis traceable.
10. **Keep notebooks simple, with small cells that each print something.** Debugging becomes "which cell printed the wrong number?" instead of guessing.

## What I would do differently
- Pick the **taxonomy linking strategy earlier**, because the embedding-only attempt cost a round trip.
- Store **token usage per call** from day one, to make cost reporting easy.
- Plan the **update loop** (scheduled scraping + periodic retraining) as code from the start, not only as a design.

## Ideas to take further 🚀
- Run the same pipeline on **other job families** (cybersecurity, product management) or **other languages** (ESCO is multilingual).
- Track **skill trends over time** with monthly snapshots of the ontology.
- Build a **skills-gap tool**: compare a CV's extracted skills with the role × industry profile.
- Replace the teacher with an **ensemble of teachers** and distil their agreement.

Have an idea or a question? Open an issue or reach out on [LinkedIn](https://www.linkedin.com/in/bob-boutorabi/).

---

**🏁 You reached the end. [Back to the README](../README.md), and if this was useful, give the repo a ⭐**
