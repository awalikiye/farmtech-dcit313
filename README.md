# Farmtech: AI Farming Assistant for maize (DCIT 313)

Preliminary repository for **Milestone 2**. Route C (grounded document agent) is primary; Route B (predictive decision support) supports it.

**Purpose.** For a maize photo and/or a typed question, the agent advises only when both the classifier confidence (c) and the source support (s) clear their thresholds; otherwise it abstains and refers the user to a human extension officer. The prototype is non-authoritative and takes no irreversible action.

## Status
- Done: repository structure, access/inventory script, evaluation-case template, AI-use log.
- Not yet done: classifier, retrieval, decision gate, baselines (see sprint plan in `docs/`).

## Setup
Python 3.10+. `src/check_access.py` uses only the standard library.
Planned packages are listed in `requirements.txt`; pin exact versions after installing (the lecturer needs versions for reproduction).

## Access check (run this before submitting)
```
python src/check_access.py urls
python src/check_access.py inventory <path-to-downloaded-CCMT-maize-folder>
```
Both write to `data/access_log.md`. Download the CCMT dataset yourself from the Mendeley Data page (see `data/README.md`), then point `inventory` at the maize folder.

## Tests
```
python -m unittest discover -s tests -v
```

## Layout
`src/` code · `data/` provenance and licences · `tests/` · `evaluation/` frozen case list and metrics (from Milestone 3) · `results/` tables, figures, failure logs · `docs/` proposal · `ai_use_log.md`
