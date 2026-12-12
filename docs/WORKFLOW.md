# Phase checks

Use the linked official brief for the full questions. At each transition verify the output before advancing.

## [A3](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment3.md) · Understand, design, verify

Save Parts 1–4 in root [A3.md](../A3.md). Under Part 1 include the tested commit, prompt, route, finding and resulting change.

1. Verify Part 1 with a history-free agent in the repository. Ask what to do for A3. Save its observations, a resulting improvement and commit evidence.
2. Understand the user's action and output needs. Check a real PLUTO address, illustrative 2025 request and response, row meaning and repeated lots.
3. Design with student decisions on all nine research areas. Check actual class share and sources. Limit exploration to descriptive checks. No training pipeline, model code or serving.
4. Verify at least five features with exact fields, transformations and address/date lookup. Explain one excluded sales column. Audit all four parts against the rubric.

## [A4](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment4.md) · Design, implement, verify

- Write spec and acceptance counts before code. Rebuild from raw inputs in one command. Explain count discrepancies. Share lot/date calculations for age and area per total unit with A5. Use saved imputation values. Test each candidate through a controlled feature comparison.
- Test boundary cases first. Benchmark then compare at least two models in 3–5 saved single-change comparisons after the benchmark, including both feature checks in that budget. Before running, record each question, single change and expectation. Save configs and results with the approved grids, scoring metric, folds, fixed forest seed and worker limits. Count search fits separately. Fit learned feature filters inside training folds only. Use the [approved expanding windows](DECISIONS.md) ending in April, May and June. Fit learned steps on earlier months only. Save each class 1 ROC AUC and use the unweighted three-fold mean for tuning and selection. Report Brier score and confusion matrices at 0.50.
- Lock model and threshold before one final holdout evaluation. Explain class 1 probabilities with SHAP against representative development data. Show individual and overall effects and explain revisions. For interpretation only, compare class shares and PSI on two or three numeric features with bins fixed from January–June. Save and reload the full fitted preprocessing (including imputation) and model pipeline, metadata (version, training dates, PLUTO version, ordered features, classification threshold) and one exact raw example with features and prediction.

## [A5](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment5.md) · Design, implement, verify, deploy

- Specify exact success and error examples first. Validate imports, log rejects with reasons, prove repeat loads avoid duplication. Justify storage and update plan. Keep drift monitoring conceptual unless the brief explicitly requires implementation.
- Extend assignment2.py. Validate address/date, resolve zero, one or many lots, reuse A4 feature code and the saved preprocessing and model pipeline without refitting. Return probability, class, BBL and versions.
- Test parity for the saved example and for a missing construction year using the same field rules and saved median. Check the valid response, missing/ambiguous address, invalid date, rejected record and rerun. Verify Docker build and run. Explain packaging.

## Submission check

Public course repo after permission. Jot notes only, up to four per decision. Review decisions, verification, working deliverable and explanation (30/30/20/20). Separate unscripted face, voice and screen recording, maximum 10 minutes for A3/A4 and 8 for A5.
