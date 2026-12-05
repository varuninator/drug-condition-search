"""Reproducible evaluation against explicit, source-reviewed pilot judgments."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from keyword_search import DATASET_FILENAME, load_documents, search as keyword_search
from tfidf_search import TfidfSearch
from bm25_search import BM25Search
from expanded_search import ExpandedBM25Search
from query_expansion import load_synonyms

ROOT=Path(__file__).resolve().parent

def metrics(ids,relevant,k):
    if len(ids)!=len(set(ids)): raise ValueError('Duplicate retrieved IDs')
    hits=len(set(ids[:k]) & relevant)
    return hits/k, hits/len(relevant) if relevant else 0.0

def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def write_csv(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'data')
    p.add_argument('--benchmark',type=Path,default=ROOT/'evaluation_data')
    p.add_argument('--output',type=Path,default=ROOT/'evaluation_results')
    a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
    corpus_path=a.data/DATASET_FILENAME
    docs=load_documents(corpus_path); docids={d['drug_id'] for d in docs}
    benchmark=json.loads((a.benchmark/'benchmark.json').read_text(encoding='utf-8'))
    if hashlib.sha256(corpus_path.read_bytes()).hexdigest()!=benchmark['corpus_sha256']:
        raise ValueError('Corpus changed; review judgments before rerunning evaluation.')
    queries=read_csv(a.benchmark/'test_queries.csv'); qrels=read_csv(a.benchmark/'relevance_judgments.csv')
    relevant={}; judged=defaultdict(set)
    for row in qrels:
        topic=row['topic']; did=row['drug_id']
        if did in judged[topic]: raise ValueError('Duplicate judgment')
        judged[topic].add(did)
        if row['relevant'] not in {'0','1'}: raise ValueError('Invalid judgment')
        relevant.setdefault(topic,set())
        if row['relevant']=='1': relevant[topic].add(did)
    for topic in {q['topic'] for q in queries}:
        if judged[topic]!=docids or not relevant[topic]: raise ValueError('Incomplete judgments')
    tfidf=TfidfSearch(docs); bm25=BM25Search(docs)
    expanded=ExpandedBM25Search(docs,load_synonyms(a.data/'synonyms.json'))
    methods={'Keyword':lambda q:keyword_search(docs,q),'TF-IDF':tfidf.search,'BM25':bm25.search,'BM25 + Synonyms':expanded.search}
    rows=[]; rankings=[]
    for q in queries:
        truth=relevant[q['topic']]
        for name,method in methods.items():
            found=method(q['query']); ids=[r['drug_id'] for r in found]
            result={**q,'method':name,'relevant_total':len(truth),'retrieved_total':len(found)}
            for k in (5,10):
                precision,recall=metrics(ids,truth,k)
                result[f'P@{k}']=precision; result[f'R@{k}']=recall
            rows.append(result)
            for rank,r in enumerate(found,1):
                rankings.append({'query_id':q['query_id'],'method':name,'rank':rank,'drug_id':r['drug_id'],
                                 'drug_name':r['drug_name'],'score':r.get('score',''),'relevant':int(r['drug_id'] in truth)})
    fields=['P@5','R@5','P@10','R@10']; summary=[]
    for group in ('all','technical','alternate'):
        for name in methods:
            selected=[r for r in rows if r['method']==name and (group=='all' or r['wording']==group)]
            summary.append({'wording':group,'method':name,'queries':len(selected),**{f:sum(r[f] for r in selected)/len(selected) for f in fields}})
    write_csv(a.output/'per_query.csv',rows); write_csv(a.output/'summary.csv',summary); write_csv(a.output/'rankings.csv',rankings)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    overall=[r for r in summary if r['wording']=='all']
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for ax,metric in zip(axes,['P@5','R@10']):
        ax.bar([r['method'] for r in overall],[r[metric] for r in overall],color=['#94a3b8','#38bdf8','#2563eb','#0f766e'])
        ax.set_ylim(0,1); ax.set_title(metric); ax.tick_params(axis='x',labelrotation=20)
        for i,r in enumerate(overall): ax.text(i,r[metric]+.02,f'{r[metric]:.1%}',ha='center')
    fig.suptitle(f'Provisional evaluation · {len(docs)} labels · 20 queries / 10 topics')
    fig.savefig(a.output/'comparison.png',dpi=160); plt.close(fig)
    ceilings={f'P@{k}':sum(min(k,len(relevant[q['topic']]))/k for q in queries)/len(queries) for k in (5,10)}
    lines=[
           '# Search evaluation — provisional 500-record benchmark',
           '',
           f'20 queries (10 topics × 2 wordings) were evaluated against {len(docs)} label records.',
           f'Benchmark status: **{benchmark["status"]}**. Source-phrase candidates for the added records were adjudicated against indication scope; 30 phrase-only judgments were corrected. These remain development judgments, not independently validated clinical accuracy.',
           '',
           '| Method | P@5 | R@5 | P@10 | R@10 |','|---|---:|---:|---:|---:|']
    for r in overall: lines.append('| '+r['method']+' | '+' | '.join(f'{r[f]:.1%}' for f in fields)+' |')
    lines += ['', 'Precision@K = relevant results in the first K / K. Unfilled slots count against precision. Recall@K = relevant results in the first K / all relevant labels for that topic in this corpus. Metrics are macro-averaged over queries.', '',
              f'Corpus ceiling: mean P@5 cannot exceed {ceilings["P@5"]:.1%}; mean P@10 cannot exceed {ceilings["P@10"]:.1%}, because some topics have fewer than K relevant labels.', '',
              '## Interpretation limits', '', *['- '+x for x in benchmark['limitations']],
              '- Keyword uses AND matching and alphabetical order; other methods use ranked OR matching. Expansion adds phrase filtering. This compares complete systems, not only scoring formulas.',
              '- No methods or synonyms were retuned during this evaluation. Prior examples and synonym changes informed development, so this is a development-set pilot.',
              '- Alternate wording includes abbreviations and phrases, not only lay language. The four-group dictionary covers only part of the benchmark.',
              '- Small score differences are not evidence of statistical significance or universal superiority.', '',
              'See summary.csv for wording splits, per_query.csv for failures, rankings.csv for every retrieved judgment, and evaluation_data/relevance_judgments.csv for source evidence and review status.',
              '',
              'Source evidence and scope decisions are recorded in adjudication_decisions.json. Negative screening may miss unrecognized synonyms; the judgments have not been independently human-validated.']
    (a.output/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (a.output/'run_metadata.json').write_text(json.dumps({'corpus_sha256':benchmark['corpus_sha256'],'precision_ceilings':ceilings,
        'input_hashes':{str(path.name):hashlib.sha256(path.read_bytes()).hexdigest() for path in [a.benchmark/'test_queries.csv',a.benchmark/'relevance_judgments.csv',a.data/'synonyms.json']},
        'source_hashes':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['keyword_search.py','tfidf_search.py','bm25_search.py','expanded_search.py','query_expansion.py']}},indent=2),encoding='utf-8')
    for r in summary: print(r)

if __name__=='__main__': main()
