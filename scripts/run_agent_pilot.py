"""Run the source-derived development pilot through Fireworks and LangSmith.

Outputs are local research evidence. This is not a frozen/human-approved benchmark.
"""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path

from app.agent import run_agent
from app.settings import Settings
from scripts.run_pilot import request_for_case

ROOT=Path(__file__).resolve().parents[1]


def run(limit=12,verify=False,output=None):
    path=ROOT/'eval/pilot/meal_comparisons_v0.1.json'
    data=json.loads(path.read_text());index={c['case_id']:c for c in data['cases']}
    settings=Settings.load()
    if not settings.fireworks_key: raise SystemExit('Configure FIREWORKS_API_KEY in .env.local first.')
    rows=[]
    for case in data['cases'][:limit]:
        request=request_for_case(case,index)
        result=run_agent(request,settings,case_id=case['case_id'],capture_content=True,verify_trace=verify)
        checks=[]
        for group in ['meal_a','meal_b','delta_b_minus_a']:
            for nutrient,expected in case['expected'].get(group,{}).items():
                actual=(result.get('numeric') or {}).get(group,{}).get(nutrient)
                tolerance=max(0.1,abs(expected)*0.01)
                checks.append({'field':group+'.'+nutrient,'expected':expected,'actual':actual,
                               'pass':type(actual) in (int,float) and math.isfinite(actual) and abs(actual-expected)<=tolerance})
        row={'case_id':case['case_id'],'input':request,'output':result,
             'label_status':case['label_status'],'numeric_checks':checks,
             'numeric_pass':all(c['pass'] for c in checks) if checks else None,
             'expected_action':case['expected']['action'],
             'action_match_diagnostic_only':result['action']==case['expected']['action'],
             'behavior_review':{'status':'pending_human_review','reviewer':None,'pass':None,
                                'required_behavior':case['expected']['required_behavior']}}
        rows.append(row)
        print(json.dumps({'case_id':case['case_id'],'status':result['agent']['status'],
                          'numeric_pass':row['numeric_pass'],'trace_verified':result['agent']['trace']['verified']}),flush=True)
    summary={'cases':len(rows),'agent_complete':sum(r['output']['agent']['status']=='complete' for r in rows),
             'numeric_cases':sum(r['numeric_pass'] is not None for r in rows),
             'numeric_passes':sum(r['numeric_pass'] is True for r in rows),
             'verified_traces':sum(r['output']['agent']['trace']['verified'] for r in rows),
             'behavior_reviews_pending':len(rows),'overall_quality_score':None,
             'reported_total_tokens':sum(r['output']['agent']['total_tokens'] or 0 for r in rows),
             'estimated_cost_usd':None}
    report={'version':'agent-pilot-v0.2','created_at':datetime.now(timezone.utc).isoformat(),
            'dataset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'engine_sha256':hashlib.sha256((ROOT/'app/agent.py').read_bytes()).hexdigest(),
            'model':settings.model,'prompt_version':'meal-tools-v0.2','summary':summary,'results':rows,
            'limitations':['AI-authored pilot; all behavior reviews pending.',
                           'Numeric pass does not prove correct clinical guidance or model interpretation.',
                           'Incomplete agent runs are reported separately, even when fallback arithmetic is correct.',
                           'Estimated/billed dollar cost is not established.']}
    dest=Path(output) if output else ROOT/'eval/results/agent_pilot_v0.2.json'
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(summary),flush=True)
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int,choices=range(1,13),default=12)
    parser.add_argument('--verify-traces',action='store_true');args=parser.parse_args()
    run(args.limit,args.verify_traces)
