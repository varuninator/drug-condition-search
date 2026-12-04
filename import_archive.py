"""Build a larger corpus from nested DailyMed archives without extracting images."""
import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from collect_data import NS, FIELDS, extract_indications
from keyword_search import DATASET_FILENAME


def plain(node):
    return re.sub(r'\s+', ' ', ''.join(node.itertext())).strip() if node is not None else ''


def parse_label(xml):
    root=ET.fromstring(xml)
    code=root.find('h:code',NS)
    if code is None or code.get('code')!='34391-3': raise ValueError('not_human_prescription')
    ingredients={}; moieties={}; products=[]; forms=set(); routes=set()
    for item in root.findall('.//h:ingredient',NS):
        if not item.get('classCode','').startswith('ACTI'): continue
        sub=item.find('h:ingredientSubstance',NS)
        if sub is None: continue
        name=plain(sub.find('h:name',NS)).lower(); code=sub.find('h:code',NS)
        if not name or code is None or not code.get('code'): raise ValueError('missing_ingredient_identifier')
        ingredients[code.get('code')]=name
        active=sub.findall('h:activeMoiety/h:activeMoiety',NS)
        if not active: raise ValueError('missing_active_moiety')
        for moiety in active:
            mc=moiety.find('h:code',NS); mn=plain(moiety.find('h:name',NS)).lower()
            if mc is None or not mc.get('code') or not mn: raise ValueError('missing_active_moiety')
            moieties[mc.get('code')]=mn
    if len(ingredients)!=1 or len(moieties)!=1: raise ValueError('multiple_or_unknown_ingredients')
    for product in root.findall('.//h:manufacturedProduct/h:manufacturedProduct',NS):
        name=plain(product.find('h:name',NS))
        if name and name not in products: products.append(name)
        form=product.find('h:formCode',NS)
        if form is not None and form.get('displayName'): forms.add(form.get('displayName'))
    for route in root.findall('.//h:routeCode',NS):
        if route.get('displayName'): routes.add(route.get('displayName'))
    text=extract_indications(xml)
    if len(text)<80: raise ValueError('missing_or_short_indications')
    sid=root.find('h:setId',NS); version=root.find('h:versionNumber',NS); effective=root.find('h:effectiveTime',NS)
    if sid is None or not sid.get('root'): raise ValueError('missing_setid')
    ingredient_id,ingredient=next(iter(ingredients.items())); moiety_id,moiety=next(iter(moieties.items()))
    name=' / '.join(products) or ingredient.upper()
    if ingredient.lower() not in name.lower(): name+=f' ({ingredient.upper()})'
    name+=' — '+', '.join(sorted(forms)) if forms else ''
    name+='; '+', '.join(sorted(routes)) if routes else ''
    return {'setid':sid.get('root').lower(),'ingredient_id':ingredient_id,'active_ingredient':ingredient,
            'moiety_id':moiety_id,'moiety_name':moiety,'title':name,'indications':text,
            'effective_date':effective.get('value','') if effective is not None else '',
            'spl_version':version.get('value','') if version is not None else '',
            'xml_sha256':hashlib.sha256(xml).hexdigest()}


