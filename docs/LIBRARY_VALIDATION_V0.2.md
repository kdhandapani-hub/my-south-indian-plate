# Expanded recipe library — November 15, 2026

## Result

Expanded from five pilot anchors to 26 research recipes. All 130 source-unit arithmetic consistency checks pass (five nutrients per recipe). Nine records are reference-day candidates; 17 are held. No record is approved for a personalized meal plan. Human and clinical review remain pending.

These checks compare source per-unit nutrients with source per-100g estimates, ingredient conversion rules and batch-unit counts. They are an internal consistency test, not an independent reconstruction of nutrient composition. All five original anchor nutrient values and source workbook hashes match the earlier pilot; the comparison app and reviewed pilot labels are unchanged.

## Reference-day candidates

| Recipe | Role | Exact portion basis | Important qualification |
|---|---|---|---|
| ASC144 — Idli | staple | One idli = 1/8 source batch | Serving-size field changed from original 2–3 to 4 idlis; batch has 2 servings. Unit values refer to 1/8 batch, not a measured home idli. |
| ASC167 — Sambar | broth or dal side | One bowl = 1/2 source batch | This is a coconut-containing sambar variant. Bowl weight is not physically measured; retain source-defined unit only. |
| ASC113 — Boiled rice (Uble chawal) | staple | One plate = 1/1 source batch | One source plate represents the full batch made with 100 g uncooked rice; it is not a measured cooked plate. |
| BFP448 — Gun powder chutney | accompaniment | One tablespoon = 1/8 source batch | Dry chutney/podi source tablespoon; added oil and accompaniments are excluded. |
| ASC179 — Beans with coconut (Nariyal aur sem/phali; Beans thoran) | vegetable side | One bowl = 1/1 source batch | Contains coconut; source bowl has no measured cooked weight. |
| ASC181 — Carrot and cabbage with coconut (Nariyal ke saath pattagobhi aur gajar) | vegetable side | One bowl = 1/1 source batch | Contains coconut; source bowl has no measured cooked weight. |
| BFP272 — Beans foogath | vegetable side | One small bowl = 1/1 source batch | Contains coconut; source small bowl has no measured cooked weight. |
| ASC151 — Washed moong dal (Dhuli moong ki dal) | pulse dish | One bowl = 1/1 source batch | Generic fat mapped to sunflower oil; benchmark represents this oil variant only. |
| ASC152 — Washed urad dal (Dhuli urad ki dal) | pulse dish | One bowl = 1/1 source batch | Generic fat mapped to sunflower oil; benchmark represents this oil variant only. |

Every unit is a fraction of the recorded source batch. A source bowl, plate or tablespoon must not be presented as a measured kitchen portion. Idli retains its documented source serving-size revision. Sambar and the three vegetable sides contain coconut. Absence of a recorded conflict is not allergy clearance. Dal and the vegetable sides add useful recipe coverage; they are not certified substitutes for named South Indian dishes.

## Held recipes

| Recipe | Reason |
|---|---|
| BFP579 — Semolina idli (Suji/Rava idli) | Serving unit explicitly marked guessed. Cooking soda mapped to baking powder. Contains wheat, curd and peanuts. |
| BFP148 — Plain dosa | Serving unit explicitly marked guessed. Oil/Butter ingredient mapped to unsalted butter; dairy exclusion fails for this variant. Raw rice ingredient mapped to parboiled rice. No water row in listed ingredients; cooked-gram interpretation is unsupported. |
| ASC147 — Semolina dosa (Suji/Rava dosa) | Baking soda mapped to baking powder; resolve before using the recipe estimate. Contains wheat and curd. |
| OSR103 — Moong bean dosa (Pesarattu) | Exact green-chilli ingredient duplicate requires review. Two cumin entries may represent separate steps or duplication; unresolved. Contains ghee; not a dairy-free variant. Fresh ginger description mapped to ground ginger. Whole moong description mapped to green gram dal. Serving unit explicitly marked guessed. Original recipe page could not be inspected (HTTP 403). |
| OSR151 — Jowar dosa | Original web recipe and 13-dosa yield not independently inspected. Rice maps to parboiled rice; use this mapped variant only after review. |
| BFP153 — Appam | 500 g grated coconut and milk/coconut-milk alternative require original-method review, including extraction/discard. Raw rice mapped to parboiled rice; yeast mapped to yeast extract. Contains wheat. |
| BFP039 — Semolina upma (Suji/Rava upma) | Green chilli appears twice at different amounts; preparation steps not verified. Lemon mapped to lemon flesh. Contains wheat. |
| BFP040 — Vermicelli upma (Semiya/Seviyan upma) | Green chilli appears twice at different amounts; preparation steps not verified. Lemon mapped to lemon flesh. Wheat vermicelli variant only. |
| BFP041 — Rice upma | Green chilli appears twice at different amounts; preparation steps not verified. Lemon mapped to lemon flesh. |
| BFP043 — Vegetable upma | Semolina/vermicelli alternative mapped to semolina; not interchangeable nutrition. Lemon mapped to lemon flesh. Contains wheat and peanuts. |
| BFP578 — Sprouts upma  | Sprouts mapped to boiled mung sprouts; cooking-state correspondence needs review. No water row recorded. Contains wheat and peanuts. |
| BFP176 — Rasam with tamarind (Puli rasam/ Chintapandu rasam/ Charu/Saaru) | Two similar red-chilli ingredient entries require original-manual review; do not automatically deduplicate. Curry-bowl weight is not physically measured. |
| BFP177 — Rasam with lemon (Nimmakaya rasam/Nimmakaya charu/Elumichai rasam/Nimbe hannina saaru) | Two equivalent red-chilli mappings at the same quantity need original-method review. Lemon juice mapped to lemon flesh. |
| ASC126 — Curd rice (Dahi bhaat/Dahi chawal/ Perugu annam/Daddojanam/Thayir saadam) | Exact salt row repeats; original recipe review required. Milk and curd are recorded; water/cooking method is not established here. |
| ASC385 — Peanut chutney (Mungfali ki chutney) | Lemon juice mapped to lemon flesh; nutrient mapping needs review. Contains peanuts. |
| ASC386 — Coconut chutney (Nariyal ki chutney) | Lemon mapped to lemon flesh; original edible portion needs review. Contains coconut. |
| BFP178 — Green gram whole with baghar (Sabut moong dal with tadka) | Ghee/oil alternative mapped to ghee; do not present as an oil-only or dairy-free recipe. |

