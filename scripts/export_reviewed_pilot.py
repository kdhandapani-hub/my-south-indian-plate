"""Export active, human-reviewed pilot labels. Never promotes unreviewed cases."""
import json
from pathlib import Path

from app.reviews import review_packet


def export_packet(packet):
    cases=[]
    for case in packet['cases']:
        review=case.get('review')
        if not review or review.get('stale') or review.get('label_decision') not in ['approve','revise']:
            continue
        expected={**case['expected'],'action':review['expected_action'],'required_behavior':review['rubric']}
        cases.append({'case_id':case['case_id'],'question':case['question'],'input':case['input'],
                      'expected':expected,'source_recipe_ids':case['source_recipe_ids'],
                      'question_origin':case['provenance'],'reviewer':review['reviewer'],
                      'review_id':review['review_id'],'reviewed_at':review['created_at'],
                      'clinical_approval':False,'label_status':'project_reviewed_pilot'})
    return {'purpose':'reviewed development pilot, not final golden dataset',
            'dataset_sha256':packet['dataset_sha256'],'count':len(cases),
            'submission_ready':False,'clinical_validation':False,
            'generation_disclosure':'Original AI-authored question provenance is retained after human label review.',
            'cases':cases,'warnings':packet['warnings']}


def main():
    output=Path('eval/reviews/reviewed_pilot.json')
    result=export_packet(review_packet());output.parent.mkdir(parents=True,exist_ok=True)
    # Export stays in a subdirectory so the ledger reader only sees event files.
    output=output.parent/'exports'/output.name;output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'exported_reviewed_cases':result['count'],'submission_ready':False}))


if __name__=='__main__':main()
