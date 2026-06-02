# Brand Context Loader (Phase 0)

## Contents
- Purpose
- Detection rules (path-based, frontmatter-based, URL-based)
- Brand profile lookup table
- Override behavior
- Output: the brand context object
- Failure modes

## Purpose

Before any adversary dispatches, identify which brand the asset belongs to and load THAT brand's voice guide, VOC, verified-claims library, and banned-stats list. The voice and fabrication adversaries are USELESS without this. Critiquing a client asset against the wrong brand's voice produces wrong fixes that would make the asset worse.

## Detection Rules (in order)

### Rule 1: `--brand <slug>` override
If the user passed `--brand <slug>` on invocation, use that slug. Skip auto-detection entirely. Validate the slug resolves to a profile in `brand/{slug}.md` OR matches a reserved slug (`external`). If invalid, error out and ask the user for a valid slug.

### Rule 2: Path pattern matching
Walk the asset path (absolute) and match against these patterns in order:

| Path contains | Brand slug | Brand context |
|---------------|------------|---------------|
| `brand/<client>.md` (asset frontmatter `client:`) | `<client>` | Client brand |
| `<project-root>/<client>/...` | `<client>` (extracted) | Client brand |
| External URL with no brand profile match | `external` | External / unknown |

### Rule 3: Frontmatter / inline metadata
If the asset is HTML/MD/text and has frontmatter or an HTML `<meta name="client" content="...">`, use that. Trust frontmatter over path detection (an asset can be moved; frontmatter intent is durable).

### Rule 4: URL hostname matching
For URL targets, fetch the page once via Firecrawl/WebFetch to read the `<title>`, hero text, and footer. If any of:
- Footer copyright matches a client name in `brand/`
- Page hostname is a known client domain

Use that. Otherwise: external/unknown.

### Rule 5: Ambiguous: ASK
If none of the rules above resolve to a brand with 80% or higher confidence, ASK the user:
> "I couldn't auto-detect the brand for this asset. Which brand is this for? Options: `external`, or any client slug from `brand/`. Or pass `--brand <slug>` on the invocation."

Never guess. A wrong brand context produces wrong fixes.

## Brand Profile Lookup Table

Once a brand slug is resolved, load these files. If a file in the "must load" column doesn't exist, that's a P0 blocker, surface to the user immediately.

### Brand: `your-brand` (Your Primary Brand)
**Must load:**
- `brand/voice-dna.md` (brand voice guide)
- `brand/brand-guide.md` (positioning, ICP, banned stats)

**Should load (if present):**
- `brand/buyer-personas.md`
- `brand/objections.md`
- `brand/value-props.md`
- `brand/case-studies.md`
- `brand/testimonials.md`
- `brand/hooks-by-awareness.md`
- `brand/competitors.md`

### Brand: `<client-slug>` (any client in `brand/`)
**Must load:**
- `brand/<client>.md` (client profile, ICP, voice, verified data, banned claims)

**Should load if present:**
- `brand/<client>-voc.md` (voice-of-customer captures)
- `brand/<client>-voice.md` (extracted voice signature)
- Any vertical-specific compliance file (e.g., supplement compliance for health brands, check `brand/compliance/` if present)

**Should NOT load:**
- Voice DNA files scoped to a different brand (critiquing a client asset against the wrong voice produces wrong fixes)
- Banned-stats lists scoped to a different brand

If `brand/<client>.md` doesn't exist, FAIL FAST. Tell the user: "No client profile found for `<client>`. Red-team requires the profile to load brand voice, ICP, and verified-claims library. Create the profile from `brand/brand-guide.example.md` first."

### Brand: `external`
**Must load:**
- Generic DR voice principles (see [adversary-roster-copy.md](adversary-roster-copy.md) section "External brand fallback")

**Should NOT load:**
- Any client-specific files

**Important:** External brands get the most generic critique. The voice adversary cannot critique drift from a voice signature it has no reference for. Flag this as a P2 limitation in the Phase 4 report so the user knows the critique is partial. Offer to load a specific brand profile if the user provides one.

## Output: The Brand Context Object

After Phase 0 resolves, produce this object and pass it into every adversary subagent prompt:

