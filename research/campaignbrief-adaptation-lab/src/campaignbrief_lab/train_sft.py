"""Optional supervised fine-tuning with PEFT LoRA or QLoRA.

This module imports torch/transformers/peft only when the training command is run.
It never reads validation or test records into the training dataset.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from campaignbrief_lab.dataset import load_jsonl


def _training_prompt(brief_text: str) -> str:
    return (
        "You extract structured requirements from marketing campaign briefs. "
        "Use only information supported by the brief. Represent missing fields as null "
        "or an empty list, set needs_clarification when required information is absent, "
        "and attach source evidence spans to extracted fields. Output only valid JSON "
        "matching the campaign brief schema.\n\nBRIEF:\n"
        f"{brief_text}\n\nJSON EXTRACTION:\n"
    )


class _TokenizedDataset:
    def __init__(self, rows: list[dict[str, Any]], tokenizer: Any, max_length: int):
        self.items = []
        for row in rows:
            prompt_ids = tokenizer(
                _training_prompt(row["brief_text"]),
                add_special_tokens=True,
                truncation=False,
            )["input_ids"]
            target_text = json.dumps(row["gold"], ensure_ascii=False, separators=(",", ":"))
            target_ids = tokenizer(target_text, add_special_tokens=False)["input_ids"]
            if tokenizer.eos_token_id is not None:
                target_ids = target_ids + [tokenizer.eos_token_id]
            if len(target_ids) >= max_length:
                raise ValueError(
                    f"target output for {row['record_id']} exceeds max sequence length"
                )
            prompt_limit = max_length - len(target_ids)
            prompt_ids = prompt_ids[-prompt_limit:]
            input_ids = prompt_ids + target_ids
            labels = ([-100] * len(prompt_ids)) + target_ids
            self.items.append(
                {
                    "input_ids": input_ids,
                    "attention_mask": [1] * len(input_ids),
                    "labels": labels,
                }
            )

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, index: int) -> dict[str, list[int]]:
        return self.items[index]


def _collator(tokenizer: Any):
    import torch

    def collate(features: list[dict[str, list[int]]]) -> dict[str, Any]:
        max_length = max(len(item["input_ids"]) for item in features)
        pad_id = tokenizer.pad_token_id
        if pad_id is None:
            raise ValueError("tokenizer must have a pad token")
        input_ids, attention_masks, labels = [], [], []
        for item in features:
            padding = max_length - len(item["input_ids"])
            input_ids.append(item["input_ids"] + [pad_id] * padding)
            attention_masks.append(item["attention_mask"] + [0] * padding)
            labels.append(item["labels"] + [-100] * padding)
        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_masks, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
        }

    return collate


def train(args: argparse.Namespace) -> None:
    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments

    records = load_jsonl(args.dataset)
    train_rows = [row for row in records if row.get("split") == "train"]
    validation_rows = [row for row in records if row.get("split") == "validation"]
    if not train_rows or not validation_rows:
        raise ValueError("dataset must include non-empty train and validation splits")
    if any(row.get("split") == "test" for row in train_rows + validation_rows):
        raise ValueError("test rows must never be supplied to training")

    tokenizer = AutoTokenizer.from_pretrained(args.model_name, trust_remote_code=False)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    quantization_config = None
    compute_dtype = torch.float16

    if args.method == "qlora":
        if not torch.cuda.is_available():
            raise RuntimeError("QLoRA requires a compatible CUDA GPU")
        from transformers import BitsAndBytesConfig

        compute_dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=compute_dtype,
            bnb_4bit_use_double_quant=True,
        )

    model_kwargs: dict[str, Any] = {"trust_remote_code": False}
    if quantization_config is not None:
        model_kwargs["quantization_config"] = quantization_config
        model_kwargs["device_map"] = "auto"
    elif torch.cuda.is_available():
        model_kwargs["torch_dtype"] = compute_dtype

    model = AutoModelForCausalLM.from_pretrained(args.model_name, **model_kwargs)
    if args.method == "qlora":
        model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False

    target_modules = [value.strip() for value in args.target_modules.split(",") if value.strip()]
    if not target_modules:
        raise ValueError("target_modules must include at least one module name")
    model = get_peft_model(
        model,
        LoraConfig(
            r=args.rank,
            lora_alpha=args.alpha,
            lora_dropout=args.dropout,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=target_modules,
        ),
    )
    model.print_trainable_parameters()

    train_dataset = _TokenizedDataset(train_rows, tokenizer, args.max_length)
    validation_dataset = _TokenizedDataset(validation_rows, tokenizer, args.max_length)
    bf16_enabled = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        learning_rate=args.learning_rate,
        logging_steps=10,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        save_total_limit=2,
        report_to=[],
        bf16=bf16_enabled,
        fp16=torch.cuda.is_available() and not bf16_enabled,
        remove_unused_columns=False,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=validation_dataset,
        data_collator=_collator(tokenizer),
    )
    trainer.train()
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(json.dumps({"output_dir": args.output_dir, "method": args.method}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune a causal LM with LoRA or QLoRA.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--model-name", required=True)
    parser.add_argument("--method", choices=("lora", "qlora"), default="lora")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--target-modules", default="q_proj,k_proj,v_proj,o_proj")
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--alpha", type=int, default=32)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=float, default=2)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    args = parser.parse_args()
    train(args)


if __name__ == "__main__":
    main()
