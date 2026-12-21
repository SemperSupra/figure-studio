# Japanese crop OCR donor experiment (REVIEW)

This synthetic CPU experiment evaluates the published original manga-ocr-base
VisionEncoderDecoderModel without redistributing weights or donor corpus
images. The model card declares Apache-2.0, as does the upstream code.
Model source: https://huggingface.co/kha-white/manga-ocr-base/commit/aa6573bd10b0d446cbf622e29c3e084914df9741
Code donor: https://github.com/kha-white/manga-ocr/blob/master/manga_ocr/ocr.py
(consulted code blob 6bc4d7d4eebf46a80f64774dfceff502cdd01b6e).

The fixture script sits inline in the exact workflow 1d23a36f68895de31991ae6f2de8e42b9e825344.
Public run 50701884864, job 156452424697, first attempt succeeded.
No model-hosted API or GPU, private input, third-party corpus image, or paid
resource was used. The pinned original weight digest matches the publisher's
SHA256; weights-only deserialization was forced, no custom model code.
Output evidence is a bounded excerpt of actual public job log.

Run independently with Python 3 standard library:

    python verify.py native-receipt.log

The verifier checks canonical receipt and subject fingerprints, literal
expected strings, edit distance, input set, runtime, and 10 mutation controls.
It does not load/re-execute model weights and does not provide pixel-level
audit of runner images. It reports 4/4 exact Japanese text crops, zero of
18 concatenated character errors; baseline Tesseract 3/4 normalized exact,
4/18 char errors (outlined bubble missed). Donor prediction on an empty
image was "そういえば、", on line-only image "、、、". Baseline also
hallucinated on line-only image. The multiline donor string concatenates
line content; it is not line-break or exact source layout fidelity.

REVIEW only. Donor recognition must require independent text presence and
script gating; no automatic deletion/placement or semantic assertions.
Compare on rights-cleared authentic Japanese regions, rotated/complex text
and more difficult negative controls before broader acceptance. No
English/German/Thai support, whole-figure reconstruction, native editability
or production qualification follows from this small crop experiment.
