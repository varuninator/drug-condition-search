"""Conservative, rule-based condition lookup in saved drug indication text."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path
from keyword_search import DEFAULT_DATA, load_documents, tokenize

# A small transparent vocabulary, not a complete biomedical ontology.
CONDITIONS = {
    "Hypertension": ["hypertension"],
    "Heart failure": ["heart failure"],
    "Myocardial infarction": ["myocardial infarction"],
    "Angina": ["angina"],
    "Coronary artery disease": ["coronary artery disease"],
    "Hyperlipidemia": ["hyperlipidemia", "hyperlipidaemia"],
    "Hypercholesterolemia": ["hypercholesterolemia"],
    "Hypertriglyceridemia": ["hypertriglyceridemia"],
    "Type 2 diabetes mellitus": ["type 2 diabetes", "type ii diabetes"],
    "Edema": ["edema"],
    "Diabetic nephropathy": ["diabetic nephropathy"],
    "Duodenal ulcer": ["duodenal ulcer"],
    "Gastric ulcer": ["gastric ulcer"],
    "Gastroesophageal reflux disease (GERD)": ["gastroesophageal reflux disease", "gerd"],
    "Erosive esophagitis": ["erosive esophagitis"],
    "Zollinger-Ellison syndrome": ["zollinger ellison"],
    "Ulcerative colitis": ["ulcerative colitis"],
    "Crohn's disease": ["crohn s disease"],
    "Migraine": ["migraine"],
    "Cluster headache": ["cluster headache"],
    "Epilepsy / seizures": ["epilepsy", "seizures"],
    "Major depressive disorder": ["major depressive disorder", "mdd"],
    "Depression": ["depression"],
    "Obsessive-compulsive disorder (OCD)": ["obsessive compulsive disorder", "ocd"],
    "Panic disorder": ["panic disorder"],
    "Bulimia nervosa": ["bulimia nervosa"],
    "Generalized anxiety disorder": ["generalized anxiety disorder"],
    "Social anxiety disorder": ["social anxiety disorder"],
    "Anxiety disorders": ["anxiety disorders"],
    "Posttraumatic stress disorder": ["posttraumatic stress disorder", "post traumatic stress disorder", "ptsd"],
    "Premenstrual dysphoric disorder": ["premenstrual dysphoric disorder", "pmdd"],
    "Bipolar disorder": ["bipolar disorder", "bipolar i disorder"],
    "Postherpetic neuralgia": ["postherpetic neuralgia"],
    "Neuropathic pain": ["neuropathic pain"],
    "Fibromyalgia": ["fibromyalgia"],
    "Asthma": ["asthma"],
    "Bronchospasm": ["bronchospasm"],
    "Exercise-induced bronchoconstriction": ["exercise induced bronchoconstriction"],
    "Allergic rhinitis": ["allergic rhinitis"],
    "Chronic obstructive pulmonary disease (COPD)": ["chronic obstructive pulmonary disease", "copd"],
    "Bacterial vaginosis": ["bacterial vaginosis"],
    "Rosacea": ["rosacea"],
    "Urinary tract infections": ["urinary tract infections", "urinary tract infection"],
    "Otitis media": ["otitis media"],
    "Pneumonia": ["pneumonia"],
    "Skin infections": ["skin infections", "skin and skin structure infections"],
}


def phrase_in(text, phrase):
    return (' ' + ' '.join(tokenize(phrase)) + ' ') in (' ' + ' '.join(tokenize(text)) + ' ')


def extract_conditions(text):
    """Accept explicit affirmative indication sentences; omit uncertain claims.

    Deliberately conservative: no inference from a bare condition mention.
    Each returned condition has the original sentence for human verification.
    """
    found = {}
    for paragraph in re.split(r'\n\s*\n', text):
        for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])', paragraph):
            # A limitations block is not affirmative indication evidence.
            sentence = re.split(r'Limitations? of Use', sentence, flags=re.I)[0].strip()
            if not sentence:
                continue
            if re.search(r'\b(not indicated|not been established|not established|not recommended|contraindicated|should not|not approved)\b', sentence, re.I):
                continue
            positive = re.search(r'\bindicated\b\s*(?:for|in|as|to|:)', sentence, re.I)
            if not positive:
                # Some older labels omit "indicated", using this explicit phrasing.
                positive = re.match(r'For the relief of symptoms of\b', sentence, re.I)
            if not positive:
                continue
            scope = sentence[positive.start():]
            for condition, aliases in CONDITIONS.items():
                if any(phrase_in(scope, alias) for alias in aliases):
                    found.setdefault(condition, [])
                    if sentence not in found[condition]:
                        found[condition].append(sentence)
    return [{'condition': name, 'evidence': passages} for name, passages in found.items()]


def lookup(documents, query, aliases=None):
    if not tokenize(query):
        raise ValueError('Enter a drug name.')
    aliases = aliases or {}
    matches = []
    for row in documents:
        name = row['drug_name'].split(' [')[0]
        if phrase_in(name, query) or phrase_in(aliases.get(row['drug_id'], ''), query):
            matches.append(dict(row, conditions=extract_conditions(row['indications'])))
    return sorted(matches, key=lambda row: (row['drug_name'], row['drug_id']))


def display(documents, query, aliases):
    results = lookup(documents, query, aliases)
    print(f'\nFound {len(results)} drug label(s).')
    if not results:
        print('No matching drug name. Check spelling or try its generic name.')
    for row in results:
        print(f"\n{row['drug_name']}")
        print('Conditions detected in affirmative indication text (not an exhaustive list):')
        if not row['conditions']:
            print('No conditions extracted with the current rules; consult the indication text below.')
            print(row['indications'])
        for item in row['conditions']:
            print(f"\n- {item['condition']}")
            print('  Evidence: ' + item['evidence'][0])
        print('Source: ' + row['source_url'])
    print('\nRead the evidence for formulation, age, prevention vs treatment, and other restrictions.')


def main():
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('drug', nargs='*')
    parser.add_argument('--data', type=Path, default=DEFAULT_DATA)
    args = parser.parse_args()
    try:
        documents = load_documents(args.data)
        manifest = args.data.parent / 'collection_manifest.json'
        aliases = {r['setid']: r['query'] for r in json.loads(manifest.read_text(encoding='utf-8'))['records']} if manifest.exists() else {}
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f'Could not load dataset: {error}\n')
    if args.drug:
        try: display(documents, ' '.join(args.drug), aliases)
        except ValueError as error: parser.error(str(error))
        return
    print('Drug → conditions lookup. Enter a generic drug name, or quit to exit.')
    while True:
        try: query = input('\nDrug> ').strip()
        except (EOFError, KeyboardInterrupt): break
        if query.lower() in {'quit', 'exit'}: break
        try: display(documents, query, aliases)
        except ValueError as error: print(error)


if __name__ == '__main__': main()
