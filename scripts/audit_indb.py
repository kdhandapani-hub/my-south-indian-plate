"""Read-only source audit. Writes JSON diagnostics, not a redistributed nutrient table.

Run with the bundled Python (openpyxl required):
  python scripts/audit_indb.py --nutrients FILE --servings FILE
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

SELECTED = [
    'ASC144', 'BFP579', 'BFP148', 'ASC147', 'OSR103', 'OSR151',
    'BFP153', 'BFP039', 'BFP040', 'BFP041', 'BFP043', 'BFP578',
    'ASC167', 'BFP176', 'BFP177', 'ASC113', 'ASC126', 'ASC385',
    'ASC386', 'BFP448',
]
NUTRIENTS = ['energy_kcal', 'carb_g', 'protein_g', 'fat_g', 'fibre_g']
ROOT = 'https://github.com/lindsayjaacks/Indian-Nutrient-Databank-INDB-/blob/main/'


def read_records(path):
    import openpyxl
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    rows = iter(sheet.values)
    headers = next(rows)
    records = [(row, dict(zip(headers, values))) for row, values in enumerate(rows, 2)]
    workbook.close()
    return sheet.title, records


def numeric(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--nutrients', required=True)
    parser.add_argument('--servings', required=True)
    args = parser.parse_args()
    sheet, rows = read_records(args.nutrients)
    _, serving_rows = read_records(args.servings)
    counts = Counter(r['food_code'] for _, r in rows)
    serving_counts = Counter(r['recipe_code'] for _, r in serving_rows)
    servings = {r['recipe_code']: r for _, r in serving_rows}
    indexed = {r['food_code']: (row, r) for row, r in rows}
    candidates = []
    for code in SELECTED:
        row, r = indexed[code]
        serving = servings.get(code, {})
        missing = [k for k in NUTRIENTS if not numeric(r.get(k))]
        missing_serving = [k for k in NUTRIENTS if not numeric(r.get('unit_serving_' + k))]
        candidates.append({
            'recipe_id': code, 'name': r['food_name'], 'source_row': row,
            'source_sheet': sheet, 'source_url': ROOT + 'INDB.xlsx',
            'primarysource': r['primarysource'], 'serving_unit': r.get('servings_unit'),
            'serving_count_in_recipe': serving.get('no_of_servings'),
            'serving_size_in_named_units': serving.get('size_of_servings'),
            'explicit_serving_weight_g': None,
            'missing_or_invalid_core_fields': missing,
            'missing_or_invalid_per_serving_fields': missing_serving,
            'unique_nutrient_key': counts[code] == 1,
            'unique_serving_key': serving_counts[code] == 1,
            'status': 'candidate_pending_provenance_review',
        })
    output = {
        'audit_date': '2026-11-04', 'source_record_count': len(rows),
        'source_sha256': {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                          for p in [args.nutrients, args.servings]},
        'selected_count': len(candidates),
        'structurally_complete_core_count': sum(not c['missing_or_invalid_core_fields'] for c in candidates),
        'candidates': candidates,
        'limitations': [
            'Numeric availability is not validation of laboratory accuracy or ingredient completeness.',
            'Upstream INDB.do converts some missing/trace nutrient markers to zero. Final numeric zeros cannot establish true absence.',
            'Serving reference contains named units/counts, not an explicit gram-weight field. Do not infer physical serving weights from nutrient ratios.',
            'Cooked yield, ingredient/allergen coverage, source assumptions and reuse terms remain unverified. No candidate is promoted to production.',
            'Free sugar is distinct from total sugar; do not relabel freesugar_g as total sugar.',
        ],
    }
    dest = Path('data/audit/indb_coverage.json')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({k: output[k] for k in ['source_record_count', 'selected_count', 'structurally_complete_core_count']}))


if __name__ == '__main__':
    main()
