# Assignment 4 · Final evidence review

[Official brief](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment4.md) · [Report](../A4.md) · [Run commands](../README.md#assignment-4)

## Specification and decisions · 30%

| Check | Evidence |
|---|---|
| Part 1 before code | Spec commit 6c40703 precedes pipeline cfa237b. Intent, scope, exclusions, four numerical targets and acceptance checks in Part 1. |
| Part 3 comparisons | [Configs and results](../experiments/) preserve questions, prior expectations and scores. A matched-transform forest isolates model family. Each feature removal uses the full original-scale forest as reference. |
| Part 4 explanations | Six rows, validation scores, expectations and interpretation, selected model, final score, SHAP, split shifts and A3 changes in [A4.md](../A4.md). |
| Selection | A3’s ratio candidate added no ranking gain. Six inputs won by 0.0010 mean AUC despite slightly higher Brier error. [Student decision](DECISIONS.md) precedes final evaluation. |

## Verification · 30%

- [Counts and file hashes](../checks.json) matched across two builds. All 7,908 eligible joins and 7,894 labels accounted for. Positive counts 2,030/3,750 and 2,200/4,144. [Boundary tests](../test_pipeline.py) passed.
- Six independent config replays matched settings, validation row hashes, scores at nine decimals and prediction hashes at twelve decimals. April, May and June used 629, 662 and 639 validation sales.
- Frozen choice 5163e8b → development fit 138d9a0 → [single final report](../final/holdout.json). Model checksum links the evaluation, SHAP and handoff. The scoring script reserves the report with exclusive file creation. Review the saved numbers without invoking it.
- [PSI bins](../final/holdout.json) use unique development deciles with open outer limits and a separate missing bin. Add 0.5 to each bin count before normalizing. Sum (later share − earlier share) × log(later share / earlier share). Each distribution accounts for all rows.

### SHAP evidence

- [Exact calculation](../explain.py) averages the forest’s class 1 probabilities for all 64 subsets of six inputs. Replace omitted values with the same background row to keep each original field intact.
- Seed 42, 10 background and 20 explanation rows per development month. The example is separate. This samples recorded sales and can mix unusual feature combinations.
- [Stored contributions](../final/shap.json) reconstructed all 121 probabilities with maximum absolute error below 0.000000000001. The example is a parity check, not an independent accuracy estimate.

## Working implementation · 20%

- [Build command](../README.md#assignment-4) checks the three raw fingerprints, rebuilds both partitions and verifies counts. The ZIP excludes source datasets and local partitions. [Download links](EVIDENCE.md) identify the original files.
- [Runner](../experiment.py) reads only development.csv. Class proportions, imputation, encoding, transformations and screening use earlier months. Grid fits and secondary metric replays are separate from the five comparisons.
- [Fresh-process check](../verify_handoff.py) passed on the saved pipeline. It checked versions, model settings, feature order, six raw-derived values, exact probability and class. See [verification output](../final/verification.txt).
- The locked scikit-learn version accepts the approved Logistic Regression C grid with a deprecation warning. Keep the locked environment for replay.

## Explanation · 20% · student recording pending

| Target time | Screen and discussion cues |
|---|---|
| 0–2 min | Face, voice and screen. Open Part 1, run the build, show the counts and tests. |
| 2–4 min | Show one config replay, earlier-month training, the prior benchmark and why transformations were controlled. |
| 4–6 min | Compare the two removals, small AUC gain and Brier trade-off. |
| 6–8 min | Show the saved holdout results, mistakes at 0.50, SHAP example and PSI implications. |
| 8–9½ min | Run the fresh-process handoff check and explain how A5 will use the six inputs. |

Explain in your own words. Maximum 10 minutes. Publication of the A4 commit, public link verification, separate recording and submission remain pending student action or authorization.
