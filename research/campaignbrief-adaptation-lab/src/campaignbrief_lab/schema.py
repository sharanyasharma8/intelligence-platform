"""Versioned output contract for structured campaign brief extraction."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

SCHEMA_VERSION = "1.0"

STRING_FIELDS = (
    "campaign_name",
    "brand",
    "product",
    "campaign_objective",
    "target_audience",
    "start_date",
    "end_date",
    "budget_amount",
    "currency",
)

LIST_FIELDS = (
    "platforms",
    "geographies",
    "languages",
    "deliverables",
    "mandatory_mentions",
    "restrictions",
    "missing_fields",
)

OUTPUT_FIELDS = frozenset(
    (*STRING_FIELDS, *LIST_FIELDS, "needs_clarification", "evidence")
)

EVIDENCE_FIELDS = frozenset(
    {"field_name", "source_id", "quote", "start_char", "end_char"}
)


def validate_extraction(value: Any) -> list[str]:
    """Return schema errors. An empty list means the payload matches this schema."""
    if not isinstance(value, dict):
        return ["extraction must be a JSON object"]

    errors: list[str] = []
    missing = OUTPUT_FIELDS - value.keys()
    extra = value.keys() - OUTPUT_FIELDS
    if missing:
        errors.append(f"missing fields: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"unexpected fields: {', '.join(sorted(extra))}")

    for field in STRING_FIELDS:
        if field in value and value[field] is not None and not isinstance(value[field], str):
            errors.append(f"{field} must be a string or null")

    for field in LIST_FIELDS:
        if field in value:
            items = value[field]
            if not isinstance(items, list) or any(not isinstance(item, str) for item in items):
                errors.append(f"{field} must be a list of strings")

    if "needs_clarification" in value and not isinstance(value["needs_clarification"], bool):
        errors.append("needs_clarification must be a boolean")

    if "budget_amount" in value and value["budget_amount"] is not None:
        try:
            amount = Decimal(str(value["budget_amount"]))
            if not amount.is_finite() or amount < 0:
                errors.append("budget_amount must be a finite non-negative number")
        except (InvalidOperation, ValueError):
            errors.append("budget_amount must be a finite non-negative number")

    currency = value.get("currency")
    if currency is not None and (
        not isinstance(currency, str)
        or len(currency) != 3
        or not currency.isascii()
        or not currency.isalpha()
        or currency.upper() != currency
    ):
        errors.append("currency must be a three-letter currency code or null")

    for field in ("start_date", "end_date"):
        raw = value.get(field)
        if raw is not None:
            try:
                date.fromisoformat(raw)
            except (TypeError, ValueError):
                errors.append(f"{field} must use YYYY-MM-DD or null")

    if value.get("budget_amount") is not None and currency is None:
        errors.append("currency is required when budget_amount is present")

    evidence = value.get("evidence")
    if "evidence" in value:
        if not isinstance(evidence, list):
            errors.append("evidence must be a list")
        else:
            for index, item in enumerate(evidence):
                if not isinstance(item, dict):
                    errors.append(f"evidence[{index}] must be an object")
                    continue
                missing_evidence = EVIDENCE_FIELDS - item.keys()
                extra_evidence = item.keys() - EVIDENCE_FIELDS
                if missing_evidence:
                    errors.append(
                        f"evidence[{index}] missing fields: {', '.join(sorted(missing_evidence))}"
                    )
                if extra_evidence:
                    errors.append(
                        f"evidence[{index}] unexpected fields: {', '.join(sorted(extra_evidence))}"
                    )
                for key in ("field_name", "source_id", "quote"):
                    if key in item and not isinstance(item[key], str):
                        errors.append(f"evidence[{index}].{key} must be a string")
                for key in ("start_char", "end_char"):
                    if key in item and item[key] is not None and (
                        not isinstance(item[key], int) or item[key] < 0
                    ):
                        errors.append(f"evidence[{index}].{key} must be a non-negative integer or null")
                if (
                    isinstance(item.get("start_char"), int)
                    and isinstance(item.get("end_char"), int)
                    and item["end_char"] < item["start_char"]
                ):
                    errors.append(f"evidence[{index}] end_char must not precede start_char")

    return errors