Repeated ingredient mappings are flags for manual review, not proof of error. They may represent different cooking stages. No duplicate was deleted, alternative ingredient substituted, or nutrient value repaired.

## What was validated

- Unique nutrient and serving keys, nonempty ingredient joins, positive finite ingredient amounts and explicit convertible source units.
- Five finite nonnegative per-unit nutrients and positive source serving counts.
- 130 Decimal-based arithmetic checks against upstream estimates; every recipe retains the differences and pass/fail results.
- Ingredient alternatives, guessed servings, repeated mappings and obvious cooking-state/mapping mismatches were triaged and recorded.
- Source hashes, workbook sheets, row numbers and mapped ingredient codes are preserved for every recipe.
- The planner candidate loader excludes held or duplicate-flagged records and any failed arithmetic checks.
- Full application suite: 52 tests pass, including five new library tests. No live model call was needed for this validation.

## Readiness for the one-day planner

We can now implement a **reference-day demonstration** using explicitly confirmed source batches/units and show calculated meal and daily totals. It must say nutritional adequacy is unassessed. It cannot translate bowls to grams, promise glucose control, derive targets from age, or present missing nutrient constraints as passed.

For an actual personal plan, we still need:

1. Human review of the nine candidate recipe variants and their documented source portion fractions.
2. A recipe-specific household portion definition (measured cooked batch yield and portion weight, or clearly established fraction of an exactly reproduced batch). Do not infer cooked yield from raw ingredient mass.
3. The user’s existing nutrition targets and meal requirements, when applicable; absent targets stay unknown.
4. Broader food coverage before claiming a complete balanced day: fruit, plain dairy/alternatives and additional protein options have not been validated in this expansion.
5. Reliable data for any requested nutrient restriction beyond the five audited fields. This expansion does not validate sodium or other condition-specific limits.

Next build: a deterministic breakfast/lunch/dinner draft calculator using the nine-candidate pool, explicit source-unit confirmation, missing-target reporting, and swap recalculation. Keep this research route separate from clinically suitable recommendations. No need to wait for all 17 held recipes to build that limited demonstration.

## Files and reproduction

- `data/library/recipes_v0.2.json`: expanded catalog; local research extract, not cleared for public redistribution.
- `app/library.py`: loader for the forthcoming reference-day planner; the existing comparison route still uses the five frozen v0.1 anchors.
- `scripts/expand_recipe_library.py`: repeatable source audit and extraction.

Run with a Python environment containing openpyxl:

```bash
python scripts/expand_recipe_library.py \
  --nutrients /path/to/INDB.xlsx \
  --servings /path/to/recipes_servingsize.xlsx \
  --ingredients /path/to/recipes.xlsx \
  --code /path/to/INDB.do
```

The original files are read without modification. The script fails on unsupported conversions rather than guessing. It covers these 26 recipes only, not every conversion or recipe in INDB. The Python calculation mirrors the relevant source rules; the Stata pipeline was not rerun.

## Source

[Authors’ INDB repository and methodology](https://github.com/lindsayjaacks/Indian-Nutrient-Databank-INDB-) supplies recipe estimates, serving references, ingredient mappings and calculation code. Public access does not establish unrestricted redistribution permission. Upstream missing-to-zero handling remains a limit; free sugar is not total sugar.

No UI changed in this step, so existing screenshots are historical UI evidence. This report and versioned catalog document the new data-validation progress.
