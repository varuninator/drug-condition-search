"""Expand a saved DailyMed corpus to 100 single-ingredient drugs, with checks."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from collect_data import collect, extract_indications, FIELDS, NS

ADDITIONAL = '''losartan valsartan irbesartan candesartan olmesartan enalapril ramipril benazepril
metoprolol atenolol carvedilol bisoprolol propranolol diltiazem verapamil nifedipine
hydrochlorothiazide chlorthalidone furosemide spironolactone torsemide
rosuvastatin pravastatin simvastatin lovastatin ezetimibe fenofibrate gemfibrozil
glipizide glimepiride glyburide pioglitazone sitagliptin linagliptin empagliflozin dapagliflozin canagliflozin acarbose repaglinide
pantoprazole lansoprazole esomeprazole rabeprazole famotidine sucralfate mesalamine sulfasalazine
rizatriptan zolmitriptan naratriptan eletriptan frovatriptan almotriptan
levetiracetam lamotrigine carbamazepine oxcarbazepine lacosamide gabapentin pregabalin zonisamide
escitalopram citalopram paroxetine venlafaxine duloxetine desvenlafaxine bupropion mirtazapine trazodone amitriptyline nortriptyline clomipramine fluvoxamine buspirone
albuterol levalbuterol budesonide fluticasone tiotropium zafirlukast
amoxicillin azithromycin doxycycline cephalexin ciprofloxacin levofloxacin clindamycin metronidazole nitrofurantoin
allopurinol colchicine febuxostat levothyroxine methimazole finasteride tamsulosin oxybutynin solifenacin alendronate risedronate donepezil memantine'''.split()


def inspect(row, source, raw):
    xml = (raw / (row['drug_id'] + '.xml')).read_bytes()
    root = ET.fromstring(xml)
    ingredients = set()
    for item in root.findall('.//h:ingredient', NS):
        if item.get('classCode', '').startswith('ACTI'):
            name = item.find('h:ingredientSubstance/h:name', NS)
            if name is not None and name.text:
                ingredients.add(name.text.strip().lower())
    assert len(ingredients) == 1, 'Not single ingredient'
    ingredient = next(iter(ingredients))
    query_words = re.findall(r'\w+', source['query'].lower())
    words = re.findall(r'\w+', ingredient)
    assert any(words[i:i+len(query_words)] == query_words for i in range(len(words))), 'Ingredient does not match requested drug'
    assert extract_indications(xml) == row['indications'], 'CSV/XML text mismatch'
    assert len(row['indications']) >= 80, 'Suspiciously short indications'
    assert root.find('h:setId', NS).get('root').lower() == row['drug_id'].lower(), 'SET ID mismatch'
    return {'query':source['query'], 'drug_id':row['drug_id'], 'drug_name':row['drug_name'],
            'active_ingredient':ingredient, 'characters':len(row['indications']),
            'sha256':hashlib.sha256(xml).hexdigest(), 'source_url':row['source_url'],
            'opening_passage':row['indications'].split('\n\n')[0], 'checks':'passed'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    raw=args.output/'raw'; raw.mkdir(exist_ok=True)
    # Resume successful work; otherwise start from the existing pilot.
    origin=args.output if (args.output/'drugs.csv').exists() else args.source
    rows=list(csv.DictReader((origin/'drugs.csv').open(encoding='utf-8-sig',newline='')))
    manifest=json.loads((origin/'collection_manifest.json').read_text(encoding='utf-8'))
    sources=manifest['records']
    if origin != args.output:
        for path in (origin/'raw').iterdir():
            if path.is_file(): shutil.copy2(path,raw/path.name)
    reviews=[inspect(row,source,raw) for row,source in zip(rows,sources)]
    failures=[]
    def save():
        temporary=args.output/'drugs.csv.tmp'
        with temporary.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
        temporary.replace(args.output/'drugs.csv')
        (args.output/'collection_manifest.json').write_text(json.dumps({'records':sources,'failures':failures},indent=2),encoding='utf-8')
        (args.output/'dataset_review.json').write_text(json.dumps(reviews,indent=2),encoding='utf-8')
    for drug in ADDITIONAL:
        if len(rows)>=100: break
        if drug in {s['query'] for s in sources}: continue
        print(f'[{len(rows)}/100] Collecting {drug}',flush=True)
        try:
            row,source=collect(drug,raw,20)
            review=inspect(row,source,raw)
            assert row['drug_id'] not in {r['drug_id'] for r in rows}, 'Duplicate SET ID'
            assert review['active_ingredient'] not in {r['active_ingredient'] for r in reviews}, 'Duplicate ingredient'
            assert row['indications'] not in {r['indications'] for r in rows}, 'Duplicate text'
            rows.append(row); sources.append(source); reviews.append(review)
        except Exception as e:
            failures.append({'query':drug,'error':str(e)})
            print(f'  Skipped: {e}',flush=True)
        save()
    save()
    print(f'Collected and structurally checked {len(rows)} drugs; {len(failures)} skipped.',flush=True)
    return 0 if len(rows)==100 else 1


if __name__=='__main__':
    raise SystemExit(main())
