"""Smoke-check all four retrieval methods on a supplied corpus."""
import argparse
import json
import sys
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,required=True)
    p.add_argument('--data',type=Path,required=True)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    sys.path.insert(0,str(args.project.resolve()))
    from keyword_search import DATASET_FILENAME, load_documents, search
    from tfidf_search import TfidfSearch
    from bm25_search import BM25Search
    from expanded_search import ExpandedBM25Search
    docs=load_documents(args.data/DATASET_FILENAME)
    output=args.output or args.project/'evaluation_results'/'search_smoke_checks.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    methods={'keyword':lambda q:search(docs,q),'tfidf':TfidfSearch(docs).search,
             'bm25':BM25Search(docs).search,'expanded_bm25':ExpandedBM25Search(docs).search}
    summary={}
    for query in ['migraine','hypertension','type 2 diabetes','depression','asthma','zzunknown']:
        summary[query]={}
        for name,method in methods.items():
            results=method(query)
            assert len({r['drug_id'] for r in results})==len(results)
            if query=='zzunknown': assert not results
            if query=='migraine': assert len(results)>=8
            if results and 'score' in results[0]:
                assert all(results[i]['score']>=results[i+1]['score'] for i in range(len(results)-1))
            summary[query][name]={'matches':len(results),'top_3':[r['drug_name'] for r in results[:3]]}
    output.write_text(json.dumps(summary,indent=2),encoding='utf-8')
    for q,methods in summary.items(): print(q, {m:r['matches'] for m,r in methods.items()})
    print('Smoke checks passed; these are functionality checks, not precision/recall evaluation.')


if __name__=='__main__': main()
