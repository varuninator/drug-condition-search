"""Conservative, rule-based condition lookup in saved drug indication text."""
import argparse
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path
from keyword_search import DEFAULT_DATA, load_documents, tokenize

# A small transparent vocabulary, not a complete biomedical ontology.
CONDITIONS = {
    "Hypertension": ["hypertension"],
    "Ocular hypertension": ["ocular hypertension", "intraocular hypertension"],
    "Glaucoma": ["glaucoma"],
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
    "Epilepsy / seizures": ["epilepsy", "seizure", "seizures", "anticonvulsant drug"],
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
    "Supraventricular tachycardia": [
        "supraventricular tachycardia",
        "supraventricular tachycardias",
        "paroxysmal supraventricular tachycardia",
        "paroxysmal supraventricular tachycardias",
        "psvt",
    ],
    "Atrial fibrillation": ["atrial fibrillation", "non-valvular atrial fibrillation"],
    "Ventricular tachycardia": ["ventricular tachycardia"],
    "Ventricular fibrillation": ["ventricular fibrillation"],
    "Pancreatitis": ["pancreatitis"],
    "Osteoarthritis": ["osteoarthritis"],
    "Rheumatoid arthritis": ["rheumatoid arthritis"],
    "Ankylosing spondylitis": ["ankylosing spondylitis"],
    "Gout": ["gout", "gouty arthritis"],
    "Plaque psoriasis": ["plaque psoriasis"],
    "Atopic dermatitis": ["atopic dermatitis"],
    "Acne vulgaris": ["acne vulgaris"],
    "Candidiasis": ["candidiasis", "candida albicans"],
    "Tinea versicolor": ["tinea versicolor"],
    "Dermatomyositis": ["dermatomyositis"],
    "Influenza": ["influenza", "influenza a", "influenza b"],
    "Acute mountain sickness": ["acute mountain sickness"],
    "Sjogren syndrome": ["sjogren s disease", "sjogren syndrome"],
    "Schizophrenia": ["schizophrenia"],
    "Attention-deficit/hyperactivity disorder (ADHD)": [
        "attention deficit disorder with hyperactivity",
        "attention deficit hyperactivity disorder",
        "adhd",
    ],
    "Narcolepsy": ["narcolepsy"],
    "Parkinson disease": ["parkinsonism", "parkinson s disease", "parkinson disease"],
    "Alzheimer disease": ["alzheimer s disease", "alzheimer disease"],
    "Dementia": ["dementia"],
    "Insomnia": ["insomnia"],
    "Nausea and vomiting": ["nausea and vomiting", "nausea or vomiting"],
    "Acute pain": ["acute pain", "pain severe enough to require an opioid analgesic"],
    "Labor pain": ["pain during labor", "labor pain"],
    "Spasticity": ["spasticity"],
    "Benign prostatic hyperplasia": ["benign prostatic hyperplasia", "bph"],
    "Diabetes insipidus": ["diabetes insipidus"],
    "Hypokalemia": ["hypokalemia", "hypokalaemia"],
    "Deep vein thrombosis": ["deep vein thrombosis", "dvt"],
    "Pulmonary embolism": ["pulmonary embolism"],
    "Stroke": ["stroke"],
    "Organ transplant rejection": ["organ rejection", "transplant rejection"],
    "Vasodilatory shock": ["vasodilatory shock"],
    "Hepatitis B": ["hepatitis b virus infection", "hepatitis b"],
    "HIV-1 infection": ["human immunodeficiency virus type 1", "hiv 1 infection", "hiv-1 infection"],
    "Breast cancer": ["breast cancer"],
    "Multiple myeloma": ["multiple myeloma"],
    "Non-small cell lung cancer": ["non small cell lung cancer", "nsclc"],
    "Colorectal cancer": ["colorectal cancer", "colon cancer"],
    "Prostate cancer": ["prostate cancer"],
    "Acute lymphoblastic leukemia": ["acute lymphoblastic leukemia", "acute lymphocytic leukemia"],
    "Lymphoma": ["lymphoma"],
    "Primary biliary cholangitis": ["primary biliary cholangitis", "pbc"],
    "Keratoconus": ["keratoconus"],
    "Presbyopia": ["presbyopia"],
    "Pregnancy prevention": ["prevention of pregnancy", "prevent pregnancy"],
    "Chronic occlusive arterial disease": ["chronic occlusive arterial disease"],
    "Intermittent claudication": ["intermittent claudication"],
    "Iron deficiency anemia": ["iron deficiency anemia", "iron deficiency anaemia"],
    "Hyperuricemia": ["hyperuricemia", "hyperuricaemia"],
    "Allergic conditions": ["allergic conditions"],
    "Acute bacterial sinusitis": ["acute bacterial sinusitis"],
    "Corneal ectasia": ["corneal ectasia"],
    "Multiple sclerosis": ["multiple sclerosis"],
    "Renal cell carcinoma": ["renal cell carcinoma"],
    "Ovarian cancer": ["ovarian cancer"],
    "Thyroid cancer": ["thyroid cancer"],
    "Chronic myeloid leukemia": ["chronic myeloid leukemia"],
    "Endometriosis": ["endometriosis"],
    "Hypothyroidism": ["hypothyroidism"],
    "Kidney stones": ["kidney stones", "nephrolithiasis"],
    "Acute coronary syndrome": ["acute coronary syndrome"],
    "Systemic embolism": ["systemic embolism"],
    "Dry mouth": ["dry mouth", "xerostomia"],
    "Corticosteroid-responsive dermatoses": ["corticosteroid responsive dermatoses"],
    "Tenosynovial giant cell tumor": ["tenosynovial giant cell tumor", "tgct"],
    "Ovarian stimulation": ["controlled ovarian hyperstimulation"],
    "Obesity": ["exogenous obesity", "obesity"],
    "Neurotrophic keratitis": ["neurotrophic keratitis"],
    "Polycythemia vera": ["polycythemia vera"],
    "Erythrocytosis": ["erythrocytosis"],
    "Respiratory syncytial virus infection": ["respiratory syncytial virus", "rsv"],
    "Age-related macular degeneration": ["age related macular degeneration", "macular degeneration"],
    "Anemia": ["anemia", "anaemia"],
    "Beta thalassemia": ["beta thalassemia", "beta-thalassemia"],
    "Myelodysplastic syndromes": ["myelodysplastic syndrome", "myelodysplastic syndromes"],
    "Diabetes mellitus": ["diabetes mellitus"],
    "Cystinuria": ["cystinuria"],
    "Warts": ["common warts", "plantar warts", "warts"],
    "Conjunctivitis": ["conjunctivitis"],
    "Phenylketonuria": ["phenylketonuria", "pku"],
    "Thrombotic thrombocytopenic purpura": ["thrombotic thrombocytopenic purpura", "ttp"],
    "Overactive bladder": ["overactive bladder", "oab", "urge urinary incontinence", "urinary frequency"],
    "Gallstones": ["gallbladder stones", "gallstones"],
    "Iron overload": ["iron overload"],
    "Melanoma": ["melanoma"],
    "Myasthenia gravis": ["myasthenia gravis"],
    "Familial Mediterranean fever": ["familial mediterranean fever"],
    "Heparin-induced thrombocytopenia": ["heparin induced thrombocytopenia"],
    "Systemic lupus erythematosus": ["systemic lupus erythematosus", "sle"],
    "Lupus nephritis": ["lupus nephritis"],
    "Lower urinary tract symptoms": ["lower urinary tract symptoms"],
    "Cystic fibrosis": ["cystic fibrosis"],
    "Hyperpigmentation": ["hyperpigmentation", "melasma", "chloasma"],
    "Pulmonary arterial hypertension": ["pulmonary arterial hypertension"],
    "Hemophilia A": ["hemophilia a"],
    "Hemophilia B": ["hemophilia b"],
    "Type 1 diabetes mellitus": ["type 1 diabetes", "type i diabetes"],
    "Osteoporosis": ["osteoporosis"],
    "Mastocytosis": ["mastocytosis"],
    "Idiopathic pulmonary fibrosis": ["idiopathic pulmonary fibrosis", "ipf"],
    "Duchenne muscular dystrophy": ["duchenne muscular dystrophy", "dmd"],
    "Hepatic encephalopathy": ["hepatic encephalopathy"],
    "Hypotension": ["hypotension"],
    "Cytomegalovirus retinitis": ["cytomegalovirus retinitis", "cmv retinitis"],
    "Respiratory distress syndrome": ["respiratory distress syndrome"],
    "Spinal muscular atrophy": ["spinal muscular atrophy", "sma"],
    "Hypoactive sexual desire disorder": ["hypoactive sexual desire disorder", "hsdd"],
    "Onychomycosis": ["onychomycosis", "tinea unguium"],
    "Anaphylaxis": ["anaphylaxis"],
    "Glycogen storage disease type Ia": ["glycogen storage disease type ia", "gsdia"],
    "Chronic myelogenous leukemia": ["chronic myelogenous leukemia", "cml"],
    "Dystrophic epidermolysis bullosa": ["dystrophic epidermolysis bullosa"],
    "Tourette disorder": ["tourette s disorder", "tourette disorder"],
    "Psychotic disorders": ["psychotic disorders"],
    "Hepatocellular carcinoma": ["hepatocellular carcinoma", "hcc"],
    "Testicular cancer": ["testicular cancer", "germ cell testicular cancer"],
    "Mucopolysaccharidosis VII": ["mucopolysaccharidosis vii", "mps vii"],
    "Hyperphenylalaninemia": ["hyperphenylalaninemia"],
    "Thrombosis": ["thrombosis"],
    "Hepatic injury": ["hepatic injury"],
    "Travelers' diarrhea": ["travelers diarrhea"],
    "Complicated intra-abdominal infection": ["complicated intra abdominal infections", "complicated intra abdominal infection"],
    "Acute hypotension": ["acute hypotension"],
    "Ophthalmic bacterial infections": ["external infections of the eye"],
    "Cystine stone formation": ["cystine stone formation"],
    "Painful musculoskeletal conditions": ["painful musculoskeletal conditions", "painful musculoskeletal condition"],
    "Acute bacterial infections": ["susceptible strains of the designated microorganisms"],
}


