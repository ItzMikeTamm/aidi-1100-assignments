# Student decisions

## 2026-12-11 · Harness

- Student specified the supported Queens track and approved the existing course repository for A3–A5.
- Draft proposed a router, README, living brief, glossary, choices, phase checks and one verification skill.
- Student requested a dedicated VOICE.md, a callable domain-modelling skill and a lightweight handoff. Keep explanations simple, resolve ambiguity early and save usage between sessions.
- Use the resume block in PROJECT.md for the handoff. Keep reviews at milestones.

For later decisions record the date, student's choice, reason and evidence. Record any revision beside the earlier choice.
## 2026-12-11 · User, action and outputs

- Student chose real estate agents prioritizing properties for closer pricing analysis before listing.
- Return both class and probability. The class flags likely above-median sales and the probability helps agents decide which properties to investigate first.
- The prediction supports professional judgement. A detailed valuation remains necessary.

## 2026-12-11 · Training row

- Student chose one row per genuine eligible labelled transaction. Keep repeat sales because each date has its own comparison window.
- Investigate suspected duplicates separately. See [development checks](EVIDENCE.md).
- Restrict historical inputs to information available before the sale date. Fit preprocessing and models within each earlier training period before validating on later dates. Keep each date together.

## 2026-12-11 · Models and benchmark

- Student chose Logistic Regression for interpretability and Random Forest for complex relationships. Both support probability and class outputs.
- Compare both with DummyClassifier(strategy="prior") to check for improvement beyond class proportions. Fit it anew on each chronological fold's training labels only. It reports the training class proportions and predicts the most frequent class.

## 2026-12-11 · Preprocessing

- Student chose one-hot ZIP and building class for both models. Ignore unseen categories so a new code gives all zeros for that field without imposing a numeric order.
- Apply log1p first to suitable highly skewed, non-negative area fields for Logistic Regression, then standardize numeric features for comparable scales. Keep original numeric scales for Random Forest because splits use order. Neither requires normal inputs.
- Learn category lists, scaling and other fitted steps on each training fold only. Apply them unchanged to its validation rows. Save the final fitted pipeline for A5 so serving uses the same transformations.
- Investigate unusual lot areas at the outlier checkpoint. Size alone does not justify exclusion.

## 2026-12-11 · Class balance

- Student chose the natural class distribution for both models. The January–June split of 54.1% positive and 45.9% negative gives ample examples of both outcomes.
- Skip synthetic examples that could mix incompatible property categories and avoid discarding real transactions. Start without class weights to avoid shifting probability estimates. Monitor both classes during A4 validation.

## 2026-12-11 · Outliers and missing values

- Student approved retaining plausible extreme lot areas with model-specific transformations. Investigate errors individually without automatic caps or deletions. See [development evidence](EVIDENCE.md).
- Follow each PLUTO 24v2 field definition. For yearbuilt only, treat null or zero as unknown and fill with the median known construction year from the training fold before calculating age if used. Check other zeros independently.
- Keep all eligible high-priced comparisons because their magnitude has limited influence on the median and removing them may change labels.
- Apply shared field rules in training and serving. Save the final development-fitted imputer with the pipeline and reuse it unchanged at prediction time.

## 2026-12-11 · Validation and holdout

- Student chose expanding calendar windows to mimic predicting later sales. Keep each day together without shuffling or stratifying. The observed class mix can vary over time.
- Training → validation rows from [monthly counts](EVIDENCE.md) — Jan–Mar 1,820 → Apr 629, Jan–Apr 2,449 → May 662, Jan–May 3,111 → Jun 639.
- Restrict all development to January–June. Fit learned steps on each training window only. Use later validation months for comparisons. Lock choices before refitting on all development rows and scoring July–December once.
- Compare class proportions and PSI on two or three selected numerical features using the same bins learned from development data. Holdout findings may explain distribution shifts and never inform selection or tuning.

## 2026-12-11 · Engineered candidates

- Student approved approximate building age in place of raw construction year. Use proposed sale year minus yearbuilt. Treat unknown or invalid years, including future years, as missing and fill with the training-fold median valid year first.
- Student approved lot-wide building area per total unit to distinguish similarly sized buildings with different unit counts. Include non-residential units. Avoid interpreting the ratio as the living area of a specific home.
- For missing inputs or nonpositive unit counts, mark the ratio missing and use the training-fold median defined ratio. Follow field-specific rules for zeros.
- Share both calculations between A4 and A5 with fitted imputation values. Evaluate each candidate in A4 chronological validation before claiming a benefit.

