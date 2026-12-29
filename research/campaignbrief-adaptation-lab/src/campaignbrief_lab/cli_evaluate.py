from __future__ import annotations

import argparse
import json
from pathlib import Path

from campaignbrief_lab.dataset import load_jsonl
from campaignbrief_lab.metrics import aggregate_scores, score_extractions


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate structured campaign brief predictions.")
    parser.add_argument("dataset")
    parser.add_argument("predictions")
    parser.add_argument("--split", choices=("train", "validation", "test"))
    parser.add_argument("--output")
    args = parser.parse_args()

    records = load_jsonl(args.dataset)
    if args.split:
        records = [record for record in records if record.get("split") == args.split]
    predictions = {}
    for _line_number, raw in enumerate(
        Path(args.predictions).read_text(encoding="utf-8").splitlines(), 1
    ):
        if not raw.strip():
            continue
        payload = json.loads(raw)
        record_id = str(payload["record_id"])
        if record_id in predictions:
            raise ValueError(f"duplicate prediction for record_id {record_id!r}")
        predictions[record_id] = payload["prediction"]

    expected_ids = {str(record["record_id"]) for record in records}
    if expected_ids != set(predictions):
        missing = sorted(expected_ids - set(predictions))
        unexpected = sorted(set(predictions) - expected_ids)
        raise ValueError(
            f"prediction IDs must match selected dataset records; missing={missing}, "
            f"unexpected={unexpected}"
        )

    by_id = {str(record["record_id"]): record for record in records}
    row_scores = []
    for record_id, prediction in predictions.items():
        score = score_extractions(by_id[record_id]["gold"], prediction)
        score["record_id"] = record_id
        row_scores.append(score)

    result = {
        "split": args.split or "all",
        "summary": aggregate_scores(row_scores),
        "per_record": row_scores,
        "limitations": [
            "Synthetic examples are not evidence of real-world model performance.",
            "Exact-match metrics do not replace human review of semantic correctness.",
            "Field-level list metrics do not measure whether each item is supported by source text.",
        ],
    }
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
