# Changelog

## [2.1.2] - 2026-12-28

### Docs
- `LICENSE` is the plain MIT text again. A note under it still named `desklib` as the default model. The model licences are in `THIRD-PARTY-MODELS.md`.
- `docs/REFERENCE.md` is new: every key of the JSON report and what the MCP tools return. It replaces the generated feature inventory, which mostly repeated the README.
- Working files that nobody needs to use or build ai-detect are gone from the repository: the install transcripts, the inventory's template and generator, the internal design guide, an unused Dockerfile and the dark screenshots no page shows.

## [2.1.1] - 2026-12-28

### Fixed
- **`gpttrace-1b` failed with a cut-off 401 error and an offer to retry.** Its authors now approve each download on Hugging Face, so a new user can't fetch it straight away and a retry never helps. The command line, the dashboard and the MCP tools now say so, with the page to ask on and the token to set (`HF_TOKEN`). `ai-detect models` and the dashboard show "needs access" beside it, and `list_models` and `get_model_status` return a `gated` field. Copies already downloaded are unaffected.
- **A scan over MCP with that model answered "downloading" for ever.** Each call started the failed download again, so the reason never reached Claude. It now comes back on the next call.
- `ai-detect download` with several models, or `all`, stopped at the first one that failed. It now fetches the rest and reports the failures at the end.

### Docs
- The README explains how to get access to `gpttrace-1b`.
- Four statements were too broad. A plain install runs everything on the CPU on Windows, not on Linux, where the PyTorch models use an NVIDIA card. The npx route gets the CPU build of PyTorch on Windows, not on Linux. A split between models lowers the confidence by one level, not always to low, and "The models disagree" appears only when the confidence is low.
- npx can't find the command from inside a clone of this repository. The README says to run it from another folder.

## [2.1.0] - 2026-12-28

