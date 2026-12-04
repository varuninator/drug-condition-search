import csv
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

class EvaluationAuditTests(unittest.TestCase):
    def test_judgment_completeness_and_exclusions(self):
        judgments=read(ROOT/'evaluation_data/relevance_judgments.csv')
        self.assertEqual(len(judgments),5000)
        self.assertEqual(len({(r['topic'],r['drug_id']) for r in judgments}),5000)
        for topic,drug in [('asthma','arformoterol'),('asthma','formoterol'),
                           ('hypertension','tamsulosin'),('hypertension','dorzolamide'),
                           ('gerd','trastuzumab'),('epilepsy','fludeoxyglucose f-18')]:
            row=next(r for r in judgments if r['topic']==topic and r['generic_name']==drug)
            self.assertEqual(row['relevant'],'0')

    def test_metric_outputs_from_rankings(self):
        metrics=read(ROOT/'evaluation_results/per_query.csv')
        rankings=read(ROOT/'evaluation_results/rankings.csv')
        self.assertEqual(len(metrics),80)
        for row in metrics:
            matches=[r for r in rankings if r['query_id']==row['query_id'] and r['method']==row['method']]
            for k in (5,10):
                hits=sum(int(r['relevant']) for r in matches if int(r['rank'])<=k)
                self.assertAlmostEqual(float(row[f'P@{k}']),hits/k)
                self.assertAlmostEqual(float(row[f'R@{k}']),hits/int(row['relevant_total']))

if __name__=='__main__': unittest.main()
