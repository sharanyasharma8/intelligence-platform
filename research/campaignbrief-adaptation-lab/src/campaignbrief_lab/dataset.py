"""Dataset loading and leakage-safe group splitting."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from campaignbrief_lab.schema import validate_extraction


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for line_number, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        if not isinstance(record, dict):
            raise ValueError(f"{path}:{line_number}: each row must be a JSON object")
        for required in ("record_id", "campaign_group_id", "brief_text", "gold"):
            if required not in record:
                raise ValueError(f"{path}:{line_number}: missing {required}")
        record_id = str(record["record_id"])
        if not record_id or record_id in seen_ids:
            raise ValueError(f"{path}:{line_number}: record_id must be non-empty and unique")
        if not isinstance(record["campaign_group_id"], str) or not record["campaign_group_id"]:
            raise ValueError(f"{path}:{line_number}: campaign_group_id must be non-empty")
        if not isinstance(record["brief_text"], str) or not record["brief_text"].strip():
            raise ValueError(f"{path}:{line_number}: brief_text must be non-empty")
        errors = validate_extraction(record["gold"])
        if errors:
            raise ValueError(f"{path}:{line_number}: invalid gold extraction: {'; '.join(errors)}")
        seen_ids.add(record_id)
        records.append(record)
    if any("split" in record for record in records):
        validate_split_disjoint(records)
    return records


def assign_group_splits(
    records: list[dict[str, Any]],
    seed: int = 42,
    train_ratio: float = 0.8,
    validation_ratio: float = 0.1,
) -> list[dict[str, Any]]:
    """Assign all records with the same campaign_group_id to one deterministic split."""
    if not records:
        raise ValueError("dataset must contain at least one record")
    if train_ratio <= 0 or validation_ratio < 0:
        raise ValueError("train_ratio must be positive and validation_ratio non-negative")
    if train_ratio + validation_ratio >= 1:
        raise ValueError("train_ratio + validation_ratio must be less than one")

    split_by_group: dict[str, str] = {}
    for group_id in sorted({str(record["campaign_group_id"]) for record in records}):
        digest = hashlib.sha256(f"{seed}:{group_id}".encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:8], byteorder="big") / (2**64)
        if bucket < train_ratio:
            split = "train"
        elif bucket < train_ratio + validation_ratio:
            split = "validation"
        else:
            split = "test"
        split_by_group[group_id] = split

    output = []
    for record in records:
        item = dict(record)
        item["split"] = split_by_group[str(record["campaign_group_id"])]
        output.append(item)
    validate_split_disjoint(output)
    return output


def validate_split_disjoint(records: list[dict[str, Any]]) -> None:
    split_by_group: dict[str, str] = {}
    for record in records:
        group = str(record["campaign_group_id"])
        split = str(record.get("split", ""))
        if split not in {"train", "validation", "test"}:
            raise ValueError(f"record {record.get('record_id')} has an invalid split")
        existing = split_by_group.setdefault(group, split)
        if existing != split:
            raise ValueError(f"campaign group {group!r} appears in multiple splits")


def write_jsonl(path: str | Path, records: list[dict[str, Any]]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
