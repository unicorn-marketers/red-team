# Output Schema

## Contents
- Purpose
- Subagent output schema (per-adversary)
- Synthesizer output schema (Phase 3 merged report)
- Final report format (Phase 4 to user)
- Field-by-field rules
- Examples

## Purpose

A standardized schema for adversary subagent outputs and the final synthesized report. Without this, synthesis breaks (every adversary returns a different shape, the orchestrator can't merge them) and the anti-sycophancy self-check has nothing to grep against. This file is the contract every subagent prompt MUST conform to.

## Subagent Output Schema (per-adversary)

Every adversary subagent returns this exact structure. JSON-shaped for predictable parsing.

```yaml
adversary:
  id: <unique-id, e.g., "page.3-second-skeptic", "creative.feed-scroll-test", "copy.brand-voice-authenticator">
  display_name: <human-readable, e.g., "3-Second Skeptic">
  domain: <page | creative | copy>
  brand_aware: <true | false>

attack_summary:
  one_line_kill: <one sentence stating the SINGLE biggest reason this fails, in the adversary's voice>
  kill_score: <integer 0-100, where 100 = certain failure, 0 = certain success>
  confidence: <high | medium | low>

fail_points:
  - id: <fp-1, fp-2, etc., unique within this adversary's output>
    severity: <critical | major | minor>
    location:
      type: <line | selector | quote | timestamp | region | element>
      value: <e.g., "index.html:42", "h1.hero-title", "headline text 'Discover the secrets'", "0:03-0:05", "above-the-fold-right-quadrant">
    issue: <one or two sentences stating what's wrong, with NO softening language>
    replacement:
      what_to_change: <specific change instruction>
      proposed_alternative: <specific new copy/element/layout, not "make it better">
      rationale: <one sentence on why this replacement converts better>
    legend_or_principle_violated: <named framework if applicable, e.g., "Schwartz awareness mismatch", "Cialdini consensus weakness", "ad-creative-standards mobile readability rule">

steelman_opposite:
  describe_opposite_approach: <2-3 sentences on the strongest case for a completely different approach (different angle, layout, hook, page type)>
  why_opposite_might_convert_better: <specific market/ICP reasoning, not "it could be different">
  what_evidence_would_settle_the_question: <one sentence on what test or signal would prove which approach wins>

elements_that_survive:
  - <list of elements the adversary cannot critique, max 5 items, NO praise language allowed>
  # Use FACT framing only. Example: "The pricing display matches the brand's standard PDP pattern."
  # NOT: "The pricing display works well."
```

## Synthesizer Output Schema (Phase 3 merged report)

After all adversary subagents complete, the synthesizer merges into a single object. This is what Phase 4 self-check operates on.

```yaml
red_team_report:
  asset:
    path_or_url: <input target>
    domain: <page | creative | copy>
    brand_context:
      slug: <brand slug>
      display_name: <human-readable>
      detection_method: <how brand was resolved>
      confidence: <high | medium | low>
    objective: <claimed primary conversion objective, from Phase 0 context brief>
    icp_summary: <2-3 sentence ICP description>

  adversaries_dispatched: <list of adversary ids that ran>
  adversaries_skipped: <list of conditional adversaries that didn't trigger + why>

  overall_kill_score: <integer 0-100, computed as the MAX kill_score across all adversaries, not the average>

  shipping_recommendation: <one of: do-not-ship | major-rebuild | high-priority-fixes-required | survivable-with-fixes | ship-survivable>

  priority_actions:
    p0:
      - merged_issue_id: <p0-1, p0-2>
        flagged_by: <list of adversary ids that raised this>
        adversary_consensus_count: <integer; 3+ is auto-P0>
        max_severity: <critical | major>
        location: <merged location info>
        issue: <merged issue description, no softening>
        replacement: <merged replacement instruction>
        steelman_opposite: <strongest opposite case>
        legend_or_principle: <named>
    p1:
      - (same shape as p0)
    p2:
      - (same shape as p0)

  elements_that_survive:
    - <list of elements that no adversary flagged, max 8 items, FACT framing only>

  notes:
    - <strategic notes from the synthesizer, e.g., "All 5 adversaries independently flagged the hero CTA stacking. This is structural, not a polish issue.">
    - <Limitations of the review, e.g., "External brand context, voice critique is generic DR principles, not brand-specific.">
```

## Final Report Format (Phase 4 to user)

After anti-sycophancy self-check passes, render to Markdown. Structure:

```markdown
# Red-Team Report: <asset name>

**Domain:** <page | creative | copy>
**Brand:** <display_name> (`<slug>`), detected via <method>
**Objective:** <primary conversion objective>
**ICP:** <ICP summary>

## Kill Score: <NN>/100

**Shipping recommendation:** <do-not-ship | major-rebuild | high-priority-fixes-required | survivable-with-fixes | ship-survivable>

<One-paragraph synthesis of the top adversary verdicts. NO praise. State the dominant failure pattern across adversaries.>

## P0: Fix Before Ship

### P0-1: <one-line issue>
**Flagged by:** <list of adversaries>
**Location:** <specific line/selector/quote>
**Why it fails:** <one or two harsh sentences>
**Replacement:** <specific change>
**Steelman of the opposite:** <strongest opposite case>
**Principle:** <named legend or framework>

(Repeat per P0 issue)

## P1: High Priority

(Same structure as P0)

## P2: Polish / Optional

(Same structure)

## Elements That Survive

<Bulleted list, FACT framing only. Max 8 items.>

## Adversary Breakdown

<Per-adversary one-paragraph summary with kill_score and one-line verdict.>

## Review Limitations

<List any limitations: external brand means generic voice critique, no rendered DOM, etc.>

## Next Step

<One sentence telling the user what to do: "Apply P0-1, P0-2, P0-3 and re-run, OR pass --auto-apply to iterate without per-fix approval, OR pass --critic-only to skip iteration.">
```

## Field-by-Field Rules

### `kill_score`
- Integer 0-100. NOT a float, NOT a range, NOT a letter grade.
- Computed from the adversary's own rubric (defined in the roster file).
- 90+ = near-certain failure in market
- 70-89 = high failure risk
- 50-69 = mixed signals, fix the P0s before shipping
- 30-49 = survivable but optimizable
- Below 30 = ship-survivable on this adversary's dimension

### `issue` (in fail_points)
- 1-2 sentences max.
- NO softening words: "could", "might", "perhaps", "somewhat", "a bit", "kind of", "you may want to consider".
- Direct, declarative statements: "This headline is XX characters which wraps to 7 lines on mobile."
- Phase 4 self-check strikes any softening word.

### `replacement`
- MANDATORY. Cannot be blank, cannot be "improve this", cannot be vague.
- `proposed_alternative` must be specific copy/element/layout, not a category ("better hook"). Example: replace "Discover the secrets" with "Stop calling your old agency in 2026."
- `rationale` is one sentence on why the replacement converts better. NOT "it's punchier", but "it speaks directly to the ICP's stated frustration in the brand profile persona section."

### `steelman_opposite`
- MANDATORY for P0 issues.
- Describes a DIFFERENT approach, different angle, layout, hook, page type, not a polish of the existing approach.
- Must include `what_evidence_would_settle_the_question` so the user can decide if it's worth A/B-testing.

### `elements_that_survive`
- FACT FRAMING ONLY. Never praise.
- "Pricing display matches brand PDP pattern." (allowed)
- "Pricing display works well." (banned)
- "Hero image dimensions are 1080x1350 within the 4:5 safe zone." (allowed)
- "Hero image is great quality." (banned)

If a subagent submits praise language here, the self-check strikes it and regenerates.

## Examples

### Example fail_point (good)
```yaml
- id: fp-1
  severity: critical
  location:
    type: line
    value: index.html:14
  issue: The H1 uses "unlock" which triggers AI-generated copy detection in 80%+ of DR-sophisticated readers. The banned phrase signals a templated, non-specific approach to the Burned-by-Competitor persona who is already reading defensively.
  replacement:
    what_to_change: Replace H1 entirely
    proposed_alternative: "The reason your last 3 agencies underperformed isn't your offer."
    rationale: Direct callout of the prospect's specific pain (agency underperformance), which is the dominant pain point in the brand profile's ICP section.
  legend_or_principle_violated: Schwartz awareness mismatch (copy at unaware level for a solution-aware ICP)
```

### Example fail_point (bad: would be rejected by self-check)
```yaml
- id: fp-1
  severity: minor
  location:
    type: general
    value: hero section
  issue: The headline could probably be punchier.
  replacement:
    what_to_change: Make the headline better
    proposed_alternative: A more compelling headline
    rationale: It would convert better.
```
Reasons rejected: vague location, "could probably be" softening, vague replacement, vague rationale, no named principle.

## v1.1 Schema Additions

### `kill_score` is a SIMULATED PRIOR, not measured performance
Rename in all human-facing output to "simulated objection strength (0-100)" and never present it as measured CVR.
The report header MUST carry this caveat verbatim:
> "Kill scores are simulated buyer priors, not measured performance. Treat findings as a ranked hypothesis set;
> confirm with the Validation Plan before acting on anything you cannot also reason your way to."

### `what_evidence_would_settle_the_question` is now MANDATORY on every P0 and P1
Previously only required inside `steelman_opposite`. Now every P0/P1 fail_point also carries a top-level
`validation` field so it can be aggregated:
```yaml
validation:
  metric: <the single metric that confirms/refutes this, e.g., "click-to-quiz-start rate by CTA variant">
  test: <the concrete A/B or read, e.g., "split current vs fixed CTA on the 45-64 segment">
  segment: <which persona/CTA/audience slice to read it on>
```

### Synthesizer report gains three fields
```yaml
red_team_report:
  # ... existing fields ...
  overall_kill_score: <MAX, worst-case any buyer>
  audience_weighted_kill_score: <Sigma(persona_kill x audience_share), or "unweighted: audience mix unknown">
  audience_mix_used: <the map applied, or "equal weights (unknown)">
  vertical_rules_applied: <list of hard rules loaded/asked, or "none confirmed">
  ground_truth_status: <"extracted (ocr+vision)" | "partial" | "unavailable: image findings model-perceived">
  validation_plan:           # aggregated from every P0/P1 .validation
    - issue_ref: <p0-1>
      metric: <...>
      test: <...>
      segment: <...>
  notes:
    - <existing strategic notes>
    - <data-calibration note if perf_data was loaded: where findings agree/conflict with real metrics>
```

### Final report ends with a "Validation Plan" + "How to read this report" header
- Header states: detected brand + how; both kill scores (worst-case + audience-weighted); ground-truth status;
  the simulated-prior caveat.
- The report's last section is the Validation Plan (the test backlog). A report with P0s but no Validation Plan
  fails Phase 4 Gate 10 and regenerates.
