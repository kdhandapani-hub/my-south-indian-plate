# Initial recipe audit — November 4, 2026

## Decision

Proceed with a source-grounded nutrition explanation benchmark. The first audit found 20 relevant candidate records, all with numeric nonnegative energy, carbohydrate, protein, fat and fiber values. This is a structural availability finding, not clinical or nutritional validation. Candidates remain unapproved for user-facing plans.

## Sources actually inspected

Downloaded INDB.xlsx, recipes_servingsize.xlsx and recipes.xlsx from the authors' public repository into temporary local storage. Read the source README and INDB.do processing code. Original workbooks were not edited. Checksums and row locators for the two joined references are stored in data/audit/indb_coverage.json. No raw workbook is bundled with this project.

## Candidate coverage

Idli; semolina idli; plain dosa; rava dosa; pesarattu; jowar dosa; appam; semolina, vermicelli, rice, vegetable and sprouts upma; sambar; tamarind rasam; lemon rasam; boiled rice; curd rice; peanut chutney; coconut chutney; gun powder chutney.

These 20 records provide enough variety to prepare 40 source-derived evaluation questions. They do not establish 20 independently validated meal recommendations. Adai, pongal, idiyappam, poriyal and sundal were not confirmed under the initial name search and must not be silently replaced by similarly named foods. Exact ingredient review is still needed.

## Findings that change implementation

1. The serving reference has named units and counts, but no explicit serving-weight-in-grams field. An idli or bowl label is not a measured physical weight. Preserve source-defined servings separately from gram-based inputs until cooked-weight/yield provenance is checked. Do not derive gram weights by dividing serving nutrients by per-100g nutrients and call that independent verification.
2. INDB.do converts several source missing/trace markers to zero and drops ingredient rows without food codes. Final numeric completeness therefore does not prove nutrient completeness. Record this source limitation globally and retain unknowns in our own data pipeline. No zero-based 'sugar-free' or allergen-absence inference is allowed.
3. The field freesugar_g means free sugar, not total sugar. Carbohydrate, free sugar and total sugar must not be conflated.
4. Ingredient records have recipe keys, amounts, units and food mappings. This enables later provenance checks, but does not by itself certify allergen completeness or actual cooked yield.
5. Public availability and an open-access article do not establish an explicit license for every underlying database file. The README directs users to request the original ICMR-NIN references. Dataset redistribution permission remains unresolved; link to source files rather than publishing a bundled extract until clarified.

## Next implementation sequence

- Review ingredients, source-serving interpretation and cooked-yield assumptions for five representative anchors: idli, plain dosa, sambar, tamarind rasam and pesarattu.
- Create normalized records with source-defined versus user-weighed portion basis, upstream missingness limitations, review status and provenance. Do not promote records based on numeric availability alone.
- Prepare independently checked arithmetic references and draft expected clarification/constraint behavior. Mark every authored label pending review until checked.
- Create the 40-case draft from this restricted library, then run a separate pilot to discover actual baseline failures before freezing final cases.
- Build meal comparison before personalized one-day planning. A planner must expose constraints it cannot assess.

## Reproduce the structural audit

Use bundled Python with openpyxl and the two source workbooks:

`python scripts/audit_indb.py --nutrients PATH_TO_INDB --servings PATH_TO_SERVINGS`

The script writes JSON diagnostics only and does not alter the source files. It checks selected keys, numeric field availability and serving-reference joins. It does not verify nutrient accuracy, clinical appropriateness, or legal permission.

## References

- https://github.com/lindsayjaacks/Indian-Nutrient-Databank-INDB-
- https://raw.githubusercontent.com/lindsayjaacks/Indian-Nutrient-Databank-INDB-/main/INDB.do
- https://www.anuvaad.org.in/indian-nutrient-databank/
