"""Arithmetic only. Inputs must come from reviewed, compatible food records."""

from math import isfinite


def portion_nutrients(per_100g, portion_g):
    """Scale nonnegative nutrients; preserve unknown values as None.

    Nutrient names carry units, e.g. carbohydrate_g or energy_kcal.
    No glucose response or clinical recommendation is calculated.
    """
    if isinstance(portion_g, bool) or not isinstance(portion_g, (int, float)):
        raise ValueError("Portion must be a finite nonnegative weight in grams")
    if not isfinite(portion_g) or portion_g < 0:
        raise ValueError("Portion must be a finite nonnegative weight in grams")
    result = {}
    for nutrient, value in per_100g.items():
        if value is None:
            result[nutrient] = None
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Invalid nutrient value: {nutrient}")
        if not isfinite(value) or value < 0:
            raise ValueError(f"Invalid nutrient value: {nutrient}")
        result[nutrient] = value * portion_g / 100
    return result


def meal_totals(portions):
    """Sum compatible nutrient mappings; any unknown component stays unknown."""
    portions = list(portions)
    if not portions:
        raise ValueError("A meal needs at least one portion")
    keys = set().union(*(p.keys() for p in portions))
    return {
        key: None if any(p.get(key) is None for p in portions)
        else sum(p[key] for p in portions)
        for key in keys
    }