```yaml
brand_context:
  slug: <resolved-slug>
  display_name: <human-readable name from profile or "External Brand">
  category: client | external
  voice_guide_paths:
    - <path-1>
    - <path-2>
  voc_paths:
    - <path-or-empty>
  verified_data_paths:
    - <path-1>
    - <path-2>
  banned_claims_paths:
    - <path-or-empty>
  icp_summary: <2-3 sentence ICP description from profile, or "unknown" for external>
  confidence: <high | medium | low>
  detection_method: <override | path | frontmatter | url | asked>
  # --- v1.1 additions (see "v1.1: Audience, Vertical, Data" below) ---
  audience_mix: <map of persona-slug -> estimated % of profitable traffic, or "unknown">
  vertical_rules: <list of HARD vertical constraints, or "asked/none">
  compliance_paths: <list of paths to the brand's real compliance / banned-claims / verified-claims docs, or empty>
  perf_data: <optional real metrics (CPA, CVR, CTR by angle) for kill-score calibration, or "none">
```

## v1.1: Audience, Vertical, Data (load in Phase 0, before dispatch)

Three loads were added to close known leakage. All are best-effort: if a source is absent, fall back as noted, never block.

### 1. `audience_mix` (fixes equal-weight persona shouting)
The red-team's personas otherwise vote with equal weight, so a niche objection (a comparison-shopper) scores as
loud as the dominant buyer. Load the audience composition from the offer's Phase-1 research / breakdown (the same
research that produced the personas): a map of `persona-slug -> % of profitable traffic`.
- Look in: `brand/<client>.md` (an `audience_mix:` / `traffic_share:` field), the offer's research/breakdown doc,
  or a `brand/<client>-research.md`.
- If absent: ASK the user once ("What's the rough % split of profitable traffic across your personas?"), or fall
  back to equal weights and flag it in the report header as "unweighted (audience mix unknown)".
- Used by [synthesis-protocol.md](synthesis-protocol.md) to compute the audience-weighted kill score.

### 2. `vertical_rules` (fixes recommendations that violate the category)
The red-team can recommend fixes that break a regulated vertical's hard rules (e.g., "add a named reviewer" in a
telehealth vertical where named patient testimonials are not allowed). Before dispatch, load or ASK for the
vertical's HARD rules and pass them into EVERY adversary.
- Look in: the brand's compliance doc (`compliance_paths`), a `vertical_rules:` field in `brand/<client>.md`, or a
  `brand/compliance/` file.
- If none found: **ASK the user explicitly** ("Any hard vertical rules I must respect, e.g. no real names, required
  disclaimers, banned claims?") BEFORE dispatching. Do not assume there are none.
- Used by adversaries (don't propose rule-violating fixes) and by [anti-sycophancy-checklist.md](anti-sycophancy-checklist.md)
  Gate 9 (strike any recommendation that violates a loaded rule).

### 3. `compliance_paths` + `perf_data`
- `compliance_paths`: the brand's REAL compliance / banned-claims / verified-claims docs. The Tier C safety net loads
  these so its check is brand-specific, not generic. Tier C remains a PRE-FILTER, not the authority (it routes to the
  real compliance gate / human).
- `perf_data` (optional): real historical metrics (CPA, CVR, CTR by angle). If present, pass to adversaries so the
  simulated kill scores are anchored to reality ("hypothesized objection vs the offer's actual 1.9% CVR"). If absent,
  the report states kill scores are an unanchored prior.

The voice + fabrication + specificity adversaries SHALL receive this object as part of their prompt. Brand-agnostic adversaries (pattern-matcher, friction-hunter, mobile-thumb-test) receive the brand slug + display_name only, for use in the steelman_opposite field where competitive positioning matters.

## Failure Modes

1. **Brand profile missing for a client asset.** P0 blocker. Halt before Phase 1. Tell the user: create the profile first (from `brand/brand-guide.example.md`), then re-run.
2. **Detected brand is "external" but the user expected a specific client.** Detection misfired. Tell the user to pass `--brand <slug>` to override.
3. **Detected brand context contradicts the asset content.** Surface the conflict to the user and ask for clarification before dispatching adversaries.
4. **Brand has profile but no voice section.** Flag as P1 limitation. Voice adversary falls back to generic DR principles for that brand. Suggest extracting voice from the brand's live site via the brand-style-extractor pattern.