Fix suggestions are gone: ai-detect highlights machine-style writing and names the pattern, and no longer tells you how to rewrite it ([#2](https://github.com/houtini-ai/ai-detect/issues/2)). That removes a key from the MCP result, hence the minor version. Also: MCP errors reach the client again under SDK 2.x, and the PyTorch models pick the GPU with the most free memory.

### Added
- **A redesigned dashboard**, following the design guide Houtini's own tools share (`docs/DESIGN.md`). One purple for anything you can act on, in light and dark; human-like text is grey in the split bar, not green; the weakest highlights are off until you ask for them; there's a colour key beside the text; the model list sits behind one line, so the Scan button is always on screen; and every page fits a phone. Light is now the default theme. The HTML report matches.
- **The verdict says when it can't tell.** Text under about 150 words reads "Not enough text to tell", and an ensemble that splits reads "The models disagree", on the dashboard and in the HTML report. The new `assessment.headline` carries those words. `assessment.label`, the CLI's lines and the scores are unchanged.
- Houtini's typefaces (Schibsted Grotesk, Newsreader and JetBrains Mono) are bundled with the package (144 KB, SIL Open Font License) and served from your own machine, so the dashboard still makes no external requests.

### Removed
- **Fix suggestions, everywhere** ([#2](https://github.com/houtini-ai/ai-detect/issues/2)). ai-detect highlights machine-style writing; it no longer tells you how to rewrite it. Sentence-pattern findings are now `{pattern, match, start, end}`, and structure, style and visual tells have no `suggestion` key. The CLI drops its `->` advice lines and the `: try ...` after each pattern; the CSV export's `suggestions` column is now `matches` (the matched words); the HTML report's tells table shows Detail in place of Suggestion. **This changes the MCP result shape**: a client that read `suggestion` from `flagged_sentences[].diagnostics` or `structure_and_style.tells` will find it missing.
- **The `missing_contraction` pattern.** Plenty of people write "it is", and the pattern only existed to suggest the contraction.
- **The dashboard's Rewrite tab**, replaced by a **Flagged** tab: the same list of sentences (calibrated score of 50% or more, or any pattern hit), each with the patterns it matched and nothing to change them to. The Sentence tab's "Rewrite" section is now "Patterns".

### Fixed
- **MCP errors arrived with no reason.** With version 2 of the MCP Python SDK, which `mcp>=1.10,<3` resolves to on a fresh install, a tool's error text reaches the client only when the tool raises the SDK's `ToolError`. ai-detect raised `ValueError`, `RuntimeError` and `OSError`, so every failure (an unknown model, a missing file, URL input without Playwright, a failed job) reached the client as `Error executing tool <name>` and nothing more. Those three are now re-raised as `ToolError` at the tool boundary, so the message gets through; anything else is still treated by the SDK as a crash and logged. Checked against SDK 2.3.0 and 1.10.1.
- Opening a second result in one visit left the first one's handlers running. The optional vision check was then sent twice, once with the earlier scan's screenshot.
- Table rows, cards and page regions on the dashboard now work from the keyboard.
- Sentences too short to score were missing from the dashboard's Text view: a style meant for a hidden link was hiding them. They're shown in grey now.
- The Models, History and Compare tables scroll inside their own box on a phone-width screen. The Models page used to push the whole page sideways.

### Changed
- **The PyTorch models (`desklib`, `tabularis`, `conpara`) use the GPU with the most free memory**, not always the first. Free memory is read from `nvidia-smi` and matched to PyTorch's devices by UUID, because `torch.cuda.mem_get_info` creates a CUDA context on every device it is asked about and holds it for the life of the process (seen on two RTX 4090s: a context appeared on the card queried and nothing else). Under `--device auto`, a model that would not fit on even the emptiest GPU, with 1 GB to spare, runs on the CPU and says so in the log; `--device cuda` still tries the emptiest GPU. Without `nvidia-smi`, the first device is used, as before.

### Docs
- The result-page diagram is redrawn. It still showed the old Rewrite tab.
- The README and `docs/HOW-IT-WORKS.md` had a full language edit. The README's sample output still showed the old fix suggestions; it's now real output from this version, on a sample file that ships in the repo.
- GPU routes rewritten with measurements from Windows 11 on two RTX 4090s, 5 Dec 2026. `desklib` was about fourteen times faster on CUDA: 158 ms against 2,312 ms for 64 sentences, both on PyTorch 2.14.1+cu130. The ONNX models gained little or nothing on DirectML, so the advice for them is to stay on the CPU. Install steps for a CUDA build of PyTorch, and why the npx route doesn't get one.
- The README says what an MCP client sees when a call fails, and the Limits section lists which models have been run on a GPU.
- All screenshots retaken on 28 Dec 2026 to show the Flagged tab and the new typefaces. The worked example's figures have moved a little since 25 Nov (ensemble 13.7% to 13.3%, `gpttrace-150m` alone 6.3% to 4.5%). The scoring code hasn't changed: on the bundled sample, `light` gives the same scores before and after this release's changes. The README quotes the new run (`docs/eval-data/worked-example-2026-12-28.json`), and `docs/MODEL-EVAL-2026-11.md` keeps the 25 Nov one.
- `scripts/build_features_doc.py` read SDK 1.x field names (`inputSchema`, `readOnlyHint`) and failed under SDK 2.x. It reads either now.

### Tests
- `tests/test_gpu_select.py`: the emptiest GPU is chosen, devices are matched by UUID rather than position, the CPU is used when a model fits on no GPU, `nvidia-smi` output is parsed, and `torch.cuda.mem_get_info` is never called.
- `tests/test_mcp_stdio.py` read the SDK 1.x field `isError`, which SDK 2.x renamed `is_error`, so it failed on a fresh install. It now reads either, and checks that a failed call's reason reaches the client, not only that the call failed. That second check fails on the code before this fix.

## [2.0.1] - 2026-11-25

A patch to 2.0.0. No change to the models, the scores, the CLI flags or the MCP tools.

### Fixed
- **The Sentences view drew its table over the side panel.** On a result page with several models (five, plus the perplexity column, in the reported case) the table was wider than its column, so the Combined and Perplexity columns were printed on top of the side panel. The Sentences view now takes the full width with the side panel under it, and the table scrolls sideways inside its own box if it is still too wide. Text and Page views are unchanged. Clicking a row marks it and brings its detail into view.
- The HTML report's Models table headed each model's own document probability "Doc score". It is the raw figure, and the heading now says "Doc score (raw)".
- `--help` said `--device auto` means "GPU if available". For the ONNX models, the default among them, a standard install runs on the CPU even with a GPU present. The help text and the `detect_ai_text` tool description now say what happens for each model family.

### Changed
- Docs: statements written before the release are corrected. The npm package `@houtini/ai-detect` and the MCP registry entry `io.github.houtini-ai/ai-detect` exist (2.0.0, 25 Nov 2026); the tool is still not on PyPI. The npm commands given are the ones that were run against the published package. The Rewrite tab is described as the code behaves: sentences with a calibrated score of 50% or more, or with any pattern hit.
- All screenshots retaken with 2.0.1 from the same worked-example page. Its figures came out the same as on the 2.0.0 run.

### Tests
- Browser tests that measure bounding boxes: the Sentences table against the side panel from 1100 to 1920 px, with one model and with five models plus perplexity; the other views, side tabs and pages at 1440 px.
- The Models page, the README and the docs called the RAID ranking they use "the leaderboard's default view". It is the all-attacks view; the leaderboard opens on its no-attack view, where the ranks differ. The ranks and scores are unchanged, only the description.

### Added
- `uv.lock`, so `uv` installs the same dependency versions each time (suggested in #1).

## [2.0.0] - 2026-11-25

Previous version: 1.0.0. This is a major version because existing installs are affected: the default model changes from `desklib` to `gpttrace-150m`, the Python floor rises from 3.9 to 3.11, the MCP server now runs detection in a second process, and `get_model_status` gains states it did not have before. The CLI flags and the five original MCP tool names, parameters and result keys are unchanged.

### Fixed
- **The MCP server hung on Windows.** With a thread blocked reading standard input, loading a C-extension module in another thread never completes. The server imported its ML libraries in a background thread after the stdio loop started, so detect calls waited for ever. Detection now runs in a separate engine process with its standard input closed.
- A fresh install could not start the MCP server: `mcp>=1.0` resolved to SDK 2.x, which removed `mcp.server.fastmcp`. Both SDK lines are now supported and the pin is `mcp>=1.10,<3`.
- Headings and list items with no closing full stop were glued to the next paragraph and scored as one sentence. Text is now parsed into blocks first.
- Sentences were split inside abbreviations ("e.g.", "Dr.").
- Pattern false positives: "it has three ports" flagged as a missing contraction; "features" and "addresses" as nouns flagged as formal verbs.
- Pattern misses: only one inflection and only US spelling were matched ("provide", "leveraging", "utilises" were not); curly apostrophes defeated the phrase list.
- A mistyped file name given as the positional argument was scored as text.
- `--compare` with a missing file raised a traceback; non-UTF-8 files raised `UnicodeDecodeError`.
- An unknown model was only rejected after waiting for the default model to download.
- Code review, 24 Nov 2026:
  - A scan waiting on a model whose download failed restarted the download every half second and never reported the failure. A failed download now stays failed until it is asked for again (Retry, `prefetch`, `ai-detect download`, or the next MCP detect call), and the waiting scan ends with the reason.
  - URL input could be pointed at this machine or the local network, directly or through a redirect. Loopback, private, link-local, carrier-grade NAT, multicast, unspecified and reserved addresses are now refused, for the URL itself and for every request the page makes. `AI_DETECT_ALLOW_PRIVATE_URLS=1` lifts the rule.
  - The MCP server could wait for ever on an engine that started but printed nothing. The start now has a real deadline (`AI_DETECT_READY_TIMEOUT`), after which the engine is stopped and the call fails with the log's path. The engine's output is read for as long as it runs.
  - The MCP server attached to any dashboard on the default port, including another version's. It now attaches only to its own version and otherwise starts its own engine.
  - The URL fetch timeout applied to each step separately, so a fetch could take several times the stated limit. One deadline now covers navigation, settling, scrolling, extraction and the screenshot.
  - The HTML export showed an empty perplexity figure (it read a key that does not exist). It now shows the document and mean perplexity and both burstiness figures.
  - Temp files written for uploaded `.html` content were left behind by Compare, and by Scan when the model id was wrong.
  - On Windows the engine could exit at once, or wait on the wrong handle, when watching for its parent process: the handle functions are now declared with pointer-sized handles, and if the handle cannot be opened the engine polls whether the parent is alive.
  - A progress listener was left registered after every blocking download.
- Found while documenting, 25 Nov 2026:
  - A URL scan printed a Python traceback when Playwright was installed but its driver or Chromium could not start (missing system libraries on a bare Linux image, for example). It now prints the install message, the `playwright install --with-deps chromium` command and the underlying error line.
  - The dashboard's History and Batch tables showed a single-model scan's raw document score beside a verdict taken from the calibrated one. They now show the calibrated score, as the result page does, and mark the raw sentence mean as raw.
  - The dashboard's Compare table read "LIKELY AI" on both sides while the two cards above it read "Likely AI" and "Uncertain". The table now repeats the cards' verdict and calibrated score; the raw rows are labelled raw.
  - A download message could say "about 1 min left" beside `eta_seconds: 6`. Under 45 seconds it now says "less than a minute left", and otherwise the nearest whole minute. The command-line progress bar and the dashboard use the same wording.
  - `scripts/make_screenshots.py` now starts its own dashboard on the default port with a neutral data folder, so no screenshot shows a temp path, a user folder or a fallback port.
  - The exported HTML report showed a single-model scan's raw document score under a verdict read from the calibrated one. It now shows the calibrated score, with the raw one on its own labelled line.
  - A URL scan of a Substack post ended with "No readable article text". Two causes in the page extractor: the article element's own class name (`newsletter-post`) matched the noise list, and it sat inside a `display: contents` wrapper, which has an empty rectangle and was taken for an invisible element. An element that holds most of the page's paragraph text is now kept whatever it is called, and a `display: contents` wrapper counts as visible.
  - When Playwright's own driver cannot start on Linux (its bundled Node needs `libatomic.so.1`, missing from the `debian:12`, `debian:12-slim` and `ubuntu:24.04` images), the message now names `apt-get install -y libatomic1`. Without that library neither `playwright install` command can run.

### Added
- A model registry with six detectors: `gpttrace-150m` (the default), `gpttrace-1b`, `desklib`, `light`, `tabularis`, `conpara`. Each carries its licence, size and RAID rank with source and read date.
- Ensembles: `--model a,b,c` or `--ensemble`, up to five models, each read at its own calibrated operating point.
- Document-level scores (passages of about 200 words) beside the per-sentence scores, and an assessment with a stated confidence.
- URL input (`--url`, MCP `detect_ai_url`, web UI) through headless Chromium. Optional `[web]` extra.
- Structure and style tells: 24 page-level checks, reported separately from model scores.
- Visual tells from the rendered page's geometry, with an annotated screenshot. Optional vision-model second opinion, off by default.
- Optional GPT-2 perplexity and burstiness readout (`--perplexity`).
- A local web UI: `ai-detect serve`. Scan, compare, batch, history, models, export (HTML, CSV, JSON).
- Model downloads in the background with progress, resumable; `ai-detect download <model|all>`; MCP `prefetch`.
- MCP: `detect_ai_url`, `scan_batch`, `prefetch`, `open_dashboard`; server instructions; tool annotations; progress and log notifications; every result carries `dashboard_url`.
- `ai-detect models`, `--batch`, `--export`, `--version`.
- Packaging prepared: npm launcher `@houtini/ai-detect`, `server.json`, MCPB `manifest.json`, release checks.

### Changed
- **The default model is `gpttrace-150m`. It was `desklib`.** A bare `ai-detect draft.txt`, an MCP detect call with no `model`, and the dashboard's first scan now use it.
  - Why (figures from `docs/MODEL-EVAL-2026-11.md`, CPU, 24 Nov 2026): the download is 151 MB against 1.74 GB; it scores a sentence in 6.2 ms against 49.8 ms; it is 4th of 61 on RAID against 42nd; 8% of human passages scored over 0.5 against 12%; 3 of 24 casual sentences scored over 0.5 against 17. Its passage AUROC on the local corpus is lower (0.969 against 0.996).
  - Licence: the `gpttrace-150m` weights are CC BY-SA 4.0 (`desklib` is MIT). ai-detect downloads them from the authors' Hugging Face repo and does not redistribute them. Running the model puts no condition on your text, on the results or on ai-detect's MIT code. Attribution and share-alike apply to someone who redistributes or adapts the weights themselves.
  - To keep the old behaviour: `--model desklib` on the command line, `"model": "desklib"` in an MCP call, or tick desklib in the dashboard. `desklib` is unchanged and still supported. Scores from the two models are not comparable with each other.
- ONNX Runtime (`onnxruntime>=1.20`, the CPU build) is now a core dependency, because the default model runs on it. `pip install .` is enough for the default. The `light` and `onnx` extras remain as aliases that add nothing.
- The `gpu-directml` extra installs nothing now. It used to install `onnxruntime-directml`, which cannot share an environment with the core `onnxruntime`: both ship the same package folder, and with both installed the CPU build won (providers were `AzureExecutionProvider` and `CPUExecutionProvider` only, checked 25 Nov 2026). To run the ONNX models on a GPU, replace the build after installing: `pip uninstall -y onnxruntime`, then `pip install --force-reinstall onnxruntime-directml` (Windows) or `onnxruntime-gpu` (NVIDIA CUDA). With no GPU build installed the ONNX models run on the CPU on every platform.
- The npm launcher no longer asks uv for the `light` extra (`AI_DETECT_EXTRAS` still adds extras).
- Compare (`ai-detect --compare`, MCP `compare_texts`, the dashboard): `verdicts` now holds each side's assessment label ("Likely AI", "Uncertain", "Likely human") in place of the 1.0.0 words read from the raw score, and the result gains `calibrated_document_pct`, `delta_calibrated_document_pct`, `operating_point_flagged` and `raw_scale`.
- History and batch rows gain `calibrated_document_pct` and `raw_scale`; the batch CSV gains the same two columns.
- The command line prints an `Assessment:` line (label, calibrated document score, confidence) and marks the single-model sentence mean and document score as raw.
- Python 3.11 or later is required (current torch, transformers and onnxruntime need it).
- `get_model_status` and `list_models` return more fields. `status` keeps the old words (`ready`, `downloading`, `absent`) and adds `failed`; the new `state` field says `not_downloaded` for absent.
- A detect call made while the model is still downloading returns `status: "downloading"` at once instead of waiting.
- The docs no longer call desklib first on RAID. It was when submitted in February 2025; it was 42nd of 61 on 24 Nov 2026.

### Removed
- `scripts/strip_html.py` (HTML input is now built in).

## [1.0.0] - 2026-08

First release: per-sentence detection with desklib and a small ONNX model, pattern diagnostics, CLI and MCP server.
