import unittest

from drug_lookup import extract_conditions


class ExtractConditionsTests(unittest.TestCase):
    def test_extracts_conditions_from_following_conditions_list(self):
        found = extract_conditions(
            "This medicine is indicated for the following conditions:\n\n"
            "Rheumatoid arthritis; osteoarthritis."
        )

        self.assertEqual(
            {item["condition"] for item in found},
            {"Rheumatoid arthritis", "Osteoarthritis"},
        )

    def test_matches_diacritics_and_new_condition_aliases(self):
        found = extract_conditions(
            "This medicine is indicated for treatment of symptoms of dry mouth "
            "in adults with Sjögren’s disease."
        )

        self.assertEqual(
            {item["condition"] for item in found},
            {"Dry mouth", "Sjogren syndrome"},
        )

    def test_keeps_affirmative_condition_before_later_limitation(self):
        found = extract_conditions(
            "This medicine is indicated for asthma, but use is not recommended "
            "in patients with a particular risk factor."
        )

        self.assertIn("Asthma", {item["condition"] for item in found})

    def test_omits_explicitly_not_indicated_condition(self):
        self.assertEqual(extract_conditions("This medicine is not indicated for asthma."), [])


if __name__ == "__main__":
    unittest.main()
