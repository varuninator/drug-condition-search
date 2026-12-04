import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / 'app.py'

class InterfaceTests(unittest.TestCase):
    def test_search_and_reverse_flows(self):
        app=AppTest.from_file(str(APP),default_timeout=40).run()
        self.assertFalse(app.exception)
        self.assertTrue(any('500 drug labels' in x.value for x in app.caption))
        for method in ['Keyword','TF-IDF','BM25','BM25 + Synonyms']:
            app.selectbox[0].select(method).run()
            app.text_input[0].set_value('migraine'); app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any('12 matching labels' in x.value for x in app.caption))
        app.text_input[0].set_value('zzunknown'); app.button[0].click().run()
        self.assertTrue(any('No matches' in x.value for x in app.info))
        app.text_input[0].set_value(' '); app.button[0].click().run()
        self.assertEqual(len(app.warning),1)
        app.radio[0].set_value('Drug → Conditions').run()
        self.assertTrue(app.selectbox[0].disabled)
        self.assertFalse(any('Results for' in x.value for x in app.subheader))
        app.text_input[0].set_value('fluoxetine'); app.button[0].click().run()
        self.assertFalse(app.exception)
        labels={e.label for e in app.expander}
        self.assertIn('Major depressive disorder',labels)
        self.assertIn('Bulimia nervosa',labels)

if __name__=='__main__': unittest.main()
