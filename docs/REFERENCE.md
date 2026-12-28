# Reference: the JSON report and the MCP tools

For anyone writing code against ai-detect. How to install and use it is in the [README](../README.md).

## The JSON report

This is what `--json` prints and what the dashboard reads.

Top-level keys: `sentences`, `model_ai_pct`, `ai_count`, `human_count`, `skipped_count`, `total`, `model`, `text_metrics`, `pattern_totals` (these nine are unchanged from 1.0.0), plus `models`, `flagged_pattern_totals`, `document_ai_pct`, `passages`, `words`, `blocks`, `operating_point`, `assessment`, `tells`, `perplexity`, `source`, `model_info`, and for an ensemble `per_model` and `ensemble`; for a URL, `page`.

Each sentence: `index`, `block`, `kind`, `sentence`, `label` (`AI`, `Human`, `Skipped`), `confidence`, `ai_prob`, `human_prob`, `diagnostics` (each `pattern`, `match`, `start`, `end`), `scores` (raw probability per model), `calibrated` (per model), `calibrated_prob`, `flags` (per model), `agreement`, `why`, and `perplexity` when requested.

- With one model, `ai_prob` and `label` are the model's raw probability and the 0.5 cut-off, as in 1.0.0. `calibrated_prob` is the same sentence read at the model's 5%-false-positive operating point.
- With several models, `ai_prob` is the ensemble's calibrated mean and `model` is `"ensemble"`.
- `assessment`: `label` (`Likely AI` over 60, `Likely human` under 40, otherwise `Uncertain`), `ai_pct` (the calibrated document score), `confidence` (`high`, `moderate`, `low`), `notes`, `breakdown` (share of words in sentences reading as AI / uncertain / human), `basis`, `words`, and `headline` (the label, unless the text is too short or the models are split, when it says that instead).
- Sentences under five words, and all headings, are `Skipped`. Tables and code blocks are not scored.

## What the MCP tools return

### `detect_ai_text`

Types stand in for the values that change from scan to scan.

```json
{
 "status": "ok",
 "model": "light",
 "models": [
  "light"
 ],
 "model_ai_pct": "float",
 "verdict": "LIKELY AI",
 "document_ai_pct": "float",
 "assessment": {
  "label": "Uncertain",
  "ai_pct": "float",
  "basis": "document",
  "confidence": "low",
  "notes": [
   "str"
  ],
  "breakdown": "{ai, uncertain, human}",
  "words": "int",
  "headline": "Not enough text to tell"
 },
 "operating_point": {
  "target_fpr": "float",
  "fitted": "2026-11-24",
  "flagged_sentences": "int",
  "flagged_passages": "int",
  "calibrated_document_pct": "float",
  "uncalibrated_models": [],
  "note": "str"
 },
 "counts": {
  "ai": "int",
  "human": "int",
  "skipped": "int",
  "total": "int"
 },
 "text_metrics": {
  "mean": "float",
  "stddev": "float",
  "cv": "float",
  "verdict": "very uniform (AI-like)",
  "sentence_count": "int"
 },
 "pattern_totals": {
  "formal_verb": "int",
  "formal_transition": "int",
  "ai_slop": "int"
 },
 "flagged_sentences": [
  "{sentence, ai_prob, diagnostics, why}"
 ],
 "structure_and_style": {
  "note": "str",
  "counts": "{stock_vocabulary}",
  "tells": [
   "{id, label, severity, example, detail}"
  ]
 },
 "scan_id": "20261228-104022-22c20b",
 "dashboard_url": "str",
 "source": {
  "kind": "text",
  "label": "pasted text",
  "title": "",
  "has_screenshot": "bool"
 }
}
```

`detect_ai_file` adds `file`; `detect_ai_url` adds `url`. With several models the result also has `per_model` and `ensemble`, and each flagged sentence has `agreement` and `scores`. With `include_all_sentences=true` it adds `all_sentences`. With `perplexity=true` it adds `perplexity`.

When a needed model is not on disk the same tools return, at once:

```json
{
 "status": "downloading",
 "ready": false,
 "models": [
  "<one status object per model>"
 ],
 "dashboard_url": "http://127.0.0.1:8765/#/models",
 "message": "Downloading light (126.0 MB): 34%, about 1 min left. Watch progress at http://127.0.0.1:8765/#/models. Ask me again in a minute."
}
```

### `get_model_status`

`status` is `ready`, `downloading`, `absent` or `failed`. `state` says `not_downloaded` where `status` says `absent`. A failure carries the reason in `error`. `gated` is true for a model whose authors approve each download, and `needs_access` is true while you still need that approval.

```json
{
 "model": "light",
 "label": "TMR ai-text-detector (RoBERTa-base, int8 ONNX)",
 "approx_mb": 126,
 "bytes_done": 132120576,
 "bytes_total": 132120576,
 "percent": 100.0,
 "eta_seconds": null,
 "error": null,
 "licence": "MIT",
 "runtime": "onnx",
 "gated": false,
 "needs_access": false,
 "downloaded": true,
 "message": "light is downloaded and ready.",
 "state": "ready",
 "status": "ready",
 "note": "light is downloaded and ready.",
 "dashboard_url": "http://127.0.0.1:8765/#/models"
}
```

### `open_dashboard`

```json
{
 "url": "http://127.0.0.1:8765",
 "dashboard_url": "http://127.0.0.1:8765",
 "port": 8765,
 "default_port": 8765,
 "port_fell_back": false,
 "history_enabled": true,
 "version": "2.1.1",
 "message": "The ai-detect dashboard is at http://127.0.0.1:8765"
}
```
