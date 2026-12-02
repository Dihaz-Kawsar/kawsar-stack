---
id: pack-ml-data
name: ML Engineering, PyTorch, RecSys & Data Pipelines Pack
tier: pack
description: Reproducible PyTorch training, RecSys leakage defense, data pipeline schemas, and hybrid regex-vs-LLM structured extraction.
triggers: [ml, pytorch, training, dataset, pipeline, recsys, structured extraction, data]
---

# ML Engineering & Data Pipelines Pack

## When to Use
Training/evaluating ML models, building recommendation or feature pipelines, or extracting structured data from text.

## Core Practices
- **PyTorch Hygiene:** Pin seeds (`torch.manual_seed`, deterministic flags), assert tensor shapes/dtypes/devices at module boundaries, always use `model.eval()` + `torch.no_grad()` for inference, detect `NaN`/`Inf` gradients early.
- **Leakage & RecSys Discipline:** Split train/val/test **before** fitting scalers/encoders/imputers; for time-series and RecSys use strict temporal splits (never random splits that leak future interactions); separate offline retrieval/ranking metrics from online cold-start/popularity bias.
- **Data Pipelines:** Validate input/output dataframe schemas, null rates, and row-count invariants; vectorize/batch I/O before blaming compute.
- **Hybrid Structured Extraction:** Use deterministic regex/parsers for regular fields and reserve LLM extraction strictly for ambiguous text; always validate outputs against a strict schema.

## Anti-Patterns
- Fitting normalization on full dataset, forgetting `optimizer.zero_grad()`, silent shape broadcasting bugs, unvalidated LLM JSON outputs.

## Verification & Stop When
Deterministic smoke run (1 batch / small slice) passes shape, loss-decrease, schema, and zero-NaN assertions.
