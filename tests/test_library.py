import json
from pathlib import Path
import unittest
from app.library import load_library, reference_day_candidates

ROOT = Path(__file__).resolve().parents[1]

class LibraryTests(unittest.TestCase):
    def test_legacy_pilot_values_are_preserved(self):
        old=json.loads((ROOT/'data/anchors/recipes_v0.1.json').read_text())
        new={r['recipe_id']:r for r in load_library()['recipes']}
        for r in old['recipes']:
            self.assertEqual(r['source_unit_nutrients'],new[r['recipe_id']]['source_unit_nutrients'])
            self.assertEqual(r['use_status'],new[r['recipe_id']]['use_status'])
            for source in ['nutrients','servings','ingredients']:
                self.assertEqual(old['source_sha256'][source],load_library()['source_sha256'][source])

    def test_held_and_duplicate_recipes_are_excluded(self):
        candidates={r['recipe_id'] for r in reference_day_candidates()}
        self.assertEqual(candidates,{'ASC144','ASC167','ASC113','ASC179','ASC181','BFP272','ASC151','ASC152','BFP448'})
        for r in load_library()['recipes']:
            if r['use_status']=='hold_for_recipe_review' or r['duplicate_mapped_ingredient_groups']:
                self.assertNotIn(r['recipe_id'],candidates)

    def test_no_implicit_physical_or_clinical_validation(self):
        for r in load_library()['recipes']:
            self.assertIsNone(r['measured_cooked_unit_weight_g'])
            self.assertFalse(r['clinical_validation'])
            self.assertFalse(r['personalized_planner_ready'])
            self.assertFalse(r['allergen_absence_verified'])
            self.assertEqual(r['human_review_status'],'pending')

    def test_recorded_conflicts_include_dairy_and_coconut(self):
        rs={r['recipe_id']:r for r in load_library()['recipes']}
        self.assertIn('dairy',rs['ASC126']['recorded_ingredient_conflicts'])
        self.assertIn('dairy',rs['BFP178']['recorded_ingredient_conflicts'])
        self.assertIn('coconut',rs['BFP272']['recorded_ingredient_conflicts'])
        self.assertIn('peanut',rs['BFP043']['recorded_ingredient_conflicts'])

    def test_reference_candidates_cover_main_components(self):
        roles={r['role'] for r in reference_day_candidates()}
        self.assertTrue({'staple','pulse_dish','vegetable_side','accompaniment'}.issubset(roles))

if __name__=='__main__':unittest.main()
