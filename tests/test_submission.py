import csv
import json
import math
import unittest
from pathlib import Path

from keyword_search import load_documents, search, DEFAULT_DATA
from bm25_search import BM25Search
from tfidf_search import TfidfSearch
from expanded_search import ExpandedBM25Search
from drug_lookup import extract_conditions, lookup
from evaluation import metrics

ROOT = Path(__file__).resolve().parents[1]

class SubmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = load_documents()

    def test_dataset_identity(self):
        self.assertEqual(DEFAULT_DATA.name, 'final_dataset_500Records.csv')
        self.assertEqual(len(self.docs), 500)
        self.assertEqual(len({r['drug_id'] for r in self.docs}), 500)
        self.assertTrue(all(r['indications'].strip() for r in self.docs))

    def test_all_search_methods(self):
        methods = [lambda q: search(self.docs,q), TfidfSearch(self.docs).search,
                   BM25Search(self.docs).search, ExpandedBM25Search(self.docs).search]
        for method in methods:
            self.assertEqual(len(method('migraine')), 12)
            self.assertEqual(method('MIGRAINE!!!'), method('migraine'))
            self.assertEqual(method('zzunknown'), [])
            self.assertEqual(method('migrane'), [])
            with self.assertRaises(ValueError): method('!!!')

    def test_metric_denominators(self):
        self.assertEqual(metrics(['a','b','c'], {'a','c','d','e'},5),(0.4,0.5))
        self.assertEqual(metrics([], {'a'},10),(0,0))
        with self.assertRaises(ValueError): metrics(['a','a'],{'a'},5)

    def test_synonyms_reject_general_words(self):
        fixture=[dict(drug_id=str(i),drug_name=str(i),indications=t,source_url='test')
                 for i,t in enumerate(['clinical disorder','major depressive disorder','hypertension'])]
        self.assertEqual([r['drug_id'] for r in ExpandedBM25Search(fixture).search('depression')],['1'])

    def test_list_context_does_not_accept_negation(self):
        items=extract_conditions('Medicine is indicated for:\n\nAsthma.\n\nNot recommended for migraine.')
        self.assertNotIn('Migraine',{x['condition'] for x in items})

    def test_hypertension_subtypes(self):
        for text in ['Medicine is indicated for ocular hypertension.', 'Medicine is indicated for pulmonary arterial hypertension.']:
            self.assertNotIn('Hypertension',{x['condition'] for x in extract_conditions(text)})

    def test_source_evidence(self):
        for row in self.docs:
            for condition in extract_conditions(row['indications']):
                self.assertTrue(all(e in row['indications'] for e in condition['evidence']))

    def test_reverse_lookup_example(self):
        row=lookup(self.docs,'sumatriptan')[0]
        self.assertEqual({x['condition'] for x in row['conditions']},{'Migraine','Cluster headache'})

if __name__=='__main__': unittest.main()
