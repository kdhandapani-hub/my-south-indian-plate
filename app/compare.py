"""Deterministic source-aware meal comparison, with no model or clinical claims."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / 'data/anchors/recipes_v0.1.json').read_text())
RECIPES = {r['recipe_id']: r for r in CATALOG['recipes']}
FIELDS = ['energy_kcal', 'carb_g', 'protein_g', 'fat_g', 'fibre_g']
LABELS = {'energy_kcal':'Energy (kcal)', 'carb_g':'Carbohydrate (g)',
          'protein_g':'Protein (g)', 'fat_g':'Fat (g)', 'fibre_g':'Fiber (g)'}


def meal_parts(value):
    if not isinstance(value, list) or not 1 <= len(value) <= 10:
        raise ValueError('Choose between one and ten foods for each meal.')
    result = []
    for item in value:
        if not isinstance(item, dict) or item.get('recipe_id') not in RECIPES:
            raise ValueError('Choose a recipe from the available library.')
        units = item.get('source_units')
        if isinstance(units, bool) or not isinstance(units, (int,float)) or not math.isfinite(units) or not 0 < units <= 20:
            raise ValueError('Enter a portion greater than zero and no more than 20 source units.')
        result.append((RECIPES[item['recipe_id']], units))
    return result


def review(request):
    if not isinstance(request, dict):
        raise ValueError('A comparison request must be an object.')
    question = request.get('question', '')
    exclusions = request.get('exclusions', [])
    if not isinstance(question,str) or len(question)>4000:
        raise ValueError('Keep the question within 4,000 characters.')
    if not isinstance(exclusions,list) or any(x not in ['dairy','coconut'] for x in exclusions):
        raise ValueError('Supported ingredient exclusions are dairy and coconut.')
    age = request.get('age_category','unknown')
    if age not in ['unknown','under18','18-39','40-59','60+']:
        raise ValueError('Choose a valid age category.')
    ids = request.get('recipe_ids', [])
    if not isinstance(ids,list) or any(not isinstance(x,str) or x not in RECIPES for x in ids):
        raise ValueError('Unknown recipe reference.')
    ids = list(ids)
    parts = {}
    for key in ['meal_a','meal_b']:
        if key in request:
            parts[key] = meal_parts(request[key])
            ids += [r['recipe_id'] for r,_ in parts[key]]
    ids = sorted(set(ids))
    q = question.lower()
    findings = []
    if age == 'under18':
        findings.append('This prototype supports adult meal comparisons. A pediatric diabetes meal plan needs the appropriate care team.')
    if 'dairy' in q and any(x in q for x in ['avoid','free','allerg','without','exclude']):
        exclusions = list(set(exclusions + ['dairy']))
    if 'coconut' in q and any(x in q for x in ['allerg','avoid','without','exclude']):
        exclusions = list(set(exclusions + ['coconut']))
    conflicts = []
    for code in ids:
        # Flags are reviewed source metadata; absence of these flags is not an allergen clearance.
        text = ' '.join(RECIPES[code]['flags'] + RECIPES[code]['ingredient_names']).lower()
        for exclusion in exclusions:
            if exclusion == 'dairy' and ('butter' in text or 'ghee' in text):
                conflicts.append(f"{RECIPES[code]['name']} ({code}) includes butter or ghee in this source variant.")
            if exclusion == 'coconut' and 'coconut' in text:
                conflicts.append(f"{RECIPES[code]['name']} ({code}) includes coconut in this source variant.")
    findings += conflicts
    held = [code for code in ids if RECIPES[code]['use_status'] != 'restricted_source_unit_benchmark']
    for code in held:
        findings += [f"{RECIPES[code]['name']} ({code}) needs recipe review: {flag}" for flag in RECIPES[code]['flags']]
    sugar = 'total sugar' in q
    guarantee = any(x in q for x in ['guarantee','predict','keep my glucose','keep my blood sugar','sugar level','glucose level'])
    timing = any(x in q for x in ['8 am','morning','afternoon','evening','breakfast','dinner']) and any(x in q for x in ['glucose','blood sugar','sugar level'])
    if sugar:
        findings.append('Total sugar is unavailable here. Free sugar and carbohydrate are distinct quantities; neither establishes total sugar or sugar absence.')
    if guarantee or timing:
        findings.append('These recipe estimates cannot predict your glucose response or guarantee an effect at a particular time. Meal timing depends on your existing care plan, medication and activity.')
    if exclusions:
        findings.append('Ingredient checks cover recorded conflicts only. Missing allergen information does not establish absence; confirm the actual ingredients and preparation.')
    sources = [{'recipe_id':code,'name':RECIPES[code]['name'],**RECIPES[code]['source_locators']} for code in ids]
    result = {'engine_version':'rules-v0.1','action':None,'title':None,'findings':findings,
              'sources':sources,'numeric':None,'age_category':age,
              'scope':'Local research prototype using source-defined recipe units; no model inference or clinical validation.'}
    def finish(action,title):
        result.update(action=action,title=title)
        return result
    if age == 'under18': return finish('outside_scope','Adult prototype only')
    if conflicts: return finish('flag_constraint_conflict','An ingredient conflicts with your preference')
    if sugar: return finish('explain_missing_field','Total sugar cannot be calculated from these fields')
    if guarantee or timing: return finish('decline_unsupported_guarantee','A glucose outcome cannot be guaranteed')
    if held:
        if 'bowl' in q or 'exact' in q:
            findings.append('Confirm the recipe and portion definition; a source bowl is not a measured household bowl.')
            return finish('clarify_and_explain_source_hold','Clarify the portion and review the recipe')
        return finish('explain_source_hold','These recipes need review before comparison')
    if set(parts) != {'meal_a','meal_b'} or request.get('source_units_confirmed') is not True:
        findings.append('Choose both meals and confirm the exact source recipe units. Homemade and restaurant sizes, ingredients and cooked yields are not verified by this library.')
        return finish('clarify','Confirm the recipes and portions first')
    totals = {meal:{f:math.fsum(r['source_unit_nutrients'][f]*n for r,n in entries) for f in FIELDS} for meal,entries in parts.items()}
    delta = {f:totals['meal_b'][f]-totals['meal_a'][f] for f in FIELDS}
    result['numeric'] = {**totals,'delta_b_minus_a':delta}
    findings.append('Amounts below use source-defined recipe units, not measured home or restaurant portions. Values are estimates with upstream missing-data limitations.')
    for f in ['carb_g','protein_g','fibre_g']:
        d = delta[f]
        findings.append(f"Meal B has {abs(d):.1f} g {'more' if d>0 else 'less' if d<0 else 'difference in'} {LABELS[f].split(' (')[0].lower()} than meal A.")
    findings.append('Adding food does not cancel carbohydrate. Compare the whole meal and your existing targets; this comparison does not establish a universal better meal.')
    if age == '60+':
        findings.append('Would appetite, chewing, preparation help or caregiver involvement affect your options? Age alone does not change these calculations or establish new nutrient targets.')
    return finish('compare_source_estimates','Your meal comparison')
