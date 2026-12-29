from __future__ import annotations

import unittest

from campaignbrief_lab.dataset import assign_group_splits, validate_split_disjoint
from campaignbrief_lab.metrics import aggregate_scores, score_extractions
from campaignbrief_lab.schema import OUTPUT_FIELDS, validate_extraction


def make_extraction() -> dict:
    value = {field: None for field in OUTPUT_FIELDS}
    for field in (
        "platforms",
        "geographies",
        "languages",
        "deliverables",
        "mandatory_mentions",
        "restrictions",
        "missing_fields",
        "evidence",
    ):
        value[field] = []
    value["needs_clarification"] = False
    return value


class SchemaTests(unittest.TestCase):
    def test_complete_schema_is_valid(self):
        self.assertEqual(validate_extraction(make_extraction()), [])

    def test_unknown_fields_are_rejected(self):
        extraction = make_extraction()
        extraction["unexpected"] = "value"
        self.assertTrue(any("unexpected fields" in error for error in validate_extraction(extraction)))

    def test_budget_requires_currency(self):
        extraction = make_extraction()
        extraction["budget_amount"] = "1000"
        self.assertTrue(any("currency is required" in error for error in validate_extraction(extraction)))


class SplitTests(unittest.TestCase):
    def test_group_split_is_deterministic_and_disjoint(self):
        records = [
            {"record_id": "a1", "campaign_group_id": "client-a", "brief_text": "a"},
            {"record_id": "a2", "campaign_group_id": "client-a", "brief_text": "a revision"},
            {"record_id": "b1", "campaign_group_id": "client-b", "brief_text": "b"},
            {"record_id": "c1", "campaign_group_id": "client-c", "brief_text": "c"},
        ]
        first = assign_group_splits(records, seed=17)
        second = assign_group_splits(records, seed=17)
        self.assertEqual([item["split"] for item in first], [item["split"] for item in second])
        validate_split_disjoint(first)
        client_a = {item["split"] for item in first if item["campaign_group_id"] == "client-a"}
        self.assertEqual(len(client_a), 1)

    def test_overlapping_groups_are_rejected(self):
        records = [
            {"record_id": "a1", "campaign_group_id": "client-a", "split": "train"},
            {"record_id": "a2", "campaign_group_id": "client-a", "split": "test"},
        ]
        with self.assertRaises(ValueError):
            validate_split_disjoint(records)


class MetricTests(unittest.TestCase):
    def test_exact_extraction_scores_one(self):
        gold = make_extraction()
        gold["brand"] = "Northstar Coffee"
        gold["platforms"] = ["Instagram", "YouTube"]
        result = score_extractions(gold, gold)
        self.assertTrue(result["schema_valid"])
        self.assertEqual(result["field_exact_match_rate"], 1.0)
        self.assertTrue(result["exact_record_match"])

    def test_list_metrics_detect_missing_items(self):
        gold = make_extraction()
        predicted = make_extraction()
        gold["platforms"] = ["Instagram", "YouTube"]
        predicted["platforms"] = ["Instagram"]
        result = score_extractions(gold, predicted)
        self.assertEqual(result["list_item_recall"], 0.5)

    def test_aggregate_rejects_empty_scores(self):
        with self.assertRaises(ValueError):
            aggregate_scores([])


if __name__ == "__main__":
    unittest.main()
