# Search evaluation — provisional 500-record benchmark

20 queries (10 topics × 2 wordings) were evaluated against 500 label records.
Benchmark status: **assistant source-adjudicated development benchmark; independent human review pending**. Source-phrase candidates for the added records were adjudicated against indication scope; 30 phrase-only judgments were corrected. These remain assistant-authored development judgments, not independently validated clinical accuracy.

| Method | P@5 | R@5 | P@10 | R@10 |
|---|---:|---:|---:|---:|
| Keyword | 72.0% | 40.4% | 55.5% | 55.7% |
| TF-IDF | 86.0% | 48.5% | 67.5% | 66.4% |
| BM25 | 85.0% | 49.5% | 67.5% | 68.5% |
| BM25 + Synonyms | 88.0% | 49.9% | 70.0% | 69.3% |

Precision@K = relevant results in the first K / K. Unfilled slots count against precision. Recall@K = relevant results in the first K / all relevant labels for that topic in this corpus. Metrics are macro-averaged over queries.

Corpus ceiling: mean P@5 cannot exceed 96.0%; mean P@10 cannot exceed 80.0%, because some topics have fewer than K relevant labels.

## Interpretation limits

- 20 queries represent ten topics; alternate wordings are correlated.
- New-record phrase candidates were reviewed against source passages and explicit scope. Absence-screened negatives may still miss unrecognized terminology; no independent expert adjudication has occurred.
- Queries overlap with development examples; this is not held-out testing.
- Topic scopes include formulated judgment calls (e.g. adjunct depression treatment, broad insulin indications, and asthma maintenance); review the adjudication notes.
- Scores describe retrieval against this provisional benchmark, not clinical correctness or a universal best method.
- Keyword uses AND matching and alphabetical order; other methods use ranked OR matching. Expansion adds phrase filtering. This compares complete systems, not only scoring formulas.
- No methods or synonyms were retuned during this evaluation. Prior examples and synonym changes informed development, so this is a development-set pilot.
- Alternate wording includes abbreviations and phrases, not only lay language. The four-group dictionary covers only part of the benchmark.
- Small score differences are not evidence of statistical significance or universal superiority.

See summary.csv for wording splits, per_query.csv for failures, rankings.csv for every retrieved judgment, and evaluation_data/relevance_judgments.csv for source evidence and review status.

Review the source evidence and adjudication_decisions.json before submission. Negative screening may miss unrecognized synonyms; independent human review is still pending.
