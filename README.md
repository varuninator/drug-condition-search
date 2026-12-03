# DailyMed pilot dataset

`collect_data.py` uses Python 3.10+ and only the standard library. No extra installation is needed.

Run `python collect_data.py` to collect one human prescription label for each of ten default generic-name queries. Output paths default to the `data` folder beside the script, regardless of the terminal's working directory.

Outputs:
- `data/drugs.csv`: source SET ID, actual label title, indication text, source link.
- `data/raw/`: downloaded label XML and search responses.
- `data/collection_manifest.json`: queries, selected label metadata, download times, failures.

Custom example: `python collect_data.py --drugs lisinopril metformin --output-dir pilot_data`

A populated CSV is protected unless `--overwrite` is supplied. That flag replaces the dataset, rather than appending. A partial run saves successful records and returns exit code 1 with failures listed in the manifest. A run with no successes leaves the CSV unchanged. Raw files are retained across runs; the manifest identifies the current collection.

The collector checks up to ten candidate labels per query (adjust with `--max-candidates`, maximum 100), preferring titles beginning with the generic name. It extracts sections coded `34067-9` and their nested text, retaining wording with normalized whitespace. It excludes other label sections and duplicate SET IDs. This is a small convenience sample, not an exhaustive or clinically validated drug database. Inspect the actual selected titles for combination products and formulations; the API search alone does not guarantee exact ingredient matching. Indication text can contain restrictions and negative statements, so keyword matches are not automatically confirmed treatment relationships.

Before evaluating search, review each source, expand the corpus, and independently label query relevance. Do not infer all indications for an ingredient from one selected formulation.

The collector also requires exactly one distinct active ingredient name in the XML, skipping combination products and labels without identifiable active ingredients.

API references:
- https://dailymed.nlm.nih.gov/dailymed/webservices-help/v2/spls_api.cfm
- https://dailymed.nlm.nih.gov/dailymed/webservices-help/v2/spls_setid_api.cfm

## Basic keyword search

From a PowerShell terminal in Desktop\CS410:

```powershell
.\.venv\Scripts\python.exe keyword_search.py
.\.venv\Scripts\python.exe keyword_search.py migraine
.\.venv\Scripts\python.exe keyword_search.py "major depressive disorder"
```

With no query, the script prompts repeatedly; type `quit` to exit. Use `--limit 5` to show at most five results, or `--data PATH` to search a different CSV. No network or extra packages are needed.

This is a Boolean AND baseline: every query word must occur somewhere in the indication text. Matching is case-insensitive and uses whole words; punctuation/hyphens separate tokens. Word order does not matter. There is no stemming, synonym expansion, stopword removal, or relevance score. Results are sorted alphabetically, with SET ID as a tie-breaker, for reproducible later evaluation.

Each result displays original paragraphs covering the query terms and the source link. Full matching paragraphs retain qualifications and negative statements. Text matches can still be clinically irrelevant: for example, a condition can appear in a limitation or background discussion. Independently judge relevance before evaluation. `depression` can miss labels using `depressive disorder`; later synonym expansion will address vocabulary differences.

## TF-IDF ranked search

```powershell
.\.venv\Scripts\python.exe tfidf_search.py
.\.venv\Scripts\python.exe tfidf_search.py migraine
.\.venv\Scripts\python.exe tfidf_search.py "major depressive disorder" --limit 5
```

Uses the installed scikit-learn package and the same CSV and tokenization as keyword search. The index is built once at startup. Each document becomes a vector of term frequencies weighted by inverse document frequency: idf = log((1 + number_of_documents) / (1 + document_frequency)) + 1. Vectors are L2-normalized, and cosine similarity ranks results in descending order. Equal scores use alphabetical title then SET ID. Only positive-score documents are returned.

Unlike the Boolean AND baseline, a result can match just some query words. Terms absent from the corpus are ignored; an entirely unknown query returns no results. Scores measure textual similarity, not clinical relevance, confidence, or treatment suitability. No synonyms, stemming, or spelling correction are implemented. Query transformation never refits the document vocabulary or IDF. The two methods differ in both ranking and match inclusion; account for this when comparing evaluation results.

For reuse in evaluation or a future interface: `TfidfSearch(documents).search(query)` returns records with an added numeric `score`. Use `load_documents` from `keyword_search.py` to load the CSV.

## BM25 ranked search

```powershell
.\.venv\Scripts\python.exe bm25_search.py
.\.venv\Scripts\python.exe bm25_search.py migraine
.\.venv\Scripts\python.exe bm25_search.py "major depressive disorder" --limit 5
```

Uses the installed rank-bm25 package, BM25Okapi with k1=1.5, b=0.75, epsilon=0.25, and the same document tokenization as the other methods. The index is built once at startup. BM25 weights query words by rarity, gives diminishing returns for repeated occurrences, and adjusts for document length relative to the average.

Results must contain at least one query word; they are sorted by descending BM25 score, then title and SET ID. Scores are not probabilities and cannot be numerically compared to TF-IDF scores. Repeated query tokens contribute repeatedly. Unknown tokens contribute nothing. No synonyms or spelling correction are included yet.

This library uses idf = log((N-df+0.5)/(df+0.5)), replacing negative IDFs with epsilon times the average IDF. In very small corpora, scores can be zero or negative. Actual matching records are retained even in that case; records without any matching word are excluded. This behavior matters when evaluating or changing the corpus.