def verify(data):
    with (data/DATASET_FILENAME).open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    seen=set(); texts=set(); reviews=[]
    for row in rows:
        info=parse_label((data/'raw'/(row['drug_id']+'.xml')).read_bytes())
        if info['setid']!=row['drug_id'] or info['indications']!=row['indications']: raise ValueError('XML mismatch')
        if info['moiety_id'] in seen: raise ValueError('Duplicate active moiety')
        if row['indications'] in texts: raise ValueError('Duplicate indication text')
        if not row['source_url'].endswith(row['drug_id']): raise ValueError('Source mismatch')
        seen.add(info['moiety_id']); texts.add(row['indications'])
        reviews.append({'query':info['moiety_name'],'drug_id':row['drug_id'],'drug_name':row['drug_name'],
                        'active_ingredient':info['active_ingredient'],'moiety_id':info['moiety_id'],
                        'moiety_name':info['moiety_name'],'characters':len(row['indications']),
                        'sha256':info['xml_sha256'],'source_url':row['source_url'],'checks':'passed'})
    (data/'dataset_review.json').write_text(json.dumps(reviews,indent=2),encoding='utf-8')
    print(f'Verified {len(rows)} unique active-moiety records against their XML.',flush=True)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path); p.add_argument('--source',type=Path)
    p.add_argument('--output',type=Path,required=True); p.add_argument('--target',type=int,default=500)
    p.add_argument('--expected-md5',default='aae90b0c360e6fac6cb5775a3febf542')
    p.add_argument('--verify-only',action='store_true'); args=p.parse_args()
    if args.verify_only: verify(args.output); return
    if not args.archive or not args.source: p.error('--archive and --source are required')
    output_dataset=args.output/DATASET_FILENAME
    if output_dataset.exists(): p.error('Output already has a corpus; choose a fresh folder')
    args.output.mkdir(parents=True,exist_ok=True); raw=args.output/'raw'; raw.mkdir(exist_ok=True)
    manifest=json.loads((args.source/'collection_manifest.json').read_text(encoding='utf-8'))
    source_dataset=args.source/DATASET_FILENAME
    if not source_dataset.exists():
        source_dataset=args.source/'drugs.csv'
    with source_dataset.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    if args.target<len(rows): p.error('Target must preserve existing records')
    used=set(); used_text=set()
    for row in rows:
        path=args.source/'raw'/(row['drug_id']+'.xml'); info=parse_label(path.read_bytes())
        if info['moiety_id'] in used: raise ValueError('Existing corpus has duplicate active moieties')
        used.add(info['moiety_id']); used_text.add(row['indications']); shutil.copy2(path,raw/path.name)
    original_count=len(rows); sources=list(manifest['records']); candidates={}; skipped=Counter(); errors=[]
    digest=hashlib.md5()
    with args.archive.open('rb') as f:
        for block in iter(lambda:f.read(8*1024*1024),b''): digest.update(block)
    if digest.hexdigest().lower()!=args.expected_md5.lower():
        raise ValueError('Archive checksum mismatch. Obtain a clean archive before importing.')
    with ZipFile(args.archive) as outer:
        packages=[x for x in outer.infolist() if x.filename.startswith('prescription/') and x.filename.endswith('.zip')]
        for n,item in enumerate(packages,1):
            try:
                with ZipFile(io.BytesIO(outer.read(item))) as inner:
                    for member in inner.namelist():
                        if not member.lower().endswith('.xml'): continue
                        info=parse_label(inner.read(member)); key=info['moiety_id']
                        if key in used: skipped['already_in_original_corpus']+=1; continue
                        if info['indications'] in used_text: skipped['duplicate_existing_text']+=1; continue
                        info['archive_member']=item.filename; info['xml_member']=member
                        # Prefer newer effective dates, then deterministic SET ID order.
                        rank=(info['effective_date'],info['setid'])
                        if key not in candidates or rank>(candidates[key]['effective_date'],candidates[key]['setid']): candidates[key]=info
            except ValueError as e: skipped[str(e)]+=1
            except Exception as e: errors.append({'member':item.filename,'error':str(e)})
            if n%500==0: print(f'Scanned {n}/{len(packages)} packages',flush=True)
        # Fixed hash ordering avoids choosing only alphabetically early drugs.
        selected=sorted(candidates.values(),key=lambda x:hashlib.sha256(x['moiety_id'].encode()).hexdigest())
        for info in selected:
            if len(rows)>=args.target: break
            if info['indications'] in used_text: skipped['duplicate_selected_text']+=1; continue
            with ZipFile(io.BytesIO(outer.read(info['archive_member']))) as inner: xml=inner.read(info['xml_member'])
            (raw/(info['setid']+'.xml')).write_bytes(xml)
            rows.append(dict(zip(FIELDS,[info['setid'],info['title'],info['indications'],
                'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid='+info['setid']])))
            sources.append({k:v for k,v in info.items() if k!='indications'} | {'query':info['moiety_name'],
                'source_archive':args.archive.name,'xml_url':'https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/'+info['setid']+'.xml'})
            used_text.add(info['indications'])
    if len(rows)!=args.target: raise ValueError(f'Only {len(rows)} unique records available')
    if errors: raise ValueError(f'Archive read errors: {errors}; repair the archive before importing.')
    with output_dataset.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    (args.output/'collection_manifest.json').write_text(json.dumps({'records':sources,'failures':errors},indent=2),encoding='utf-8')
    shutil.copy2(args.source/'synonyms.json',args.output/'synonyms.json')
    stats={'records':len(rows),'preserved_original_records':original_count,'added_records':len(rows)-original_count,
           'eligible_new_moieties':len(candidates),'archive':args.archive.name,'archive_md5':digest.hexdigest(),
           'normalization':'One SPL activeMoiety UNII per document; require one active ingredient UNII. No heuristic salt stripping.',
           'selection':'Preserve original records; newest effective date per new moiety; fixed SHA256 ordering to target.',
           'skipped':dict(skipped),'errors':errors,'evaluation_status':'Previous 100-document metrics do not apply; expanded judgments required.'}
    (args.output/'import_report.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    verify(args.output)
    print(json.dumps(stats,indent=2),flush=True)

if __name__=='__main__': main()
