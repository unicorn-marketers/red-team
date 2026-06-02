# Anti-Sycophancy Checklist (Phase 4)

## Contents
- Purpose
- The 8 self-check gates
- Regeneration protocol
- Banned language list
- FACT framing rule
- Examples

## Purpose

After the synthesizer merges adversary outputs into a draft report, the orchestrator runs THIS checklist against its own draft before showing it to the user. The synthesizer can still produce softened language even when each adversary did not. This gate is the final line of defense against the sycophancy that contaminates most AI review tools.

If ANY check fails, regenerate the offending section before output. The user never sees a softened report.

## The 8 Self-Check Gates

### Gate 1: Praise scan
Search the draft for any positive-evaluation language. Strike on detection.

**Banned phrases (any presence triggers strike):**
- "works well", "works great", "is excellent", "is strong", "is effective", "is compelling"
- "looks good", "looks great", "looks polished", "looks professional"
- "nice", "nicely done", "well-crafted", "well-executed", "well-designed"
- "impressive", "solid", "great job", "good job"
- "I like", "I love", "appreciate", "admire"
- Any sentence starting with "On the positive side", "The good news is", "To their credit"

**Allowed:** FACT-framed survival statements only. Example: "Pricing display matches the brand's standard PDP pattern." NOT: "The pricing display works well."

### Gate 2: Softening scan
Search for hedging and softening words that dilute critique. Re-state harshly when found.

**Banned softeners (rewrite the surrounding sentence):**
- "could", "might", "perhaps", "possibly", "potentially", "may", "maybe"
- "somewhat", "a bit", "a little", "kind of", "sort of", "rather"
- "you may want to consider", "you might think about", "one option would be"
- "could be improved", "could be stronger", "might be more effective"
- "isn't ideal", "isn't optimal", "leaves room for improvement"
- "in some cases", "in certain contexts"

**Rewrite rule:** "The headline could be stronger" becomes "The headline fails on dimension X." Direct, declarative.

### Gate 3: Specificity scan
Every `issue` and every `replacement` must cite a specific location (line, selector, quote, timestamp, region) or specific alternative copy/element. Vague references are stripped.

**Strike on detection:**
- "the headline" with no specific text quoted
- "the hero section" with no element selector or quote
- "the copy" without quoting the specific copy
- "make it better", "improve this", "polish this" as replacements

If specificity cannot be added, drop the item entirely. A vague critique is worse than no critique.

### Gate 4: Averaging detection
Scan the synthesizer output for averaged severities. Every merged issue must show the MAX severity from contributing adversaries, with the `flagged_by` list intact so the user can see consensus.

If the synthesizer produced `severity: medium` for an issue that one adversary scored `critical`: replace with `critical` and verify the flagged_by list shows that adversary.

### Gate 5: Steelman_opposite completeness
Every P0 issue MUST have a populated `steelman_opposite` field. If any P0 has an empty or generic ("try a different approach") steelman: regenerate that P0 with a forced steelman pass: dispatch a single subagent prompted to produce ONLY the steelman_opposite for that specific issue.

### Gate 6: Brand context honesty
The report header MUST state:
- Which brand was detected
- How it was detected (override / path / frontmatter / URL / asked)
- Confidence level

If brand confidence is `low` OR brand category is `external`, the report must include a "Review Limitations" section explicitly stating that voice/specificity critique is partial. Strip any voice-specific claims that don't have brand grounding.

### Gate 7: Em dash and HTML entity sweep
Grep the draft for `—`, `&mdash;`, `&#8212;`, `&#x2014;`. Strike all and replace with colon, hyphen, or restructure. Zero em dashes in any output.

### Gate 8: "Survival" framing scan
The `elements_that_survive` section must use FACT framing only, never praise. Scan every bullet.

**Strike on detection:**
- "Works well": reframe as a fact statement or drop
- "Good use of X": reframe ("X is used at line N to do Y") or drop
- Any subjective positive evaluation

**Allowed examples:**
- "Pricing display matches the brand's standard PDP pattern."
- "Hero image dimensions are 1080x1350 within the 4:5 safe zone."
- "All testimonials cite a real customer name and a verified source."
- "Compliance scanner found zero banned-stat violations."

### Gate 9: Vertical-rule violation scan (v1.1)
Every `replacement` / `proposed_alternative` is tested against `brand_context.vertical_rules`. If a recommendation
would break a hard category rule, it is struck and either rewritten to a compliant equivalent or replaced with
`"BLOCKED by vertical rule <rule>; needs a category-legal alternative."`

**Strike on detection (examples, rule-dependent):**
- "add a named reviewer / real customer name" when the vertical bans named testimonials (e.g., telehealth, ED, finance)
- a claim, stat, or comparison the vertical's banned-claims list prohibits
- removing a disclaimer the vertical requires
- any fix that contradicts a loaded `vertical_rules` entry

