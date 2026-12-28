"""Baseline implementations for the Farmtech project.

This module contains B0 baselines only. It does not implement B1, CNN
classification, TF-IDF retrieval, or the confidence/source-support decision
gate.
"""

from __future__ import annotations

import math
import string
from collections.abc import Iterable
from typing import Any

import numpy as np


def _is_missing_label(label: Any) -> bool:
    if label is None:
        return True

    try:
        if isinstance(label, (float, np.floating)):
            return math.isnan(float(label))
    except (TypeError, ValueError, OverflowError):
        pass

    try:
        hash(label)
    except TypeError:
        return True

    return False


def train_b0(y_train: Iterable[Any]) -> dict[str, Any]:
    """Train a majority-class model and return its simple representation.

    Labels that appear first in the training sequence win deterministic
    frequency ties.
    """
    if y_train is None:
        raise ValueError("y_train must be a non-empty one-dimensional sequence")

    if isinstance(y_train, (str, bytes)):
        raise ValueError("y_train must be a non-empty one-dimensional sequence")

    try:
        labels = np.asarray(y_train, dtype=object)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "y_train must be a non-empty one-dimensional sequence"
        ) from exc

    if labels.ndim != 1:
        raise ValueError("y_train must be a non-empty one-dimensional sequence")
    if labels.size == 0:
        raise ValueError("y_train must not be empty")

    frequencies: dict[Any, int] = {}
    first_seen: list[Any] = []

    for label in labels:
        if _is_missing_label(label):
            raise ValueError("y_train contains invalid or missing labels")

        if label not in frequencies:
            frequencies[label] = 0
            first_seen.append(label)
        frequencies[label] += 1

    highest_frequency = max(frequencies.values())
    majority_class = next(
        label for label in first_seen if frequencies[label] == highest_frequency
    )
    return {"majority_class": majority_class}


def predict_b0(model: dict[str, Any], n_samples: int) -> np.ndarray:
    """Repeat the trained majority class for n_samples predictions."""
    if not isinstance(model, dict):
        raise ValueError("model must be a dictionary returned by train_b0")
    if "majority_class" not in model:
        raise ValueError("model must contain a majority_class")
    if _is_missing_label(model["majority_class"]):
        raise ValueError("model contains an invalid majority_class")

    if isinstance(n_samples, (bool, np.bool_)) or not isinstance(
        n_samples, (int, np.integer)
    ):
        raise TypeError("n_samples must be a non-negative integer")

    n_samples = int(n_samples)
    if n_samples < 0:
        raise ValueError("n_samples must be non-negative")

    return np.full(n_samples, model["majority_class"], dtype=object)


def _normalize_tokens(text: Any) -> set[str]:
    if not isinstance(text, str):
        raise TypeError("query and passage text must be strings")

    punctuation = str.maketrans(
        {punctuation_mark: " " for punctuation_mark in string.punctuation}
    )
    normalized = text.lower().translate(punctuation)
    return {token for token in normalized.split() if token}


def search_keywords(
    query: str,
    passages: list[dict[str, Any]],
    top_k: int = 1,
) -> list[dict[str, Any]]:
    """Rank passages by unique keyword-overlap score."""
    if not isinstance(query, str):
        raise TypeError("query must be a string")
    if not isinstance(passages, list):
        raise TypeError("passages must be a list")
    if isinstance(top_k, (bool, np.bool_)) or not isinstance(
        top_k, (int, np.integer)
    ):
        raise TypeError("top_k must be a non-negative integer")

    top_k = int(top_k)
    if top_k < 0:
        raise ValueError("top_k must be non-negative")
    if top_k == 0 or not passages:
        return []

    query_tokens = _normalize_tokens(query)
    ranked: list[tuple[int, int, dict[str, Any]]] = []

    for index, passage in enumerate(passages):
        if not isinstance(passage, dict):
            raise TypeError("each passage must be a dictionary")
        if "passage_id" not in passage or "text" not in passage:
            raise ValueError("each passage must contain passage_id and text")

        passage_tokens = _normalize_tokens(passage["text"])
        score = len(query_tokens & passage_tokens)
        result = {
            "passage_id": passage["passage_id"],
            "text": passage["text"],
            "score": score,
        }
        ranked.append((-score, index, result))

    ranked.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in ranked[:top_k]]
