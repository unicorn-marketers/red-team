# Changelog

## v1.1 (proposed via PR): close five leakage points found in production use

All changes are **additive** (new Phase-0 loads, new gates, new report fields, one new reference + optional helper
script). No existing behavior is removed; runs without the new inputs degrade gracefully and say so in the header.

These came out of red-teaming a large paid-social creative set in a regulated (telehealth/ED) vertical, where the v1.0
skill was excellent but leaked in five specific ways:

1. **Audience weighting.** Personas voted with equal weight, so a niche objection (a comparison-shopper) scored as loud
   as the dominant buyer and inflated the headline kill score. Phase 0 now loads an `audience_mix` (% of profitable
   traffic per persona) and the synthesizer reports BOTH `overall_kill_score` (worst-case MAX, unchanged) and
   `audience_weighted_kill_score`. P0 gating now treats a high-kill finding from a `<10%`-share persona as P1, and the
   highest-share persona is always dispatched.

2. **Simulated vs measured.** Kill scores read as fact. They are now explicitly labeled a **simulated prior**, the
   header carries a caveat, every P0/P1 carries a mandatory `validation` field, and the report ends with an aggregated
   **Validation Plan** (the A/B tests + metrics that would confirm/refute each finding). An optional `perf_data` input
   anchors the simulation to real CPA/CVR when available.

3. **Vertical-rule overlap.** The skill could recommend fixes that break a vertical's hard rules (e.g., "add a named
   reviewer" where named patient testimonials are not allowed). Phase 0 now loads or **asks** for `vertical_rules`
   before dispatch, passes them to every adversary, and a synthesis filter + new Phase-4 **Gate 9** strike or rewrite
   any rule-violating recommendation.

4. **Imperfect vision.** Image adversaries misread creatives (e.g., a 58-year-old man read as a young woman). A new
   **Phase 0.5 ground-truth extraction** (OCR for exact overlay text + a vision pass for the scene) feeds verified
   facts into every creative adversary; a finding that contradicts ground truth is invalid. Includes an optional,
   portable helper (`skills/red-team/scripts/extract_ground_truth.py`, Gemini Vision + tesseract fallback).

5. **Thin Tier-C compliance.** The legal/PR floor was generic. It now loads the brand's real compliance / banned-claims
   / verified-claims docs (`compliance_paths`) so the check is brand-specific, while staying an explicit **pre-filter,
   not the authority** (it routes to the real compliance gate / human).

Plus: a "How to read this report" header (it is a weighted, vertical-filtered, vision-grounded *prior*, not proof) and
new Phase-4 **Gate 10** (strike over-trust phrasing; require the Validation Plan).

### Files changed
- `skills/red-team/SKILL.md`: Phase 0 / 0.5 loads, 5 new Critical Rules, reference table.
- `skills/red-team/references/brand-context-loader.md`: audience_mix, vertical_rules, compliance_paths, perf_data.
- `skills/red-team/references/persona-variant-taxonomy.md`: audience-share tagging on dispatch.
- `skills/red-team/references/synthesis-protocol.md`: weighted score, recommendation filter, validation plan.
- `skills/red-team/references/output-schema.md`: simulated-prior label, mandatory `validation`, new report fields.
- `skills/red-team/references/anti-sycophancy-checklist.md`: Gate 9 (vertical-rule), Gate 10 (over-trust/validation).
- `skills/red-team/references/ground-truth-extraction.md`: NEW.
- `skills/red-team/scripts/extract_ground_truth.py`: NEW (optional).

## v1.0: Initial release
Red Team skill: 3-tier adversary roster (persona-variant + conversion mechanics + legal floor), 5-phase workflow,
MAX-not-average synthesis, anti-sycophancy self-check, and the human-in-the-loop fix loop.
