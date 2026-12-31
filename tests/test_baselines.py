"""Unit tests for B0 baseline functions in src/baselines.py using small sample data."""

import numpy as np
import pytest

from src.baselines import predict_b0, search_keywords, train_b0


# ---------------------------------------------------------------------------
# Majority-class baseline: train_b0 and predict_b0
# ---------------------------------------------------------------------------


def test_train_b0_selects_majority_class():
    y_train = ["healthy", "fall_armyworm", "healthy", "leaf_blight", "healthy"]
    model = train_b0(y_train)
    assert model == {"majority_class": "healthy"}


def test_train_b0_tie_breaks_by_first_appearance():
    y_train = ["fall_armyworm", "healthy", "fall_armyworm", "healthy"]
    model = train_b0(y_train)
    assert model == {"majority_class": "fall_armyworm"}


def test_predict_b0_returns_majority_class_and_requested_length():
    model = train_b0(["healthy", "fall_armyworm", "fall_armyworm"])
    preds = predict_b0(model, 5)
    assert isinstance(preds, np.ndarray)
    assert len(preds) == 5
    assert list(preds) == ["fall_armyworm"] * 5


def test_predict_b0_zero_samples_returns_empty_array():
    model = train_b0(["healthy", "healthy"])
    preds = predict_b0(model, 0)
    assert isinstance(preds, np.ndarray)
    assert len(preds) == 0


@pytest.mark.parametrize(
    "invalid_labels",
    [
        [],
        None,
        "healthy",
        b"healthy",
        [["healthy"], ["fall_armyworm"]],
        ["healthy", None],
        ["healthy", float("nan")],
        ["healthy", np.nan],
        ["healthy", ["nested"]],
    ],
)
def test_train_b0_rejects_empty_or_invalid_labels(invalid_labels):
    with pytest.raises(ValueError):
        train_b0(invalid_labels)


@pytest.mark.parametrize(
    "invalid_model",
    [
        "not_a_dict",
        {},
        {"majority_class": None},
        {"majority_class": float("nan")},
    ],
)
def test_predict_b0_rejects_invalid_model(invalid_model):
    with pytest.raises(ValueError):
        predict_b0(invalid_model, 3)


@pytest.mark.parametrize("invalid_n", [-1, -5])
def test_predict_b0_rejects_negative_n_samples(invalid_n):
    model = train_b0(["healthy"])
    with pytest.raises(ValueError):
        predict_b0(model, invalid_n)


@pytest.mark.parametrize("invalid_n", [True, False, 2.5, "3", None])
def test_predict_b0_rejects_non_integer_n_samples(invalid_n):
    model = train_b0(["healthy"])
    with pytest.raises(TypeError):
        predict_b0(model, invalid_n)


# ---------------------------------------------------------------------------
# Keyword search baseline: search_keywords
# ---------------------------------------------------------------------------


SAMPLE_PASSAGES = [
    {
        "passage_id": "p1",
        "text": "Maize leaves show ragged holes from fall armyworm feeding.",
    },
    {
        "passage_id": "p2",
        "text": "Early scouting of maize fields helps detect armyworm larvae.",
    },
    {
        "passage_id": "p3",
        "text": "Proper spacing and weeding improve crop yield.",
    },
]


def test_search_keywords_ranks_by_unique_keyword_overlap():
    results = search_keywords(
        "My maize leaves have ragged holes, armyworm!",
        SAMPLE_PASSAGES,
        top_k=3,
    )
    assert [r["passage_id"] for r in results] == ["p1", "p2", "p3"]
    assert results[0]["score"] == 5  # maize, leaves, ragged, holes, armyworm
    assert results[1]["score"] == 2  # maize, armyworm
    assert results[2]["score"] == 0


def test_search_keywords_returns_expected_fields():
    results = search_keywords("maize armyworm", SAMPLE_PASSAGES, top_k=1)
    assert len(results) == 1
    assert set(results[0].keys()) == {"passage_id", "text", "score"}
    assert results[0]["passage_id"] == "p1"
    assert results[0]["text"] == SAMPLE_PASSAGES[0]["text"]
    assert results[0]["score"] == 2


def test_search_keywords_preserves_original_order_on_tied_scores():
    passages = [
        {"passage_id": "first", "text": "maize pest control"},
        {"passage_id": "second", "text": "maize pest management"},
        {"passage_id": "third", "text": "maize pest scouting"},
    ]
    results = search_keywords("maize pest", passages, top_k=3)
    assert [r["passage_id"] for r in results] == ["first", "second", "third"]
    assert all(r["score"] == 2 for r in results)


def test_search_keywords_top_k_limits_results():
    results = search_keywords("maize", SAMPLE_PASSAGES, top_k=2)
    assert len(results) == 2


def test_search_keywords_empty_passages_returns_empty_list():
    assert search_keywords("maize armyworm", [], top_k=3) == []


def test_search_keywords_top_k_zero_returns_empty_list():
    assert search_keywords("maize armyworm", SAMPLE_PASSAGES, top_k=0) == []


@pytest.mark.parametrize("bad_query", [None, 123, ["maize"], {"q": "maize"}])
def test_search_keywords_rejects_invalid_query(bad_query):
    with pytest.raises(TypeError):
        search_keywords(bad_query, SAMPLE_PASSAGES, top_k=1)


@pytest.mark.parametrize("bad_passages", [None, "passage", {"passage_id": "p1"}])
def test_search_keywords_rejects_non_list_passages(bad_passages):
    with pytest.raises(TypeError):
        search_keywords("maize", bad_passages, top_k=1)


@pytest.mark.parametrize(
    "bad_item,expected_exc",
    [
        ("not a dict", TypeError),
        ({"passage_id": "p1"}, ValueError),
        ({"text": "missing id"}, ValueError),
        ({"passage_id": "p1", "text": 42}, TypeError),
        ({"passage_id": "p1", "text": None}, TypeError),
    ],
)
def test_search_keywords_rejects_invalid_passage_structures(bad_item, expected_exc):
    with pytest.raises(expected_exc):
        search_keywords("maize", [bad_item], top_k=1)


@pytest.mark.parametrize("bad_top_k", [True, False, 1.5, "1"])
def test_search_keywords_rejects_non_integer_top_k(bad_top_k):
    with pytest.raises(TypeError):
        search_keywords("maize", SAMPLE_PASSAGES, top_k=bad_top_k)


def test_search_keywords_rejects_negative_top_k():
    with pytest.raises(ValueError):
        search_keywords("maize", SAMPLE_PASSAGES, top_k=-1)
