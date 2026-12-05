# Verification results

Verified on December 3, 2026, using Python 3.10.7 on Windows.

## What was confirmed

- The active `data/final_dataset_500Records.csv` has 500 records and unique SET IDs/active-moiety identifiers. All 500 texts and identities passed the saved-XML verification.
- The expanded reverse vocabulary detects at least one candidate in 412/500 labels (82.4%). This is extraction coverage, not relationship precision or clinical accuracy.
- Runtime paths use the renamed CSV. The app works without the ZIP, raw XML, backups, or a live API connection.
- A separate fresh virtual environment successfully installed `requirements.txt`; `pip check` reported no broken dependencies.
- All 15 regression tests passed in that fresh environment: the four retrieval methods, blank/unknown/misspelled queries, whole-word/case behavior, synonym phrase filtering, negation, hypertension subtypes, evidence provenance, benchmark exclusions, metric calculations, and Streamlit interaction flows.
- All 80 method/query evaluation outputs were checked against their saved rankings. Evaluation from the clean environment reproduced every summary metric exactly.
- Streamlit launched from the clean environment and returned HTTP 200. Interaction tests used Streamlit AppTest; this was not a manual cross-browser or mobile visual inspection.
- The generated evaluation chart was visually inspected.

## Corrections made during verification

The initial evaluation correctly computed scores for its inputs, but its 4,000 new judgments used topic phrase presence as relevance. That counted explicit non-indications, background mentions and different diseases as positives. Thirty judgments were changed after review of the source passages and explicit topic scopes. Examples:

- Arformoterol/formoterol inhalation solutions say they are not indicated for asthma.
- Tamsulosin is not indicated for hypertension; ocular and pulmonary hypertension differ from systemic hypertension.
- Gastroesophageal-junction cancer is not GERD.
- Imaging seizure foci is not treatment of epilepsy.
- Diabetic complication treatment or cardiovascular risk reduction is not necessarily glycemic control.

The new scores are in `evaluation_results/REPORT.md`. They remain provisional source-adjudicated development results. The judgments have not been independently human-validated; scope decisions and absence-screened negatives limit the evaluation.

Reverse lookup also had an inherited-list-context bug that could accept a later negative statement. This was fixed and regression-tested. Ocular/pulmonary hypertension no longer automatically emits the generic systemic-hypertension category. Coverage remains 412/500.

## Scope and limitations

The application is an educational information-retrieval prototype. Benchmark scores measure retrieval against source-adjudicated development judgments, not clinical accuracy. Automated tests cover the documented cases and do not establish the medical correctness of extracted relationships.
