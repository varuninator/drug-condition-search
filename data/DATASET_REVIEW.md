# Expanded dataset review

Active search file: `data/final_dataset_500Records.csv` (500 records; 734,192 bytes).

The corpus retains the original 100 records and adds 400 labels selected from the November 2026 DailyMed update. All additions are re-fetched from the official DailyMed XML API because the local ZIP produced inconsistent MD5 readings and a CRC failure during import. See import_report.json for the integrity incident and collection_manifest.json for per-label provenance.

## Selection and deduplication

Only human prescription labels with at least 80 characters of indication text, one active ingredient UNII, and one active-moiety UNII qualify. Active-moiety identifiers group salt variants more reliably than name comparison. This is an identifier-based normalization rule, not a claim that different formulations or biological products are clinically interchangeable.

Original labels are preserved. For each new moiety, selection prefers the latest effective date, with SET ID as a deterministic tie-breaker. Fixed SHA-256 ordering of moiety identifiers selects 400 additions, avoiding alphabetical truncation. This convenience sample is not representative of all medications: it combines a handpicked pilot with one month's update.

## Checks

All records are compared with their saved XML: human prescription type, single ingredient and moiety, unique moiety ID, unique indication text, matching SET ID, and source URL consistency. The review JSON stores XML SHA-256 hashes and identifiers. New titles are assembled from product name, active ingredient, dosage form, and route instead of copying verbose label-header boilerplate.

The original indication extraction is retained: normalized whitespace, no generated medical text. Summary and detailed passages may repeat, affecting term frequencies. Automated checks and sample inspection are not a full clinical review. Negative statements, background references, prevention, restrictions, and combination-therapy descriptions remain in the source text.

## Evaluation and reverse lookup

`evaluation_data/` now contains 20 queries across ten topics and 5,000 topic/document judgments. The original 100-record judgments are retained; the 4,000 judgments for added records began as phrase-matched candidates. Verification corrected 30 judgments using source passages and explicit topic scopes; review decisions are saved in evaluation_data/. The judgments have not been independently human-validated. The current report in `evaluation_results/REPORT.md` is provisional, not validated clinical accuracy. Phrase presence may reflect background or limitations, and phrase absence can miss synonyms. Review positive and negative candidates independently before making accuracy claims.

The expanded reverse-lookup vocabulary finds at least one candidate condition in 412 of 500 labels. This is coverage only; condition extraction has not been independently reviewed for precision or accuracy. When extraction finds nothing, the interface displays the full indication text. Search functionality checks do not establish clinical accuracy or retrieval effectiveness.
