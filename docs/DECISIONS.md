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
