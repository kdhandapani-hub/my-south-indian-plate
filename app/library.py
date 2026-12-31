"""Versioned research catalog for the forthcoming reference-day planner.

Kept separate from pilot anchors so reviewed comparison cases stay reproducible.
"""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / 'data/library/recipes_v0.2.json'


def load_library():
    return json.loads(PATH.read_text())


def reference_day_candidates():
    """Return only source-triaged candidates, never personalized-plan approval."""
    return [r for r in load_library()['recipes']
            if r['reference_day_candidate'] is True
            and r['use_status'] == 'restricted_source_unit_benchmark'
            and not r['duplicate_mapped_ingredient_groups']
            and all(c['pass'] for c in r['internal_consistency_checks'].values())]
