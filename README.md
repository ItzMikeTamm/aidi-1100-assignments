# AIDI-1100 · Queens home sales

Given a Queens address and proposed sale date, estimate whether a sale would beat the recent median for eligible sales in its ZIP.

[Resume the project](docs/PROJECT.md) · [Agent instructions](AGENTS.md) · [Workflow](docs/WORKFLOW.md) · [Glossary](docs/GLOSSARY.md) · [Decisions](docs/DECISIONS.md)

The existing Assignment 2 FastAPI app is in [assignment2.py](assignment2.py). A3 covers research and design. Future work will share feature code between training and serving.

[Assignment 3 report](A3.md) · [Data checks](docs/EVIDENCE.md)

## Assignment 4

Use Python 3.14 and uv. Put the three original downloads from [source checks](docs/EVIDENCE.md) in `data/raw/` using their linked filenames. Keep PLUTO zipped. From the repository root in PowerShell:

```powershell
uv run --locked python build.py
uv run --locked python -m unittest -v
uv run --locked python experiment.py experiments/prior.json
uv run --locked python experiment.py experiments/lr7.json
uv run --locked python experiment.py experiments/rf_same.json
uv run --locked python experiment.py experiments/rf7.json
uv run --locked python experiment.py experiments/without_age.json
uv run --locked python experiment.py experiments/without_ratio.json
```

- Rebuild twice and compare [checks.json](checks.json). Both CSV partitions stay local. Only development.csv is read by the experiment runner.
- Each command after the tests replays one [A4 comparison](A4.md) independently. Existing results are checked and preserved. For a new comparison, use a new filename.
- Saved results include every grid score, best settings, per-month scores, row and probability fingerprints, and confusion matrices with actual rows and predicted columns in 0, 1 order. A probability of at least 0.50 flags a home.
- Replays check scores to nine decimals and probabilities rounded to twelve. Use the locked environment. Floating-point differences across platforms may trigger a mismatch.
