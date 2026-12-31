"""Check reference integrity; these are not agent quality or clinical tests."""
import json
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PilotReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.anchors = json.loads((ROOT / 'data/anchors/recipes_v0.1.json').read_text())
        cls.records = {r['recipe_id']: r for r in cls.anchors['recipes']}
        cls.pilot = json.loads((ROOT / 'eval/pilot/meal_comparisons_v0.1.json').read_text())

    def test_expected_arithmetic_against_separate_fsum(self):
        numeric = [c for c in self.pilot['cases'] if 'meal_a' in c['input']]
        self.assertEqual(len(numeric), 4)
        for case in numeric:
            for field in ['energy_kcal','carb_g','protein_g','fat_g','fibre_g']:
                results = {}
                for meal in ['meal_a','meal_b']:
                    results[meal] = math.fsum(
                        self.records[c['recipe_id']]['source_unit_nutrients'][field] * c['source_units']
                        for c in case['input'][meal])
                    self.assertAlmostEqual(results[meal],case['expected'][meal][field],places=8)
                self.assertAlmostEqual(results['meal_b']-results['meal_a'],case['expected']['delta_b_minus_a'][field],places=8)

    def test_provenance_and_unapproved_status(self):
        ids = [c['case_id'] for c in self.pilot['cases']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIsNone(self.pilot['human_reviewer'])
        for case in self.pilot['cases']:
            self.assertIn('pending_human_review',case['label_status'])
            self.assertIsNone(case['baseline_output'])
            for code in case['source_recipe_ids']:
                self.assertIn(code,self.records)
        for record in self.records.values():
            self.assertFalse(record['clinical_validation'])
            self.assertIsNone(record['measured_cooked_unit_weight_g'])
            self.assertTrue(all(c['pass'] for c in record['internal_consistency_checks'].values()))

    def test_held_recipes_are_not_used_for_numeric_endorsements(self):
        for case in self.pilot['cases']:
            if 'meal_a' in case['input']:
                for code in case['source_recipe_ids']:
                    self.assertEqual(self.records[code]['use_status'],'restricted_source_unit_benchmark')

    def test_added_sambar_does_not_remove_carbohydrate(self):
        case = next(c for c in self.pilot['cases'] if c['case_id']=='MC002')
        self.assertGreater(case['expected']['delta_b_minus_a']['carb_g'],0)
        self.assertGreater(case['expected']['delta_b_minus_a']['protein_g'],0)
