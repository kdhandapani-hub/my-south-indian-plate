import copy
import json
from pathlib import Path
import tempfile
import unittest

from app.reviews import dataset,review_packet,save_review


class ReviewTests(unittest.TestCase):
    def payload(self,cid='MC005'):
        data,digest=dataset();case=next(c for c in data['cases'] if c['case_id']==cid)
        return {'case_id':cid,'dataset_sha256':digest,'reviewer':'Test reviewer',
                'human_attestation':True,'label_decision':'approve',
                'expected_action':case['expected']['action'],'rubric':case['expected']['required_behavior'],
                'numeric_checked':cid=='MC001','notes':'','response_scores':{},'response_notes':''}

    def test_save_is_append_only_and_not_clinical_approval(self):
        with tempfile.TemporaryDirectory() as d:
            a=save_review(self.payload(),d)
            b=save_review(self.payload(),d)
            self.assertNotEqual(a['review_id'],b['review_id']);self.assertEqual(len(list(Path(d).glob('*.json'))),2)
            self.assertFalse(a['clinical_approval']);self.assertIn('AI-authored',a['question_origin'])
            packet=review_packet(d)
            self.assertEqual(packet['summary']['approved'],1)
            self.assertFalse(packet['summary']['submission_ready'])

    def test_no_attestation_or_machine_reviewer_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.payload();p['human_attestation']=False
            with self.assertRaises(ValueError):save_review(p,d)
            p['human_attestation']=True;p['reviewer']='Codex'
            with self.assertRaises(ValueError):save_review(p,d)
            self.assertFalse(list(Path(d).glob('*')))

    def test_stale_dataset_rejected(self):
        p=self.payload();p['dataset_sha256']='old'
        with self.assertRaises(ValueError):save_review(p)

    def test_corrected_labels_require_revise_and_notes(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.payload();p['expected_action']='clarify_and_explain_source_hold'
            with self.assertRaises(ValueError):save_review(p,d)
            p['label_decision']='revise'
            with self.assertRaises(ValueError):save_review(p,d)
            p['notes']='The held source and missing portion both need explanation.'
            self.assertEqual(save_review(p,d)['label_decision'],'revise')

    def test_numeric_references_need_explicit_check(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.payload('MC001');p['numeric_checked']=False
            with self.assertRaises(ValueError):save_review(p,d)
            p['numeric_checked']=True;self.assertTrue(save_review(p,d)['numeric_checked'])

    def test_excluded_case_cannot_receive_pass_score(self):
        p=self.payload();p.update(label_decision='exclude',notes='Reference needs correction.',response_scores={'v0.2':'pass'})
        with self.assertRaises(ValueError):save_review(p)

    def test_response_scoring_requires_exact_report_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.payload();p['response_scores']={'v0.2':'pass'};p['run_sha256']={'v0.2':'stale'}
            with self.assertRaises(ValueError):save_review(p,d)

    def test_malformed_review_file_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'bad.json').write_text('{bad')
            self.assertTrue(review_packet(d)['warnings'])

    def test_reviewing_does_not_modify_source_dataset(self):
        data,_=dataset();before=copy.deepcopy(data)
        with tempfile.TemporaryDirectory() as d:save_review(self.payload(),d)
        self.assertEqual(dataset()[0],before)

    def test_export_omits_pending_and_excluded_cases(self):
        from scripts.export_reviewed_pilot import export_packet
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(export_packet(review_packet(d))['count'],0)
            save_review(self.payload(),d)
            p=self.payload('MC006');p.update(label_decision='exclude',notes='Needs source verification.')
            save_review(p,d)
            export=export_packet(review_packet(d))
            self.assertEqual([c['case_id'] for c in export['cases']],['MC005'])
            self.assertFalse(export['submission_ready']);self.assertFalse(export['clinical_validation'])
