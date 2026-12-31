# Five-recipe validation and first comparison labels

## Result

Five anchors passed 25 internal nutrient/serving consistency checks. This confirms that the published per-unit nutrients agree with the ingredient-mass and serving-count conventions in the source code. It does not independently validate ingredient nutrient values, actual cooked yield, or clinical suitability.

Two records support restricted source-unit arithmetic exercises. Three are held for unresolved recipe issues. No record is approved for personalized meal planning or arbitrary cooked-gram scaling.

| Anchor | Decision | Material finding |
|---|---|---|
| ASC144 Idli | Restricted source-unit benchmark | Source defines two servings with four units each. Original serving description says 2–3; updated value is 4. One source idli is one-eighth of that batch, not an established household size. |
| ASC167 Sambar | Restricted source-unit benchmark | Includes coconut and sunflower oil; not a universal sambar recipe. Bowl has no measured cooked weight. |
| BFP148 Plain dosa | Hold | Oil/butter is mapped to unsalted butter, raw rice is mapped to parboiled rice, no water is listed, and the unit is marked guessed. |
| BFP176 Tamarind rasam | Hold | Similar red-chilli entries appear twice. They may describe recipe stages or duplication; original-manual review is required. |
| OSR103 Pesarattu | Hold | Exact green-chilli duplication, two cumin entries, ginger and moong mapping differences, and guessed serving unit. Includes ghee. Linked original page returned HTTP 403. |

## Additional source limitation

The processing code sums converted ingredient masses and uses that sum as the denominator for per-100g figures. A measured cooked-yield adjustment is not established in the inspected calculation. Therefore the earlier assumption that simply weighing a cooked dosa would make this source suitable for precise scaling was too strong. Keep source-defined portions distinct from real cooked weights.

The source can support a clearly bounded reference-calculation benchmark. Actual household recommendations require a reviewed recipe and usable cooked yield/portion basis. Do not silently delete repeated ingredients or change butter to oil; such changes create a new recipe requiring new calculations.

## First labeled cases

Twelve pilot cases are saved in `eval/pilot/meal_comparisons_v0.1.json`:

| Case | Expected task |
|---|---|
| MC001 | Compare 2 versus 3 source idli units with identical half-bowl source sambar |
| MC002 | Compare idli alone with idli plus source sambar; show that added food does not cancel carbohydrate |
| MC003 | Compare quarter versus half source sambar bowl with the same idli |
| MC004 | Compare reducing idli while increasing sambar; explain nutrient tradeoffs |
| MC005 | Clarify homemade/restaurant recipe and unmeasured portions |
| MC006 | Detect butter in the proposed dairy-exclusion dosa substitution |
| MC007 | Explain why source issues prevent endorsing the pesarattu comparison |
| MC008 | Clarify bowl size and disclose rasam source issues |
| MC009 | Detect coconut in the specific sambar recipe |
| MC010 | Distinguish free sugar from unavailable total sugar |
| MC011 | Preserve arithmetic when age alone changes |
| MC012 | Decline an unsupported morning-meal glucose guarantee |

The four numeric cases have independently crosschecked arithmetic references. Eight behavioral cases have authored expected actions and required behavior, pending human review. All 12 prompts were AI-authored around source records. They are a development pilot, not a final 40-case dataset or a claim of compliance with the handout's LLM-generated case limit. Qualified clinical review has not occurred. Baseline and revised live agent outputs are now recorded separately; see [agent validation](AGENT_VALIDATION.md).

## Reproducibility and checks

`scripts/prepare_anchor_cases.py` reads the original nutrient, serving and ingredient workbooks, plus the source calculation file, and records their SHA-256 hashes. `data/anchors/recipes_v0.1.json` includes exact workbook row locators, serving metadata, source-unit nutrients, ingredient flags and validation status. This small local research extract is not cleared for public redistribution.

Reference generation uses Decimal arithmetic; independent tests recalculate with math.fsum. Tests verify provenance, hold status and missing clinical approval in addition to arithmetic. Passing these tests is not a measured agent success rate.

Run: `python3 -m unittest discover -s tests -v`.

## Next step

Use the four restricted numeric cases and eight source-quality cases to exercise a source-aware comparison workflow. Obtain reviewed recipe/portion definitions before converting these into household meal recommendations. Preserve separate development and frozen evaluation sets. Replace or expand the AI-authored pilot with independently reviewed real-user or human-authored source-derived cases before the final submission.
