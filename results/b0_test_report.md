# B0 Test Report

**Repository:** `farmtech-dcit313`  
**Branch tested against:** `origin/feat/b0-baseline` (`src/baselines.py`)  
**Test file:** `tests/test_baselines.py`  
**Scope:** Small sample data only (official CCMT dataset not tested).

---

## 1. Environment Setup

- **Python version:** `3.14.6` (`.venv`)
- **Windows PowerShell activation:**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Dependencies installed and verified:**
  - `numpy==2.6.0`
  - `scikit-learn==1.10.0`
  - `pillow==13.0.0`
  - `imagehash==5.0.3`
  - `pytest==9.2.0` (installed in `.venv` for running tests; not currently listed in `requirements.txt`)
  - Transitive packages: `scipy==1.18.1`, `joblib==1.6.0`, `PyWavelets==1.10.0`, `cloudpickle==3.1.3`, `narwhals==2.31.0`, `threadpoolctl==3.8.0`

---

## 2. Files Created

- `tests/test_baselines.py` — B0 unit tests for `train_b0`, `predict_b0`, and `search_keywords`
- `src/baselines.py` — copied verbatim from `origin/feat/b0-baseline` for local test execution (unmodified)

---

## 3. Test Execution & Results

- **Command:**
  ```powershell
  .\.venv\Scripts\python.exe -m pytest tests/test_baselines.py -v
  ```
- **Summary:** **47 passed, 0 failed** (0.52s)

### Covered Test Cases

- **Majority-class prediction (`train_b0`, `predict_b0`):**
  - Selects the most frequent class label.
  - Breaks tied class frequencies deterministically by first appearance.
  - Returns a `numpy.ndarray` of the requested length (`0` and `> 0`) filled with the majority class.
  - Rejects empty, `None`, string/bytes, 2D, `NaN`, and unhashable training labels.
  - Rejects invalid model dictionaries, negative `n_samples`, and non-integer/boolean `n_samples`.
- **Keyword search (`search_keywords`):**
  - Ranks passages by unique case-insensitive, punctuation-stripped keyword overlap.
  - Returns dictionaries containing `passage_id`, `text`, and `score`.
  - Preserves original passage order when scores are tied.
  - Limits results using `top_k` and returns `[]` for `top_k=0` or empty passage lists.
  - Rejects invalid queries, non-list passages, malformed passage dicts, non-string passage text, and negative/non-integer/boolean `top_k`.

---

## 4. Issues & Observations to Coordinate Before B1

No tests failed, but the following items should be aligned on before proceeding with B1:

1. **Empty or whitespace-only `query` in `search_keywords`:**  
   `search_keywords("", passages)` and `search_keywords("   ", passages)` currently succeed and return passages with `score: 0` in original order. Confirm whether empty/whitespace queries should raise `ValueError`.
2. **Unvalidated `passage_id` / empty `passage["text"]`:**  
   `search_keywords` checks that `"passage_id"` and `"text"` keys exist and that `text` is a `str`, but accepts `passage_id=None` or empty/whitespace `text`. Confirm if stricter validation is expected.
3. **Non-sequence iterables in `train_b0`:**  
   `train_b0` is type-annotated as `Iterable[Any]`, but `np.asarray(y_train, dtype=object)` turns generators or `set` inputs into 0-D arrays and raises `ValueError`. Lists, tuples, and 1D NumPy arrays work as expected.
4. **Repository configuration (`requirements.txt` and `.gitignore`):**
   - `pytest` is not listed in `requirements.txt` (and `README.md` documents `unittest`). Decide whether to add `pytest` to `requirements.txt`.
   - `.gitignore` does not currently list `.venv/` or `.pytest_cache/`. Avoid committing them or add both to `.gitignore`.
