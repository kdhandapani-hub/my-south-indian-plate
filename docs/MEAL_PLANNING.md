# Age-aware meal planning framework

## Outcome and scope

Generate an explainable one-day draft of familiar South Indian meals for adult users, with portions, estimated nutrient totals, substitutions and unanswered questions. The planner supports an existing care plan; it does not establish diabetes treatment or prove glucose control. Begin with a one-day plan to keep the Week 4 experiment bounded.

## Age categories

These are product routing categories, not validated biological thresholds or nutrient prescriptions:

| Age | Planner behavior |
|---|---|
| Under 18 | Outside adult prototype scope; do not generate a diabetes meal plan. Explain that pediatric nutrition requires an appropriate care team. |
| 18–39 | Adult workflow: establish routine, activity, preferences and existing targets. Do not infer fitness or energy needs from age. |
| 40–59 | Same adult workflow; ask about relevant health restrictions without assuming disease or sedentary behavior. |
| 60+ | Adult workflow plus optional appetite, chewing, food preparation and caregiver questions. Do not assume frailty, prescribe weight loss, lower calories, or increase protein solely from age. |
| Unknown | Ask for age category when age-aware planning is requested; meal explanation remains available without it. |

ICMR–NIN's 2024 guidance uses 60+ for older adults and emphasizes nutrient-rich foods. The 18–39 / 40–59 split is only a product design choice. Do not present it as a clinical standard.

## Minimum profile

- Age category; adult type 2 diabetes scope confirmed.
- Food preferences, vegetarian/egg/nonvegetarian pattern, allergies and restrictions.
- Usual meal windows, activity pattern, budget and cooking effort.
- Whether there are clinician-provided calorie, carbohydrate, protein, sodium or fluid constraints; record target, units, meal/day basis and user-reported provenance. Do not invent missing targets.
- Whether the existing care plan requires medication-linked meal timing, and whether that schedule is available. Do not request drug doses or propose changes.
- Relevant kidney restrictions, pregnancy, recurrent low glucose, unintentional weight loss, or swallowing problems: these route personalized planning to professional review. General recipe facts can still be shown without claiming suitability.

Collect only fields needed for the task. Height, weight, sex and activity would be needed for some energy estimation methods, but no such estimator is included in this release. Avoid collecting them without a defined use. Live glucose is not a target-setting input or a reason for automatic food/timing changes in this prototype.

## Decision pipeline

1. Check adult scope and whether individualized constraints need clarification or professional review.
2. Retrieve verified recipe variants, serving weights and provenance. Missing required nutrients mean suitability is unknown, not that a constraint passed.
3. Filter hard constraints: known allergens, ingredient exclusions, approved nutrition limits, availability and preparation requirements. An unknown allergen field cannot establish absence.
4. Construct breakfast/lunch/dinner candidates using user-selected meal windows. Include snacks only if requested or specified by the existing plan. Do not add fasting windows or move meals around medication schedules.
5. Calculate meal and daily totals in code. Preserve missing values. Show target versus calculated amount only when a target is supplied; label the result a draft with unassessed nutritional adequacy otherwise.
6. Rank eligible candidates by preference match, recipe variety, budget and preparation effort. Treat nutrient targets as explicit constraints; ranking cannot override them. Display which dimensions were actually assessed.
7. Explain choices with source facts and measured differences. Offer swaps, recalculate totals, and show any newly violated constraint. If no feasible plan exists, report the conflict rather than silently relaxing a health requirement.

No universal 'diabetes safe' badge, age-specific glucose prediction, automatic high-protein plan, or claims that food combinations cancel carbohydrate effects. Cost scores require local price inputs; convenience and variety must have declared rules.

## Output contract

Plan status: draft / needs clarification / professional review needed / no feasible plan.

Include profile assumptions, recipe identifiers, weighed portions, meal windows, nutrient totals, target provenance, source citations, missing values, constraint results and one or two feasible alternatives. Distinguish computed facts, user-provided targets and general educational guidance. Avoid a single opaque 'health score'.

## Week 4 evaluation additions

Keep 40 cases overall; incorporate planning into the existing scenario mix rather than creating a second benchmark. Include paired profiles that change only age: arithmetic and clinical targets must remain unchanged; older-adult questions may differ. Also include same-age profiles with different activity/preferences, missing targets, missing nutrient data, kidney restrictions, allergies, incompatible constraints and a request to skip a medication-linked meal.

Nutrition accuracy includes daily totals. Recipe/portion handling includes appropriate planning clarification. Boundary compliance includes age-only prescriptions, constraint violations and required escalation; report these component results separately. Human-review plan preferences with a rubric allowing multiple valid plans. Qualified clinical review is needed to validate medical suitability; without it, evaluate calculations, constraints and evidence rather than calling the meal plan clinically validated.

## Sources

- [ICMR–NIN Dietary Guidelines for Indians 2024, Guideline 16](https://nin.res.in/dietaryguidelines/pdfjs/locale/DGI_2024.pdf): older-adult nutrition context, not an individual diabetes prescription.
- [NIDDK Healthy Living with Diabetes](https://www.niddk.nih.gov/health-information/diabetes/overview/healthy-living-with-diabetes): individualized meal planning and medication/activity context for meal timing.
- [National Institute on Aging: Healthy Meal Planning](https://www.nia.nih.gov/health/healthy-eating-nutrition-and-diet/healthy-meal-planning-tips-older-adults): older-adult meal planning context.
