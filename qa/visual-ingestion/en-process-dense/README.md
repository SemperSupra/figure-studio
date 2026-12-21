# Dense English process real-world PP-detector holdout (candidate only)

2026-12-21; independent Figure #22 experiment. Wikimedia Engineering Process Flow by ThoughtWorks, CC BY-SA 3.0 Unported. [Pinned source](https://commons.wikimedia.org/w/index.php?title=File:Wikimedia_Engineering_Process_Flow.svg&oldid=902042232); SVG SHA1 verified against original Commons history. Local PNG and SVG SHA256 are pinned. No source pixels, source text, recognizer transcripts, derivative SVGs, private crops, or model weights committed. Aggregate receipt includes only counts and hashes. Use existing Foundry-acquired and verified cache, no origin fetch. A prior Tesseract-only intake ran on these pixels; not a novel-source holdout.

## Replay in existing private workspace

```sh
ppdet-offline-20261221/venv/bin/python -B qa/visual-ingestion/en-process-dense/detect.py . /private/run
pprec-offline-20261221/venv/bin/python -B qa/visual-ingestion/en-process-dense/recognize.py . /private/run
python -B qa/visual-ingestion/en-process-dense/score.py . /private/run
python -B qa/visual-ingestion/en-process-dense/editable.py /private/run
pprec-offline-20261221/venv/bin/python -B -m unittest discover -s qa/visual-ingestion/en-process-dense -p test_dense.py
```

Prerequisites: existing local cached `maf-ppocr-intake` Foundry artifacts; `ppdet-offline-20261221/ppdet.py` and `pprec-offline-20261221/recognizer.py` exact dependencies as hashed in actual receipts; respective ORT/CV2/Pillow environments; source files `multilingual-intake/en-engprocess.{png,svg}`; Inkscape. The local model/input dependencies are deliberately not packaged in this candidate patch. Raw evaluation evidence is source-derivative and must remain private.

## Measured result (one image, two deterministic replays)

| Method | Whole image | Bounded overlapping tiles |
|---|---:|---:|
| Detector calls / retained regions | 1 / 66 | 8 / 336 |
| Exact source-pixel crop replay MAE | 0 | 0 |
| Approximate native leaf-tspan localization | 165/398 | 398/398 |
| Exact normalized EN leaf span | 5/398 | 287/398 |
| Strict dual-model REVIEW exact leaf span | 2/398 | 285/398 |
| Exact joined EN whole native text node | 1/118 | 77/118 |
| Exact joined dual-model REVIEW native text node | 1/118 | 75/118 |
| Candidate REVIEW / HOLD | 2 / 64 | 331 / 5 |

Leaf tspans are typographic fragments, not independent semantic labels. Bounding boxes are approximate, from post-inference Inkscape query with source-point scaling; possible font mismatch. Full and tiled use the same exact detector and recognition cache; preprocessing only changes. Centroid ownership disjoint, last overlap wider; seam-touch held; not a universal dedupe guarantee. Native oracle used only after detector + recognizer outputs frozen. 18 detector and 1,608 recognizer forwards total, 6 local unit tests. Independent replay exact detection geometry/crops, OCR outputs, oracle scores and generated SVG bytes after excluding elapsed times and dependent raw receipt hashes. Python socket guard recorded zero attempted calls in recognition; no model retrieval, network-origin inference or paid compute. Source-independently constructed editable text candidates contain no image/path and no topology; not a semantic/whole-figure reconstruction nor release qualification. No production acceptance or main changes. Strong improvement for tiny dense labels merits more independently sampled real-world whole-figure holds, source-native truth, seam stress and human review.
