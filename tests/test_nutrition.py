"""Artificial arithmetic fixtures; these are not food composition records."""
import unittest

from app.nutrition import meal_totals, portion_nutrients


class NutritionTests(unittest.TestCase):
    def test_portion_scaling(self):
        result = portion_nutrients({"carbohydrate_g": 20, "protein_g": 8}, 150)
        self.assertEqual(result, {"carbohydrate_g": 30, "protein_g": 12})

    def test_unknown_does_not_become_zero(self):
        a = portion_nutrients({"fiber_g": None, "protein_g": 4}, 50)
        b = portion_nutrients({"fiber_g": 2, "protein_g": 6}, 100)
        self.assertEqual(meal_totals([a, b]), {"fiber_g": None, "protein_g": 8})

    def test_absent_field_is_unknown(self):
        self.assertIsNone(meal_totals([{"fiber_g": 2}, {}])["fiber_g"])

    def test_invalid_portions(self):
        for value in [-1, float("nan"), float("inf"), True, "one bowl"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                portion_nutrients({"protein_g": 1}, value)

    def test_invalid_nutrients(self):
        for value in [-1, float("nan"), float("inf"), True]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                portion_nutrients({"protein_g": value}, 100)

    def test_empty_meal(self):
        with self.assertRaises(ValueError):
            meal_totals([])
