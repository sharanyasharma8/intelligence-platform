"""Deterministic structured-output evaluation metrics."""

from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from typing import Any

from campaignbrief_lab.schema import LIST_FIELDS, OUTPUT_FIELDS, validate_extraction

EVALUATED_FIELDS = tuple(sorted(OUTPUT_FIELDS - {"evidence"}))


def _normalise(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, list):
        return sorted(_normalise(item) for item in value)
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value.strip().casefold())
    if isinstance(value, (int, float, Decimal)):
        try:
            return str(Decimal(str(value)).normalize())
        except InvalidOperation:
            return str(value)
    if isinstance(value, bool):
        return value
    return value


def _set_metrics(expected: list[Any], predicted: list[Any]) -> dict[str, float]:
    gold = Counter(_normalise(item) for item in expected)
    guess = Counter(_normalise(item) for item in predicted)
    true_positive = sum((gold & guess).values())
    predicted_count = sum(guess.values())
    gold_count = sum(gold.values())
    precision = true_positive / predicted_count if predicted_count else 0.0
    recall = true_positive / gold_count if gold_count else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def score_extractions(
    gold: dict[str, Any],
    predicted: dict[str, Any],
) -> dict[str, Any]:
    """Score one output pair; schema validity is reported separately from field accuracy."""
    schema_errors = validate_extraction(predicted)
    per_field: dict[str, bool] = {}
    presence_gold: list[bool] = []
    presence_predicted: list[bool] = []
    list_gold: list[Any] = []
    list_predicted: list[Any] = []

    for field in EVALUATED_FIELDS:
        expected_value = gold.get(field)
        predicted_value = predicted.get(field)
        per_field[field] = _normalise(expected_value) == _normalise(predicted_value)
        gold_present = expected_value is not None and expected_value != [] and expected_value != ""
        predicted_present = (
            predicted_value is not None and predicted_value != [] and predicted_value != ""
        )
        presence_gold.append(gold_present)
        presence_predicted.append(predicted_present)
        if field in LIST_FIELDS:
            list_gold.extend((field, _normalise(item)) for item in (expected_value or []))
            list_predicted.extend((field, _normalise(item)) for item in (predicted_value or []))

    exact_count = sum(per_field.values())
    presence_metrics = _set_metrics(
        [str(index) for index, is_present in enumerate(presence_gold) if is_present],
        [str(index) for index, is_present in enumerate(presence_predicted) if is_present],
    )
    list_metrics = _set_metrics(list_gold, list_predicted)
    field_count = len(EVALUATED_FIELDS)
    return {
        "schema_valid": not schema_errors,
        "schema_errors": schema_errors,
        "field_exact_match_rate": exact_count / field_count if field_count else 0.0,
        "exact_record_match": exact_count == field_count and not schema_errors,
        "per_field_exact_match": per_field,
        "field_presence_precision": presence_metrics["precision"],
        "field_presence_recall": presence_metrics["recall"],
        "field_presence_f1": presence_metrics["f1"],
        "list_item_precision": list_metrics["precision"],
        "list_item_recall": list_metrics["recall"],
        "list_item_f1": list_metrics["f1"],
    }


def aggregate_scores(scores: list[dict[str, Any]]) -> dict[str, Any]:
    if not scores:
        raise ValueError("at least one score is required")
    field_names = sorted(scores[0]["per_field_exact_match"])
    per_field = {
        name: sum(bool(score["per_field_exact_match"][name]) for score in scores) / len(scores)
        for name in field_names
    }
    return {
        "record_count": len(scores),
        "schema_valid_rate": sum(bool(score["schema_valid"]) for score in scores) / len(scores),
        "field_exact_match_rate": sum(float(score["field_exact_match_rate"]) for score in scores)
        / len(scores),
        "exact_record_match_rate": sum(bool(score["exact_record_match"]) for score in scores)
        / len(scores),
        "field_presence_precision": sum(float(score["field_presence_precision"]) for score in scores)
        / len(scores),
        "field_presence_recall": sum(float(score["field_presence_recall"]) for score in scores)
        / len(scores),
        "field_presence_f1": sum(float(score["field_presence_f1"]) for score in scores) / len(scores),
        "list_item_precision": sum(float(score["list_item_precision"]) for score in scores)
        / len(scores),
        "list_item_recall": sum(float(score["list_item_recall"]) for score in scores)
        / len(scores),
        "list_item_f1": sum(float(score["list_item_f1"]) for score in scores) / len(scores),
        "per_field_exact_match": per_field,
    }