## 2026-12-11 · Feature selection and PCA

- Student approved the seven [Part 4 candidates](../A3.md) including PLUTO bldgclass. Exclude the sales workbook building class from features. Total units covers the ratio denominator and avoids duplicating residential units (Spearman 0.981).
- Investigate absolute Pearson or Spearman correlations ≥ 0.90. No automatic removal. Fit any learned filtering inside training folds only. [January–June evidence](EVIDENCE.md) is descriptive.
- Prefer simpler sets at effectively equivalent chronological performance. Count feature comparisons within A4’s 3–5 controlled comparisons after the benchmark. Record expectations before each run. Never use the holdout for filtering or selection.
- Skip PCA for interpretability unless consistent, meaningful validation gains justify complexity.

## 2026-12-11 · Hyperparameter tuning

- Student approved exhaustive grid search for a small dataset and search space on the available laptop (28 logical processors, about 32 GB RAM). Runtime remains unmeasured.
- Logistic Regression C = [0.01, 0.1, 1, 10]. Random Forest n_estimators = [100, 200], max_depth = [5, 10, None], min_samples_leaf = [1, 5]. One pass for one feature set is (4 + 12) × 3 = 48 fold fits, excluding refits and any repeated searches.
- Use the Decision 8 primary metric with the approved expanding windows. Refit preprocessing and feature filtering inside every training fold. July–December stays outside tuning and selection.
- Save each configuration with the fixed forest seed, bounded parallelism, grids, folds, features and scoring rule. Each of the 3–5 comparisons after the benchmark asks one question and changes one factor. Save the expectation before each run. Track internal search fits separately.

## 2026-12-11 · Evaluation metrics

- Student chose class 1 probabilities for ranking. Use the arithmetic mean of three validation ROC AUCs for grid search and model selection. Save each fold score for consistency checks.
- Compare against prior-only AUC 0.50 within each fold. Both classes occur in all three validation months per [monthly counts](EVIDENCE.md). This is a mathematical expectation, not a measured run.
- Report Brier score for probability error and a confusion matrix at the initial fixed 0.50 threshold for false positives and false negatives. Never adjust settings or threshold from July–December results.

## 2026-12-11 · Drift and explainability

- Student chose conceptual monthly monitoring. Compare incoming numeric features with fixed development PSI bins. Track average predicted probability and proportion classified positive to detect changes in the properties agents prioritize.
- Check ROC AUC and Brier score when enough verified outcomes have valid labels and both classes are represented. Investigate persistent changes before considering retraining.
- In A4 explain the selected model’s class 1 probabilities with SHAP. Use representative development data for the background. Explain individual contributions in plain language and summarize overall feature influence. Contributions describe the model without establishing causation.
- Keep production monitoring conceptual unless explicitly required. No dashboard or automatic retraining.

## 2026-12-15 · A4 experiment design

- Student approved the [specification and five controlled comparisons](../A4.md), including the matched-preprocessing forest to isolate model family.
- Use January–June only. Review the recommended model before authorizing the single final evaluation.

## 2026-12-15 · Frozen choice before final evaluation

- Student approved the [six-feature forest](../final/selection.json) and one July–December evaluation. Selected from development evidence only. The ratio added complexity without a ranking gain.
- Keep 200 trees, unlimited depth, minimum leaf size 5, seed 42, original numeric scales and threshold 0.50. No revisions from the holdout.
- Use lot area, building area and age for descriptive PSI. Freeze bins from January–June before reading final outcomes.

### Outcome

- Completed one [final evaluation](../final/holdout.json) after saving the fitted model in 138d9a0. Keep the approved configuration and threshold. Use only the recorded metrics for further review.

## 2026-12-18 · A5 design

- Student approved SQLite for indexed address lookup, validated rebuilds, PLUTO-only inference, and shipping the clean snapshot and frozen pipeline in the image.
- Support real 2025 calendar dates. A3 specifies a 2025 example. A5 leaves the supported year to the project. Restricting the year preserves the fitted age interpretation.
- Preserve house-number hyphens, normalize common suffixes and use optional ZIP for disambiguation. Return 404 for missing, 409 for ambiguous and 422 for invalid requests.
