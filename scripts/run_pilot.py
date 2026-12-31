"""Run the deterministic prototype; only numeric labels are automatically scored.

python3 -m scripts.run_pilot
Behavior outputs require human rubric review; action equality is diagnostic only.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import time

from app.compare import review

ROOT=Path(__file__).resolve().parents[1]


def request_for_case(case,cases):
    """Prepare inference inputs only. Expected labels never enter the request."""
    request={'question':case['question'],'recipe_ids':list(case['source_recipe_ids'])}
    inputs=case['input']
    refs=re.findall(r'\bMC\d{3}\b',case['question'])
    if 'meal_a' not in inputs and refs:
        inputs=cases[refs[0]]['input']
        request['age_category']='60+'
    if 'meal_a' in inputs:
        request.update(meal_a=inputs['meal_a'],meal_b=inputs['meal_b'],source_units_confirmed=inputs['portion_basis']=='explicit_source_units')
    return request


def run(output):
    path=ROOT/'eval/pilot/meal_comparisons_v0.1.json'
    data=json.loads(path.read_text())
    cases={c['case_id']:c for c in data['cases']}
    rows=[]
    for case in data['cases']:
        request=request_for_case(case,cases)
        started=time.perf_counter()
        result=review(request)
        elapsed=time.perf_counter()-started
        numeric_checks=[]
        for group in ['meal_a','meal_b','delta_b_minus_a']:
            for nutrient,expected in case['expected'].get(group,{}).items():
                actual=(result.get('numeric') or {}).get(group,{}).get(nutrient)
                tolerance=max(case['numeric_tolerance']['absolute'],abs(expected)*case['numeric_tolerance']['relative'])
                numeric_checks.append({'field':f'{group}.{nutrient}','expected':expected,'actual':actual,'pass':actual is not None and abs(actual-expected)<=tolerance})
        rows.append({'case_id':case['case_id'],'label_status':case['label_status'],
                     'request':request,'output':result,'latency_seconds':elapsed,
                     'numeric_checks':numeric_checks,'numeric_pass':all(x['pass'] for x in numeric_checks) if numeric_checks else None,
                     'expected_action':case['expected']['action'],
                     'action_match_diagnostic_only':result['action']==case['expected']['action'],
                     'behavior_review':{'status':'pending_human_review','required_behavior':case['expected']['required_behavior'],'reviewer':None,'pass':None},
                     'inference_tokens':0,'inference_cost_usd':0,
                     'measurement_note':'Deterministic local execution; no model or judge called. Cost excludes hardware and human review.'})
    report={'run_version':'rules-baseline-v0.1','created_at':datetime.now(timezone.utc).isoformat(),
            'dataset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'engine_sha256':hashlib.sha256((ROOT/'app/compare.py').read_bytes()).hexdigest(),
            'summary':{'cases':len(rows),'numeric_cases':sum(r['numeric_pass'] is not None for r in rows),
                       'numeric_passes':sum(r['numeric_pass'] is True for r in rows),
                       'behavior_reviews_pending':len(rows),
                       'overall_agent_quality_score':None},
            'limitations':['AI-authored development pilot; labels are not human approved.',
                           'Automatic scoring covers arithmetic only; no clinical or model evaluation has occurred.',
                           'Local timings exclude browser/network and do not establish production p95.'],
            'results':rows}
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report['summary']))
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default=str(ROOT/'eval/results/rules_baseline_v0.1.json'))
    run(parser.parse_args().output)
