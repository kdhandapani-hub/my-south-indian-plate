"""Build a separate, fail-closed research library; preserve frozen pilot anchors.

Requires openpyxl. All paths are explicit; raw workbooks are never bundled.
This checks source consistency, not independent nutrient accuracy.
"""
import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
from audit_indb import read_records, SELECTED
from prepare_anchor_cases import FIELDS, FLAGS, SOURCE

EXTRA = ['ASC179', 'ASC181', 'BFP272', 'ASC151', 'ASC152', 'BFP178']
REFERENCE = {'ASC144', 'ASC167', 'ASC113', 'ASC179', 'ASC181', 'BFP272', 'ASC151', 'ASC152', 'BFP448'}
NOTES = {
 'ASC113': ['One source plate represents the full batch made with 100 g uncooked rice; it is not a measured cooked plate.'],
 'ASC126': ['Exact salt row repeats; original recipe review required.', 'Milk and curd are recorded; water/cooking method is not established here.'],
 'ASC147': ['Baking soda mapped to baking powder; resolve before using the recipe estimate.', 'Contains wheat and curd.'],
 'ASC385': ['Lemon juice mapped to lemon flesh; nutrient mapping needs review.', 'Contains peanuts.'],
 'ASC386': ['Lemon mapped to lemon flesh; original edible portion needs review.', 'Contains coconut.'],
 'BFP039': ['Green chilli appears twice at different amounts; preparation steps not verified.', 'Lemon mapped to lemon flesh. Contains wheat.'],
 'BFP040': ['Green chilli appears twice at different amounts; preparation steps not verified.', 'Lemon mapped to lemon flesh. Wheat vermicelli variant only.'],
 'BFP041': ['Green chilli appears twice at different amounts; preparation steps not verified.', 'Lemon mapped to lemon flesh.'],
 'BFP043': ['Semolina/vermicelli alternative mapped to semolina; not interchangeable nutrition.', 'Lemon mapped to lemon flesh. Contains wheat and peanuts.'],
 'BFP153': ['500 g grated coconut and milk/coconut-milk alternative require original-method review, including extraction/discard.', 'Raw rice mapped to parboiled rice; yeast mapped to yeast extract. Contains wheat.'],
 'BFP177': ['Two equivalent red-chilli mappings at the same quantity need original-method review.', 'Lemon juice mapped to lemon flesh.'],
 'BFP578': ['Sprouts mapped to boiled mung sprouts; cooking-state correspondence needs review.', 'No water row recorded. Contains wheat and peanuts.'],
 'BFP579': ['Serving unit explicitly marked guessed.', 'Cooking soda mapped to baking powder. Contains wheat, curd and peanuts.'],
 'OSR151': ['Original web recipe and 13-dosa yield not independently inspected.', 'Rice maps to parboiled rice; use this mapped variant only after review.'],
 'ASC179': ['Contains coconut; source bowl has no measured cooked weight.'],
 'ASC181': ['Contains coconut; source bowl has no measured cooked weight.'],
 'BFP272': ['Contains coconut; source small bowl has no measured cooked weight.'],
 'ASC151': ['Generic fat mapped to sunflower oil; benchmark represents this oil variant only.'],
 'ASC152': ['Generic fat mapped to sunflower oil; benchmark represents this oil variant only.'],
 'BFP178': ['Ghee/oil alternative mapped to ghee; do not present as an oil-only or dairy-free recipe.'],
 'BFP448': ['Dry chutney/podi source tablespoon; added oil and accompaniments are excluded.'],
}

def mass(r):
    n = Decimal(str(r['amount']))
    unit, group = r['unit'], str(r['food_code'])[0]
    if unit == 'g': return n
    if unit == 'C': return n * 240
    if unit == 'pinch': return Decimal('0.125')
    if unit == 'sprig' and group in 'GUCA': return n * 2
    if unit == 'ml' and group in 'GHIVXTLKE': return n
    conversions = {
      'tsp': {'G':2,'H':2,'B':2,'U':2,'D':2,'A':2.5,'M':5,'V':2,'T':4,'X':6,'W':6,'I':4,'L':5,'C':.5,'K':5,'E':5},
      'tbsp': {'D':7,'G':7,'H':7,'B':7,'U':7,'F':40,'A':7,'T':13.5,'X':20,'W':20,'I':12,'Z':15,'L':15,'C':5,'K':15,'E':15,'V':8}}
    factor = conversions.get(unit, {}).get(group)
    if factor is None: raise ValueError(f'Unsupported source conversion: {r}')
    return n * Decimal(str(factor))


