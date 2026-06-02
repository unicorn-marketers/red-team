# Ground-Truth Extraction (Phase 0.5, creative + prompt domains)

## Contents
- Purpose
- When it runs
- What it extracts
- How to run it (OCR + Vision)
- The ground_truth object
- How adversaries use it
- Failure modes

## Purpose

Adversary subagents read an image and reason about it. Vision models misread: they invent overlay
copy that is not there, mistake a 58-year-old man for a young woman, miscount people, or hallucinate a
badge. Every such misread becomes a fail_point grounded in nothing, which wastes the user's time and
erodes trust in the whole report.

Ground-truth extraction removes the guesswork. Before any creative/prompt adversary dispatches, the
orchestrator extracts the VERIFIED facts of the image (exact overlay text + a structured visual
description) and passes them into every adversary prompt. Adversaries must reason FROM the verified
facts, not from their own raw perception. A finding that contradicts the ground truth is invalid.

## When It Runs

- **creative domain (image):** ALWAYS. This is the highest-misread domain.
- **prompt domain:** when ref-images are attached.
- **page domain:** not required (text is in the DOM); skip.
- **copy domain:** not applicable.

If extraction tooling is unavailable, run anyway with a degraded note (see Failure Modes); never skip
silently.

## What It Extracts

```yaml
ground_truth:
  overlay_text:            # every word actually rendered on the image, verbatim, top-to-bottom
    - "she noticed before I said anything."
    - "Start your 5-minute visit"
    - "<the full fine-print disclaimer, verbatim>"
  people:                  # for each visible person
    - approx_age_band: "50-60"
      apparent_gender: "male"
      dress: "blazer, clothed"
      setting: "domestic interior"
    # count = len(people); state "0 people" explicitly if none
  product_present: true | false
  product_description: "teal sublingual troche, bottom-right"
  layout_regions:         # what sits where
    top_left: "monogram logo"
    top_right: "kicker text"
    center: "headline + product"
    bottom: "CTA button + disclaimer"
  dominant_colors: ["#16140c ink", "#f19a37 orange"]
  format_guess: "review card | comment overlay | testimonial | stat hero | comparison | ..."
  notes: "anything ambiguous the OCR/vision could not resolve"
```

## How To Run It (two independent passes, then reconcile)

Run BOTH and reconcile (text from OCR is authoritative for copy; vision is authoritative for scene):

1. **OCR pass (authoritative for overlay text).** Use whatever is available, in order of preference:
   - macOS Vision framework (Live Text) via a tiny Swift/Shortcuts call, or `ocrmac`, or
   - `tesseract <image> -` (cross-platform), or
   - a vision model's text-extraction mode.
   OCR is authoritative for the EXACT overlay words and the fine-print disclaimer, because vision
   models paraphrase text.

2. **Vision pass (authoritative for the scene).**
   - **PRIMARY: the orchestrator's own multimodal vision.** The orchestrator reads the image directly and fills the
     scene fields. No external key, always available, and it is what establishes ground truth. (Most reliable pass:
     external image keys get deprecated; the running model can always look at the image.)
   - **SUPPLEMENT (optional): an external vision model** (Gemini / GPT-4o) via the helper, only if a working key is
     available. A second opinion, not the source of truth. External keys are flaky: a model can return
     `404 "no longer available"` overnight; the helper degrades gracefully and the orchestrator's own read stands.
   - Structured prompt for either: "Return JSON: people[{approx_age_band, apparent_gender, dress, setting}],
     product_present, product_description, layout_regions, dominant_colors, format_guess. Do not read or paraphrase
     overlay text (OCR handles that). Count people exactly; if zero, say 0."
   - **Not optional even with no tooling:** the orchestrator MUST look at the image and record the scene before
     dispatch. The misread that motivated this reference (a 58-year-old man, or a woman on a man's testimonial,
     mis-seen by a downstream subagent) is prevented by establishing the verified scene ONCE and passing it down.

3. **Reconcile** into the single `ground_truth` object above. If OCR and vision disagree on people
   count or text, prefer OCR for text, vision for scene, and record the disagreement in `notes`.

A reference helper is provided at [scripts/extract_ground_truth.py](../scripts/extract_ground_truth.py)
(Gemini Vision + tesseract fallback). It is OPTIONAL and best-effort; the skill works without it (see
Failure Modes), but findings are weaker.

## How Adversaries Use It

Every creative/prompt adversary prompt gains this block, immediately above the asset:

```
GROUND TRUTH (verified by OCR + vision; reason FROM these facts, not your own perception):
{ground_truth}

RULE: If your reaction contradicts the ground truth (e.g., you "see" a young woman but ground truth
says one man aged 50-60), the ground truth wins. Do not raise a fail_point that contradicts it.
```

This converts subjective misreads into disallowed findings. The Recognition adversary now argues about
a VERIFIED 50-60 male, not an imagined one. The Promise auditor quotes the VERIFIED overlay text.

## Failure Modes

1. **No OCR and no external vision key.** The orchestrator's own vision still runs the SCENE pass (it is always
   available), so people/age/product are still established; only the exact-text OCR is degraded. Stamp the header:
   "Overlay text is model-perceived (no OCR); scene established by orchestrator vision." Downgrade only the
   text-quote fail_points (Promise/compliance), not the scene/recognition findings. Never skip the scene pass.
2. **OCR returns garbled text.** Keep the vision scene description, mark `overlay_text` as
   "low-confidence" so the Promise/compliance adversaries flag rather than assert.
3. **Ground truth contradicts a brand fact** (e.g., wrong product color): that is itself a finding,
   route to the Tier C safety net (fabricated/wrong product), not a perception note.
