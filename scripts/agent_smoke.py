"""One synthetic/source-derived live request; no credentials printed."""
import argparse
import json
from pathlib import Path

from app.agent import run_agent
from app.settings import Settings


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify-trace',action='store_true')
    args=parser.parse_args()
    settings=Settings.load()
    if not settings.fireworks_key:
        print('Fireworks key is missing in .env.local.');return 1
    request={'question':'Compare these confirmed reference meals. Explain the carbohydrate and protein differences.',
             'meal_a':[{'recipe_id':'ASC144','source_units':2},{'recipe_id':'ASC167','source_units':0.5}],
             'meal_b':[{'recipe_id':'ASC144','source_units':3},{'recipe_id':'ASC167','source_units':0.5}],
             'source_units_confirmed':True}
    result=run_agent(request,settings,case_id='source-smoke',capture_content=True,verify_trace=args.verify_trace)
    path=Path('eval/results/agent_smoke.json');path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'action':result['action'],'agent':result['agent']},indent=2))
    return 0 if result['agent']['status']=='complete' and (not args.verify_trace or result['agent']['trace'].get('verified')) else 1


if __name__=='__main__':
    raise SystemExit(main())
