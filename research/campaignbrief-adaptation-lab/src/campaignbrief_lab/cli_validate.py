from __future__ import annotations

import argparse
import json

from campaignbrief_lab.dataset import assign_group_splits, load_jsonl, write_jsonl


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and split the campaign brief dataset.")
    parser.add_argument("dataset")
    parser.add_argument("--write-splits")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--train-ratio", type=float, default=0.8)
    parser.add_argument("--validation-ratio", type=float, default=0.1)
    args = parser.parse_args()

    records = load_jsonl(args.dataset)
    print(json.dumps({"valid_records": len(records)}, indent=2))
    if args.write_splits:
        split_records = assign_group_splits(
            records, args.seed, args.train_ratio, args.validation_ratio
        )
        write_jsonl(args.write_splits, split_records)
        counts: dict[str, int] = {}
        for record in split_records:
            counts[record["split"]] = counts.get(record["split"], 0) + 1
        print(json.dumps({"split_counts": counts, "output": args.write_splits}, indent=2))


if __name__ == "__main__":
    main()
