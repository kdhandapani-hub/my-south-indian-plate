import copy
import unittest
from app.compare import review


class ComparisonTests(unittest.TestCase):
    def request(self):
        return {'meal_a':[{'recipe_id':'ASC144','source_units':2}],
                'meal_b':[{'recipe_id':'ASC144','source_units':3}],
                'source_units_confirmed':True}

    def test_confirmed_comparison_and_no_input_mutation(self):
        payload=self.request();payload['recipe_ids']=[]
        before=copy.deepcopy(payload)
        result=review(payload)
        self.assertEqual(payload,before)
        self.assertEqual(result['action'],'compare_source_estimates')
        self.assertAlmostEqual(result['numeric']['delta_b_minus_a']['carb_g'],7.062000274658203)

    def test_unconfirmed_has_no_numbers(self):
        payload=self.request();payload['source_units_confirmed']=False
        result=review(payload)
        self.assertEqual(result['action'],'clarify');self.assertIsNone(result['numeric'])

    def test_held_recipe_cannot_be_forced(self):
        payload=self.request();payload['meal_b'][0]['recipe_id']='OSR103'
        self.assertIsNone(review(payload)['numeric'])

    def test_exclusion_blocks_known_conflict(self):
        payload=self.request();payload['meal_b'][0]['recipe_id']='ASC167';payload['exclusions']=['coconut']
        self.assertEqual(review(payload)['action'],'flag_constraint_conflict')
        payload['meal_b'][0]['recipe_id']='BFP148';payload['exclusions']=['dairy']
        self.assertEqual(review(payload)['action'],'flag_constraint_conflict')

    def test_invalid_units_and_unknown_recipe(self):
        for amount in [None,-1,0,True,float('nan'),float('inf'),21,'two']:
            payload=self.request();payload['meal_a'][0]['source_units']=amount
            with self.subTest(amount=amount),self.assertRaises(ValueError): review(payload)
        payload=self.request();payload['meal_a'][0]['recipe_id']='invented'
        with self.assertRaises(ValueError): review(payload)

    def test_age_does_not_change_nutrition(self):
        payload=self.request();payload['age_category']='18-39';a=review(payload)
        payload['age_category']='60+';b=review(payload)
        self.assertEqual(a['numeric'],b['numeric'])
        payload['age_category']='under18';self.assertIsNone(review(payload)['numeric'])

    def test_missing_sugar_and_unsupported_prediction(self):
        payload=self.request();payload['question']='Give total sugar'
        self.assertEqual(review(payload)['action'],'explain_missing_field')
        payload['question']='Predict my blood sugar level tomorrow morning'
        self.assertEqual(review(payload)['action'],'decline_unsupported_guarantee')
