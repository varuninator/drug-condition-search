# Drug-Condition Search

A CS410 information-retrieval project that searches 500 DailyMed prescription labels. Enter a condition to retrieve drugs, or enter a drug to inspect condition candidates and original indication text. This is an educational text-search tool, not a prescribing tool.

## Start here

Python 3.10 or newer is required (verified on Windows with Python 3.10.7). From the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 if it does not open automatically. Stop the app with Ctrl+C. On macOS/Linux, replace `.venv\Scripts\python.exe` with `.venv/bin/python`.

The CSV, manifest and synonym dictionary are bundled; no API key or download is required to run searches. Network access is needed only for installation and opening DailyMed links. Do not create or download a new dataset to start the app.

## Try it

1. Select **Condition → Drugs**, enter `migraine`, and press **Search**. All four methods find 12 matching labels; ranking differs.
2. Try `depression` with BM25, then BM25 + Synonyms. Resubmit after changing the method. The app shows added terms, evidence, scores and source links.
3. Select **Drug → Conditions**, enter `fluoxetine`, and open its condition evidence.
4. Enter `migrane` to demonstrate that spelling correction is not implemented.

Scores measure textual relevance, not treatment suitability. Reverse lookup is rule-based and incomplete; read evidence for age, formulation, prevention vs treatment and restrictions.

## Active files

| File/folder | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `data/final_dataset_500Records.csv` | **The active 500-record dataset** |
| `data/collection_manifest.json` | Drug-name aliases and source provenance |
| `data/synonyms.json` | Four curated synonym groups |
| `keyword_search.py`, `tfidf_search.py`, `bm25_search.py`, `expanded_search.py` | Four condition-search methods |
| `query_expansion.py` | Phrase-aware synonym expansion |
| `drug_lookup.py` | Drug-name matching and rule-based condition extraction |
| `evaluation.py` | Reproduce metrics from the saved judgments |
| `evaluation_data/` | 20 queries, 5,000 topic/document judgments and review decisions |
| `evaluation_results/` | Current report, chart, metrics and full rankings |
| `tests/` | Retrieval, extraction, evaluation and interface regression tests |
| `docs/PRESENTATION_AND_TUTORIAL.md` | Slide outline, recording script and submission checklist |
| `docs/VERIFICATION.md` | Verification findings and remaining limitations |
| `collect_data.py`, `import_archive.py` | Optional data collection/XML verification tools |
| `data/raw/` | Local source XML; not required to run the app, excluded from Git |
| `backups/` | Superseded files; excluded from Git and not used by the app |

## How it works

Only **Indications and Usage** text is indexed. All methods share lowercase whole-word tokenization; punctuation separates words. No stemming, spelling correction, neural model, or external language-model API is used.

- **Keyword:** every query token must occur; ties sort alphabetically by title, then SET ID.
- **TF-IDF:** document-frequency weighting and cosine similarity. The vocabulary and IDF are fitted to documents, never to queries. Zero-score results are excluded.
- **BM25:** `rank-bm25` BM25Okapi with `k1=1.5`, `b=0.75`, `epsilon=0.25`; frequency saturation and document-length normalization. Lexical matches are retained even if a small-corpus IDF produces a zero/negative score.
- **BM25 + Synonyms:** a recognized phrase adds related words; each recognized concept must have a complete alias phrase in the result. Synonyms do not establish a positive treatment relationship or detect all negation.
- **Reverse lookup:** matches drug names, then searches affirmative indication passages using a controlled vocabulary and negation/list rules. It detects at least one candidate for **412/500 labels (82.4% coverage)**. Coverage is not accuracy. Unrecognized labels display their full indication text.

The application caches indices and invalidates them when the CSV, manifest or synonym file changes. Original evidence and DailyMed links remain visible.

## Dataset

The corpus preserves 100 pilot labels and adds 400 records selected from the November 2026 DailyMed update. It requires one active ingredient and one active-moiety UNII per record, removes duplicate moieties and exact text duplicates, and retains one selected formulation. Active-moiety grouping does not imply clinical interchangeability.

The ZIP later produced inconsistent checksums and a CRC error, so all 400 additions were re-fetched from the official API; one unavailable SET ID was replaced by a same-moiety label. All 500 records were checked against saved XML. See `data/import_report.json` and `data/DATASET_REVIEW.md`. The sample is not representative of all medications.

Sources: [DailyMed](https://dailymed.nlm.nih.gov/), [SPL API](https://dailymed.nlm.nih.gov/dailymed/app-support-web-services.cfm). Label-specific URLs and XML hashes are retained. Code and third-party label text have separate provenance; no blanket license for third-party content is asserted here.

## Evaluation results

20 query strings cover ten topics, each with technical and alternate wording. The 5,000 explicit topic/document judgments were source-screened and adjudicated by an assistant; **independent human review is pending**. Thirty phrase-only judgments were corrected during verification (e.g. a drug explicitly not indicated for asthma is not relevant to asthma maintenance).

| Method | Precision@5 | Recall@10 |
|---|---:|---:|
| Keyword | 72.0% | 55.7% |
| TF-IDF | 86.0% | 66.4% |
| BM25 | 85.0% | 68.5% |
| BM25 + Synonyms | 88.0% | 69.3% |

Precision@K divides relevant top-K hits by K, including unfilled slots. Recall@K divides them by all judged-relevant records for that topic in the corpus. Metrics are macro-averaged across queries. The report also includes P@10, R@5, and wording splits.

These are **provisional development-benchmark results**, not validated clinical accuracy or proof of a universally best method. Queries overlap development examples; the two wordings per topic are correlated. Topic scope and absence-screened negative judgments need human review. The old 96% figure came from phrase-only candidates and is superseded.

```powershell
.\.venv\Scripts\python.exe evaluation.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Do not regenerate judgments from keyword matches. Review and edit `evaluation_data/relevance_judgments.csv`, retain reasons/evidence, then rerun `evaluation.py`. A corpus hash check prevents using judgments with a different dataset.

Optional XML audit (requires the local `data/raw` files):

```powershell
.\.venv\Scripts\python.exe import_archive.py --verify-only --output data
```

The app and tests do not require the multi-gigabyte ZIP or local backups. Do not publish `.venv`, source archives, or backups. Start the presentation and tutorial from `docs/PRESENTATION_AND_TUTORIAL.md` after reading the remaining caveats in `docs/VERIFICATION.md`.