def phrase_in(text, phrase):
    def normalized_tokens(value):
        folded = unicodedata.normalize("NFKD", value)
        ascii_text = "".join(char for char in folded if not unicodedata.combining(char))
        return " ".join(tokenize(ascii_text))

    return (' ' + normalized_tokens(phrase) + ' ') in (' ' + normalized_tokens(text) + ' ')


def extract_conditions(text):
    """Accept explicit affirmative indication sentences; omit uncertain claims.

    Deliberately conservative: no inference from a bare condition mention.
    Each returned condition has the original sentence for human verification.
    """
    found = {}
    list_context = False
    for paragraph in re.split(r'\n\s*\n', text):
        for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])', paragraph):
            # A preceding list heading must not turn a negative sentence into
            # positive evidence. End inherited context at explicit exclusions.
            if re.search(r'\b(?:not (?:\w+\s+){0,2}indicated|contraindicated|should not|not recommended|not approved)\b', sentence, re.I) and not re.search(r'\bindicated\s+(?:for|in|as|to)\b', sentence.split('not')[0], re.I):
                list_context = False
                continue
            # A limitations block is not affirmative indication evidence.
            if re.search(r'Limitations? of Use', sentence, re.I):
                list_context = False
            sentence = re.split(r'Limitations? of Use', sentence, flags=re.I)[0].strip()
            if not sentence:
                continue
            positive = re.search(
                r'\bindicated\b(?:\s*[-–—]\s*)?(?:\s+(?:only|solely|specifically))?\s*(?:for|in|as|to|:)',
                sentence,
                re.I,
            )
            if positive and re.search(r'\bnot\s*$', sentence[:positive.start()], re.I):
                continue
            if not positive and not list_context:
                # Some older labels omit "indicated", using this explicit phrasing.
                positive = re.match(r'For the relief of symptoms of\b', sentence, re.I)
            if not positive and not list_context:
                continue
            if positive:
                scope = sentence[positive.start():]
                list_context = sentence.rstrip().endswith(':')
                negative_clause = re.search(
                    r'\b(?:not indicated|not (?:been )?established|not recommended|not approved|contraindicated|should not)\b',
                    scope[positive.end() - positive.start():],
                    re.I,
                )
                if negative_clause:
                    scope = scope[:positive.end() - positive.start() + negative_clause.start()]
            else:
                scope = sentence
            for condition, aliases in CONDITIONS.items():
                if condition == 'Hypertension' and re.search(r'\b(?:ocular|intraocular|pulmonary(?: arterial)?) hypertension\b', scope, re.I):
                    # These are different indications from systemic hypertension.
                    remainder = re.sub(r'\b(?:ocular|intraocular|pulmonary(?: arterial)?) hypertension\b', '', scope, flags=re.I)
                    if not phrase_in(remainder, 'hypertension'):
                        continue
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