def build(paths):
    ns, nr = read_records(paths['nutrients']); ss, sr = read_records(paths['servings']); ins, ir = read_records(paths['ingredients'])
    nc, sc = Counter(r['food_code'] for _,r in nr), Counter(r['recipe_code'] for _,r in sr)
    nutrients = {r['food_code']:(row,r) for row,r in nr}
    servings = {r['recipe_code']:(row,r) for row,r in sr}
    recipes=[]
    for code in SELECTED + EXTRA:
        if nc[code] != 1 or sc[code] != 1: raise ValueError(f'Non-unique source key {code}')
        nrow,n = nutrients[code]; srow,s = servings[code]
        ingredients = [(row,r) for row,r in ir if r['recipe_code']==code]
        if not ingredients: raise ValueError(f'Missing ingredients: {code}')
        for _,r in ingredients:
            if not r['food_code'] or not isinstance(r['amount'],(int,float)) or not math.isfinite(r['amount']) or r['amount']<=0:
                raise ValueError(f'Invalid ingredient {code}')
        units = Decimal(str(s['no_of_servings'])) * Decimal(str(s['size_of_servings']))
        if units <= 0 or not str(n['servings_unit']).strip(): raise ValueError(f'Invalid units {code}')
        total = sum((mass(r) for _,r in ingredients),Decimal(0))
        checks={}
        for f in FIELDS:
            actual=n['unit_serving_'+f]
            if not isinstance(actual,(int,float)) or not math.isfinite(actual) or actual<0: raise ValueError(f'Invalid nutrient {code} {f}')
            expected=Decimal(str(n[f]))*total/units/100
            diff=abs(expected-Decimal(str(actual)))
            checks[f]={'absolute_difference':float(diff),'pass':diff<=max(Decimal('.001'),abs(Decimal(str(actual)))*Decimal('.0001'))}
        duplicates=Counter((r['food_code'],r['amount'],r['unit']) for _,r in ingredients)
        dup=sum(v>1 for v in duplicates.values())
        passed=all(c['pass'] for c in checks.values())
        eligible=code in REFERENCE and passed and dup==0
        text=' '.join(str(r['ingredient_name_org'])+' '+str(r['food_name']) for _,r in ingredients).lower()
        present=[label for label,terms in {'dairy':['milk','yogurt','curd','ghee','butter','cream','cheese'],'coconut':['coconut'],'peanut':['peanut','groundnut','ground nut'],'wheat':['wheat','semolina','maida','vermicelli']}.items() if any(t in text for t in terms)]
        role = 'vegetable_side' if code in ['ASC179','ASC181','BFP272'] else 'pulse_dish' if code in ['ASC151','ASC152','BFP178'] else 'accompaniment' if code in ['ASC385','ASC386','BFP448'] else 'broth_or_dal_side' if code in ['ASC167','BFP176','BFP177'] else 'staple'
        recipes.append({'recipe_id':code,'name':n['food_name'],'role':role,'validation_level':'source_consistency_only',
          'use_status':'restricted_source_unit_benchmark' if eligible else 'hold_for_recipe_review',
          'reference_day_candidate':eligible,'personalized_planner_ready':False,
          'source_unit':n['servings_unit'],'batch_servings':s['no_of_servings'],'units_per_serving':s['size_of_servings'],
          'source_batch_units':float(units),'source_batch_ingredient_mass_g':float(total),'measured_cooked_unit_weight_g':None,
          'source_unit_nutrients':{f:n['unit_serving_'+f] for f in FIELDS},'internal_consistency_checks':checks,
          'duplicate_mapped_ingredient_groups':dup,'recorded_ingredient_conflicts':present,'allergen_absence_verified':False,
          'ingredient_names':[r['ingredient_name_org'].strip() for _,r in ingredients],
          'ingredients':[{'source_row':row,'name':r['ingredient_name_org'].strip(),'amount':r['amount'],'unit':r['unit'],'mapped_food_code':r['food_code'],'mapped_food_name':r['food_name']} for row,r in ingredients],
          'source_locators':{'nutrients':{'url':SOURCE+'INDB.xlsx','sheet':ns,'row':nrow},'servings':{'url':SOURCE+'recipes_servingsize.xlsx','sheet':ss,'row':srow},'ingredients':{'url':SOURCE+'recipes.xlsx','sheet':ins,'rows':[row for row,_ in ingredients]}},
          'serving_source_remarks':[s.get('remarks_1'),s.get('remarks_2')],
          'flags':FLAGS.get(code,NOTES.get(code,[])), 'human_review_status':'pending','clinical_validation':False})
    return {'dataset_version':'library-v0.2','prepared_date':'2026-11-15','source_sha256':{k:hashlib.sha256(Path(p).read_bytes()).hexdigest() for k,p in paths.items()},
      'validation_scope':'Source joins, ingredient mappings, source-unit arithmetic and triage; not independent nutrient reconstruction or clinical approval.',
      'limits':['Unmeasured cooked yield: source units only; no cooked-gram scaling.', 'Missing-to-zero upstream handling: numeric completeness does not prove nutrient or allergen completeness.', 'No inferred total sugar, glucose response, age-derived targets or allergy clearance.', 'Dataset reuse permission unresolved: local research only.'],
      'recipes':recipes}


def main():
    p=argparse.ArgumentParser()
    for k in ['nutrients','servings','ingredients','code']: p.add_argument('--'+k,required=True)
    p.add_argument('--output',default='data/library/recipes_v0.2.json')
    args=p.parse_args(); data=build({k:getattr(args,k) for k in ['nutrients','servings','ingredients','code']})
    out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'recipes':len(data['recipes']),'reference_candidates':sum(r['reference_day_candidate'] for r in data['recipes']),'checks_passed':sum(c['pass'] for r in data['recipes'] for c in r['internal_consistency_checks'].values()),'checks_total':len(data['recipes'])*len(FIELDS)}))
if __name__=='__main__':main()
