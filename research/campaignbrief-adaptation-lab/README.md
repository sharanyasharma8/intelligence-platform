# CampaignBrief Adaptation Lab

**Status:** Independent research package and experiment scaffold. No model result, benchmark improvement or production integration is claimed yet.

A reproducible experiment lab for comparing prompt engineering, retrieval augmentation and supervised fine-tuning for structured marketing campaign brief extraction.

The research question is:

> For extracting campaign requirements into a validated schema, when does model adaptation improve accuracy and consistency enough to justify its training, maintenance and inference cost compared with prompting or RAG?

This is a self-contained research package within the DaurComm repository so the experiment can be developed alongside the brief-intake product workflow. It uses only synthetic fixtures by default and is designed to be extractable into its own repository later.

## Why this task

Marketing agencies receive briefs as PDFs, presentations, spreadsheets, emails and free-form messages. An extraction system must identify the objective, audience, platforms, geography, timing, budget, deliverables, mandatory mentions, restrictions and missing information.

A fluent but unsupported extraction can create expensive downstream errors. The benchmark therefore evaluates structured correctness, evidence traceability, abstention and robustness, not just whether the model produces valid JSON.

## Experiment matrix

| ID | Approach | What it tests |
|---|---|---|
| E0 | Deterministic schema/rules baseline | What can be extracted without a generative model |
| E1 | Zero-shot prompting | Base model with a fixed extraction instruction |
| E2 | Few-shot prompting | Effect of representative examples in the prompt |
| E3 | RAG | Whether retrieved brand and campaign guidelines improve extraction |
| E4 | SFT + LoRA | Whether a task-specific adapter improves structured extraction |
| E5 | SFT + QLoRA | Whether 4-bit quantised training offers a useful memory/quality trade-off |
| E6 | RAG + LoRA/QLoRA | Whether retrieved context and adapted task behaviour are complementary |

All approaches must use the same held-out campaign groups, output schema and evaluation protocol. Prompt versions, source snapshots, model identifiers and adapter revisions must be recorded.

## Evaluation

The package includes an offline dataset validator, deterministic group-aware split assignment and structured prediction evaluator.

Report:
- Schema validity rate.
- Per-field exact-match rate.
- Macro field exact-match rate.
- Exact-record match rate.
- Field-presence precision, recall and F1.
- List-field precision, recall and F1.
- Unsupported or missing evidence findings from a separately reviewed annotation process.
- Latency, prompt/completion tokens, GPU memory and estimated inference cost from the model runner.

The unsupported-claim metric should ultimately be based on independently annotated claims and source spans. An LLM judge can be used as a secondary signal, not as ground truth.

## Dataset contract

Each JSONL record contains:
- record_id: unique example ID.
- campaign_group_id: leakage group. Related briefs, client templates or revisions that could share wording must use the same group ID.
- brief_text: source brief text.
- gold: structured extraction matching the versioned schema.

Do not put private client data, creator contact details or confidential campaign results in this repository. Use synthetic examples, public data with suitable rights, or explicitly authorised and redacted data.

Split by campaign_group_id, never by individual row. Keep related revisions and near-duplicate templates in one partition. The split manifest and dataset checksum should be retained with every experiment.

## Run the offline evaluator

From this directory:

    python -m venv .venv
    python -m pip install -e ".[dev]"
    python scripts/validate_dataset.py examples/synthetic_dataset.jsonl --write-splits examples/synthetic_dataset.split.jsonl
    python scripts/evaluate_predictions.py examples/synthetic_dataset.jsonl examples/synthetic_predictions.jsonl

The two-row sample is intentionally too small for a meaningful train/validation/test partition and is not suitable for model training. It only demonstrates the JSONL contract and local evaluator. Use a larger reviewed dataset with enough independent campaign groups before running the training script.

## Optional LoRA / QLoRA training

Install the training extra on a supported machine:

    python -m pip install -e ".[train]"

The training entry point is:

    python scripts/train_sft.py       --dataset examples/synthetic_dataset.split.jsonl       --model-name Qwen/Qwen2.5-0.5B-Instruct       --method lora       --output-dir artifacts/lora-run

For QLoRA:

    python scripts/train_sft.py       --dataset examples/synthetic_dataset.split.jsonl       --model-name Qwen/Qwen2.5-0.5B-Instruct       --method qlora       --output-dir artifacts/qlora-run

Training uses only rows explicitly assigned to train and validation. Test rows are never passed to the model trainer or used for validation. QLoRA requires a compatible NVIDIA GPU, CUDA runtime and bitsandbytes environment. Model downloads and training can incur hardware, storage and provider costs.

Before publishing a result, replace the tiny synthetic fixture with a sufficiently large, reviewed dataset; ensure group-disjoint train/validation/test partitions; run every baseline; tune only on validation; and report the frozen test results once.

## Quality and safety controls

- Strict output schema with explicit missing/unknown fields.
- Source evidence spans for extracted values.
- No fabricated defaults for missing budget, dates or audience requirements.
- Group-aware split validation to reduce campaign/template leakage.
- No private data in logs or test fixtures.
- Prompt-injection examples are treated as untrusted content and cannot authorize tools or external actions.
- PII masking and permission checks belong in the application ingestion boundary; this research package does not replace those controls.
- Human review remains required before a brief extraction updates a campaign or triggers an external action.

## Current status and next milestones

1. Offline schema, dataset validator, group split and deterministic evaluation.
2. Prompting and RAG inference adapters with reproducible run manifests.
3. LoRA training and baseline comparison on a reviewed dataset.
4. QLoRA comparison on compatible GPU hardware.
5. Adversarial, missing-field, conflicting-field and PII evaluation suite.
6. RAG-plus-adapter experiment and model-selection report.
7. Optional integration with DaurComm brief intelligence after evaluation and approval.

No accuracy, time-saving or cost-reduction claims should be made until measured on a separate, representative holdout and reviewed by humans.
