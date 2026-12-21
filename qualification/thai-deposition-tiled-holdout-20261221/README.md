# Thai deposition PP-detector holdout (2026-12-21)

Candidate comparison on full source raster, not a promotion or independent release benchmark. The source was previously used for Tesseract development but never for PP detector evaluation. The independent, manually approximated AI-visual reference existed before actual PP inference: 17 approximate labeled boxes, 14 marked certain, three excluded from literal scoring. Not human gold. Local input SHA-256 binds to the prior intake; the upstream image binary was not reacquired.

Source: [Main depositional environments th](https://commons.wikimedia.org/w/index.php?title=File:Main_depositional_environments_th.svg&oldid=1131020059), PePeEfe and EZBELLA, 14 June 2018, CC BY-SA 3.0; local 1230×777 raster and outlined SVG SHA-256 in aggregate receipt. No source pixels, model weights, candidate transcriptions, derivative images or raw receipts distributed in this branch.

Method: exact Foundry PP detector and TH/EN recognizer pinned in aggregate receipt, offline CPU using existing hydration and pinned local environments. Full view compared with full plus four fixed overlapping tiles; reject internal-edge clipped proposals, merge via deterministic containment/IoU. Source-bound crop hashes verified before recognition; upright horizontal or both 90°/270° for tall crops, dual recognizers; only review candidates, no autoapproval. The scorer loads the prior oracle after inference, uses greedy one-to-one approximate IoU ≥ .30, NFC-stripped literal equality and codepoint edit distance (missed labels penalized), no claim of human annotation. Candidate roles, leader endpoint associations, and geological topology abstained. Unmatched proposals are not necessarily false positives; gold is not exhaustive.

Two complete unmodified actual runs, 5 detector and 72 recognizer CPU calls each. Full page: 16 proposals, 12/14 certain localized, 7/14 exact, 34/166 edits. Tiled: 19 proposals, 14/14 localized, 10/14 exact, 6/166 edits. Every proposal REVIEW only. Exact non-timing detector, recognizer, score receipts and crop hashes agree across runs. 3 uncertain reference labels excluded from literal metric, no independent human review, no end-to-end whole-figure reconstruction claim. Recognition guard observed zero Python socket/DNS attempts; no claim of OS-wide traffic capture.

Replay from governed prior-intake workspace, using existing offline pinned runtimes and no origin fetching:
```sh
ROOT=/path/to/governed/workspace
HERE=/path/to/this/directory
OUT=/new/private/output/path
"$ROOT/ppdet-offline-20261221/venv/bin/python" "$HERE/infer.py" detect "$ROOT" "$OUT"
"$ROOT/pprec-offline-20261221/venv/bin/python" "$HERE/infer.py" recognize "$ROOT" "$OUT"
"$ROOT/ppdet-offline-20261221/venv/bin/python" "$HERE/score.py" "$ROOT" "$OUT"
(cd "$HERE" && "$ROOT/ppdet-offline-20261221/venv/bin/python" -m unittest -v test_controls)
```

Source/oracle text and model files remain in their governed local intake boundaries. New broader held-out multilingual sources and human expert annotation are required before approving semantic whole-figure reconstruction; no threshold inferred from this single development chart.
