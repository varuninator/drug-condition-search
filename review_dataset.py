"""Validate the collected corpus and generate a reproducible quality report."""
import argparse
import csv
import json
from pathlib import Path
from expand_dataset import inspect


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=Path(__file__).resolve().parent/'data')
    args=p.parse_args(); data=args.data
    rows=list(csv.DictReader((data/'drugs.csv').open(encoding='utf-8-sig',newline='')))
    manifest=json.loads((data/'collection_manifest.json').read_text(encoding='utf-8'))
    sources={r['setid']:r for r in manifest['records']}
    assert len(rows)==100, f'Expected 100 records, found {len(rows)}'
    assert len(sources)==100, 'Expected 100 distinct source records'
    assert len({r['drug_id'] for r in rows})==100, 'Duplicate IDs'
    assert len({r['indications'] for r in rows})==100, 'Duplicate text'
    reviews=[inspect(r,sources[r['drug_id']],data/'raw') for r in rows]
    assert len({r['active_ingredient'] for r in reviews})==100, 'Duplicate active ingredients'
    assert all(r['source_url'].endswith(r['drug_id']) for r in rows)
    artifacts=[r['drug_name'] for r in rows if '\ufffd' in r['indications']]
    (data/'dataset_review.json').write_text(json.dumps(reviews,indent=2),encoding='utf-8')
    lines=['# Dataset quality review', '',
           '100 records; 100 distinct SET IDs; 100 distinct active ingredient names; no exact duplicate indication texts.', '',
           'Every record passed: human prescription label, exactly one active ingredient matching the requested generic name, nonempty indication text (at least 80 characters), exact extracted-text agreement with saved XML, matching XML SET ID, and source link consistency.', '',
           f'Indication lengths: {min(r["characters"] for r in reviews)}–{max(r["characters"] for r in reviews)} characters.', '',
           '## Scope and review limits', '',
           'This is a manually selected convenience corpus, not a representative sample of all drugs. It includes cardiovascular, diabetes, gastrointestinal, migraine, seizure, psychiatric, respiratory, and antibiotic labels. One formulation is retained per requested drug; do not generalize its indications to all formulations.', '',
           'Automated checks establish data consistency, not clinical relevance. Label-title and opening-passage inspection is a surface review; the complete 100 labels have not received a clinical review. Indication sections include background mentions, limitations, and negative statements. Search matches still require independent relevance judgments.', '',
           'Some labels repeat information between summary and detailed indication sections. Distinct source passages are retained, which can affect term frequency. Original XML and SHA-256 hashes are retained for audit.', '',
           f'Skipped collection attempts: {len(manifest["failures"])}; details are in collection_manifest.json.', '',
           '## Source text artifacts', '',
           'Replacement characters found in source-derived indication text: '+ ('; '.join(artifacts) if artifacts else 'none')+'. These are preserved rather than silently rewriting source text.', '',
           '## Inventory', '', '| Requested drug | Active ingredient | Characters | Source |', '|---|---|---:|---|']
    for r in reviews:
        lines.append(f'| {r["query"]} | {r["active_ingredient"]} | {r["characters"]} | [Label]({r["source_url"]}) |')
    (data/'DATASET_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('All 100 records passed structural checks. Review report saved.')


if __name__=='__main__': main()