For reuse: `BM25Search(documents).search(query)` returns records with an added numeric `score`. Supporting passages remain verbatim paragraphs from the dataset. Text relevance does not establish treatment suitability.

## BM25 with synonym expansion

```powershell
.\.venv\Scripts\python.exe expanded_search.py
.\.venv\Scripts\python.exe expanded_search.py depression
.\.venv\Scripts\python.exe expanded_search.py "high blood pressure"
```

Four small, manually curated groups live in data/synonyms.json, each with an authoritative source URL: hypertension/high blood pressure, myocardial infarction/heart attack, major depression terminology, and OCD. Depression is a pilot retrieval mapping to major depression, not a claim that every depressive condition is interchangeable. Add carefully sourced groups as the corpus grows, and freeze the dictionary before final evaluation.

The expander matches contiguous whole-token phrases in the original query, ignoring capitalization and punctuation. A recognized phrase activates its group in either direction. Newly added words are included once, avoiding repeated boosts from shared words in multiple aliases. Original query tokens (including repetitions) are preserved. Expansion is one pass, so added terms never trigger further groups. The displayed expanded query is a bag of words, not a grammatical sentence. No spelling correction or automatic medical understanding is implemented.

The unchanged BM25 baseline scores the expanded tokens with equal weight. Documents may match any token, including general words such as disorder; expansion can improve recall but also introduce false positives. Scores and result counts do not establish improved accuracy. Compare all methods against independently judged queries later. The displayed source passages use the expanded tokens, making synonym matches visible.

`ExpandedBM25Search(documents).search(query)` returns scored records; `.expand(query)` returns the original query, added phrases, and expanded query. Unrecognized queries produce the same scores and ordering as plain BM25. `--synonyms PATH`, `--data PATH`, and `--limit N` are supported.

## Active 100-drug dataset

The reviewed 100-drug dataset is now active in data/drugs.csv. All search scripts use it by default. A staging copy remains in data_100. Example:

```powershell
.\.venv\Scripts\python.exe expanded_search.py migraine
```

All 100 records have distinct SET IDs, distinct active ingredient names, and distinct indication texts. Each record was checked against its saved XML. See data/DATASET_REVIEW.md for the inventory and limitations, dataset_review.json for hashes and excerpts, and search_smoke_checks.json for functionality results. All label titles and opening excerpts were inspected, with additional passage inspection for short introductions. This is not a full clinical review or effectiveness evaluation.

Formulations matter: the selected metoprolol is an injection, budesonide a delayed-release capsule, mesalamine a rectal suspension, clindamycin a vaginal cream, and metronidazole a topical cream. Their indications cannot be generalized to every formulation. Source formatting artifacts and repeated summary/detail passages are retained. The synonym dictionary is unchanged and can produce weak matches from broad added words.

The original ten-record dataset and XML are backed up in data/backups/pilot_10. The original collector still defaults to ten drugs; avoid collect_data.py --overwrite unless intentionally replacing the corpus.

To reproduce into a fresh directory and validate:

```powershell
.\.venv\Scripts\python.exe expand_dataset.py --source data/backups/pilot_10 --output data_rebuilt
.\.venv\Scripts\python.exe review_dataset.py --data data_rebuilt
.\.venv\Scripts\python.exe check_searches.py --project . --data data_rebuilt
```

Expansion resumes saved progress. Current DailyMed labels may change, so preserve the downloaded snapshot for evaluation. Ranking scores change when the corpus grows.


### Synonym matching refinement

Recognized synonym queries now require at least one complete alias phrase in a label for each activated synonym group. A match on an isolated word such as disorder or clinical no longer qualifies. Hyphens and case are normalized using the shared tokenizer. For multiple recognized concepts, each must have a matching alias; phrases may still occur in negative statements, so this is not a clinical assertion detector. Queries without recognized synonyms retain the original BM25 behavior. Candidate scores still use the expanded bag of words and are sorted by BM25. This supersedes the earlier statement that any expansion token alone can qualify a result. The command-line interface applies the same filter as the reusable search API.

## Drug-to-conditions lookup

```powershell
.\.venv\Scripts\python.exe drug_lookup.py
.\.venv\Scripts\python.exe drug_lookup.py fluoxetine
```

Enter a generic drug name; quit exits the interactive prompt. Names use whole-token, case-insensitive phrase matching against label titles and (when available) the collection manifest. Partial-word autocomplete and spelling correction are not supported. --data PATH selects another CSV.

The rule-based extractor uses the explicit CONDITIONS vocabulary in drug_lookup.py and affirmative indication sentences, not every condition mention. It excludes recognized negative phrases and Limitations of Use blocks. Each output condition includes original evidence and the source label. It detects at least one condition in 97 of the current 100 labels; this is coverage, not accuracy. Unrecognized records display the indication text for manual reading. Test examples: sumatriptan gives migraine and cluster headache; fluoxetine gives major depressive disorder, OCD, panic disorder and bulimia nervosa; metformin gives type 2 diabetes mellitus.

This is conservative candidate extraction, not a validated clinical relationship database. The vocabulary and rule-based negation handling are incomplete. It may miss conditions, mishandle complex sentences, or include risk-reduction mentions. Read the evidence for treatment versus prevention, age, formulation and other qualifiers. The returned condition names alone do not encode those distinctions. Do not use these outputs as automatic relevance ground truth for retrieval evaluation.

Reusable functions: lookup(documents, query, aliases=None) returns matching labels with a conditions list; extract_conditions(text) returns condition names and evidence passages. All existing condition-search methods are unchanged.