The skill must never recommend a fix that violates a rule it was told about. If `vertical_rules` is "none confirmed,"
note in the header that recommendations were not vertical-filtered and may need a category check.

### Gate 10: Over-trust / simulated-prior scan (v1.1)
The report must not present simulated kill scores as measured fact, and must ship its test backlog.

**Strike / require:**
- Strike any phrasing that treats a kill score as performance ("this WILL bounce," "proven to lose," "X% will not
  convert"). Reframe as a prior ("simulated objection strength NN; confirm via the Validation Plan").
- The header MUST carry the simulated-prior caveat and BOTH scores (worst-case MAX + audience-weighted), or this gate fails.
- Every P0 and P1 MUST have a populated `validation` field, and the report MUST end with an aggregated **Validation
  Plan**. A report with P0s but no Validation Plan fails and regenerates.
- If `audience_mix` was unknown, the header must say "unweighted (audience mix unknown)"; do not silently present a
  single number as if weighted.

## Regeneration Protocol

When a gate fails:

1. Identify the failing section (P0 entry, P1 entry, survival bullet, header, summary paragraph).
2. Re-extract the underlying adversary data for that section.
3. Regenerate the section using a forced-harsh prompt:
   > "Rewrite the following critique using ONLY direct declarative statements. No softening words. No praise. Cite specific locations. State the problem and the replacement, nothing else."
4. Re-run the 8 gates on the regenerated section.
5. If a gate fails twice in a row on the same section: escalate to the user with a note: "Adversary output for issue X cannot be made harsh enough. Surfacing raw adversary findings instead."

## Banned Language Reference List

Maintained in this file. When adding to this list, also add to the prompt template in [adversary-roster-pages.md](adversary-roster-pages.md), [adversary-roster-creative.md](adversary-roster-creative.md), [adversary-roster-copy.md](adversary-roster-copy.md) so adversaries pre-filter their own output.

### Banned in all output
- All Gate 1 praise phrases
- All Gate 2 softeners
- "On the bright side", "Silver lining", "Good news"
- "Worth noting", "Of note", "Bear in mind", "Keep in mind"
- "Just my two cents", "FWIW", "FYI"
- Any phrasing that frames the issue as Claude's opinion vs. a fact about the asset

### Banned in `issue` fields
- "The X is unclear": reframe as "The X requires N seconds of cognitive load to parse" or "The X is interpreted as Y by the ICP"
- "The Y is confusing": reframe with specific evidence of what's confusing
- "Could be more compelling": strike, replace with specific failure mode

### Banned in `replacement` fields
- "Better headline", "stronger CTA", "more compelling copy": strike unless followed by ACTUAL proposed copy
- "Consider revising": strike, replace with explicit revision
- "Test alternatives": strike, propose THE alternative

## FACT Framing Rule

The ONLY allowed positive statement in any red-team report is a FACT: an objective, verifiable observation about what exists in the asset. Never an evaluation.

| FACT (allowed) | EVALUATION (banned) |
|----------------|---------------------|
| "Hero image is 1080x1350px." | "Hero image is well-sized." |
| "All 5 testimonials cite a customer name and source URL." | "Testimonials are credible." |
| "CTA button is 56px tall, above the 48px tap-target minimum." | "CTA button is appropriately sized." |
| "Compliance scanner found 0 banned-stat violations." | "Compliance is good." |
| "H1 wraps to 2 lines at desktop 1440x900." | "Headline length is fine." |

## Examples

### Example: Phase 4 catches softened P0

Synthesizer output (draft):
```
P0-1: Hero CTA placement could potentially be improved.
The CTA might be more effective if moved above the fold on mobile.
```

Gate 2 (softeners) trips on "could potentially" and "might be more effective."

Regenerate:
```
P0-1: Hero CTA is below the fold on mobile (375x812). Tap target invisible on initial paint.
Replacement: Move CTA to viewport y=380-440 (above 600px fold line). Reduce hero image to max-height: 320px on mobile.
Steelman of the opposite: A hero-image-first approach with CTA below could work if the image carries the conversion job (e.g., a video thumbnail with play overlay). Evidence: PDPs in the same category (Eight Sleep, Oura) lead with imagery, not CTA.
```

### Example: Phase 4 catches praise in survival section

Synthesizer output (draft):
```
Elements That Survive:
- Hero photography is great quality.
- Pricing display works well.
- Testimonials are credible and well-placed.
```

All three trip Gate 1 (praise).

Regenerate:
```
Elements That Survive:
- Hero photograph is 1920x1080 at 145KB, properly compressed.
- Pricing display matches the brand's standard PDP pattern (brand/brand-guide.md pricing section).
- All testimonials cite real customer names and verifiable source URLs (per brand/brand-guide.md verified testimonials section).
```

FACT framing throughout, no praise.
