# Presentation and tutorial preparation

## Simple project story

We built a Python tool that searches real drug-label indication text. It compares exact-word search, TF-IDF, BM25 and BM25 with curated synonyms. The interface shows evidence rather than only drug names. A reverse lookup also identifies condition candidates for a selected drug.

## Suggested eight-slide outline

1. **Problem and objective.** Everyday and medical terminology differ; users need traceable drug information. Title: Improving Access to Drug and Treatment Information Through Intelligent Search. Add your name/netID.
2. **Data.** 500 DailyMed labels, active-moiety deduplication, one formulation per record, indication text and source links. Explain why whole-label search could retrieve side-effect or contraindication mentions.
3. **Architecture.** Saved XML → indication CSV → shared tokenization → four retrieval methods → Streamlit results with evidence. Reverse lookup uses a separate vocabulary/rule system.
4. **Search methods.** Keyword AND baseline; TF-IDF word importance/cosine similarity; BM25 saturation/length normalization; curated phrase-aware query expansion. No trained model or LLM API.
5. **Live demonstration.** `migraine`, `depression`, then `fluoxetine`. Show score differences, expanded terms, condition evidence and DailyMed source links.
6. **Evaluation design.** 20 queries / ten topics; 5,000 source-reviewed assistant judgments; precision and recall at 5 and 10. Explain the 30 corrections to phrase-only relevance labels and the need for independent human review.
7. **Results.** Use `evaluation_results/comparison.png`. P@5: 72%, 86%, 85%, 88%. R@10: 55.7%, 66.4%, 68.5%, 69.3%. Say “BM25 + Synonyms scored highest on our provisional development benchmark.” Do not say “88% medically accurate.” Reverse extraction coverage is 412/500, not accuracy.
8. **Limits and next work.** Four synonym groups; no spell correction; incomplete rule-based extraction; source text may contain negation/background mentions; one monthly sample and correlated queries; independently adjudicated held-out queries would strengthen evaluation.

## Suggested 5–7 minute software tutorial

| Time | On-screen action | Explain |
|---|---|---|
| 0:00–0:35 | README and file map | Python 3.10+, bundled CSV, no API key needed for search. |
| 0:35–1:15 | Show installation commands, then start `python -m streamlit run app.py` | Environment setup; open localhost:8501; Ctrl+C stops the server. Record installation beforehand if slow. |
| 1:15–2:00 | Condition → Drugs, BM25, `migraine` | 12 matches; scores rank text relevance, not treatment quality. Read the formulation and indication passage. |
| 2:00–2:50 | Search `depression` using BM25, then BM25 + Synonyms | Resubmit after changing methods. Show added terminology and different results. More matches alone are not evidence of improved accuracy. |
| 2:50–3:40 | Drug → Conditions, `fluoxetine` | Expand major depressive disorder/OCD evidence and open the label link. Conditions are extracted candidates, not an exhaustive treatment database. |
| 3:40–4:05 | Enter `migrane` or an unknown drug | No spelling correction; clear no-result feedback. |
| 4:05–5:15 | Show evaluation report/chart and `python evaluation.py` | Define Precision@5 and Recall@10. Report provisional source-adjudicated results, not clinical accuracy. |
| 5:15–6:00 | README limitations and test command | Explain coverage vs accuracy, repeatable tests, and where graders find instructions. |

Do a rehearsal and verify current result counts before recording. Keep the browser at a readable zoom, close unrelated tabs, hide personal notifications, and narrate what the viewer must do. No elaborate video editing is needed for a usable tutorial.

## Submission checklist from the supplied course instructions

- Confirm individual-project instructor approval if not already obtained.
- Review evaluation topic scopes and evidence before final presentation; document any corrections and rerun metrics.
- Publish the final source, active CSV, documentation, tests and evaluation artifacts in the public repository. Local verification has not pushed or committed changes.
- Check the repository is public and perform a fresh clone/install/run check from the published revision.
- Record the usage tutorial and upload it to Illinois Media Space; check link access.
- Add the repository URL and tutorial URL to the TextData project proposal.
- Add `#report` only after the required code and tutorial submissions are complete.
- Supplied due date: December 10, 2026. No presentation length was specified in the provided instructions; the timing above is a suggestion.

## Claims to avoid

Do not call the corpus all FDA drugs, call reverse-extraction coverage accuracy, describe scores as probabilities, claim clinician-validated relevance, or claim drug recommendations. Explain any assistance used in a way consistent with your course's policy; the project should be something you can run and explain yourself.
