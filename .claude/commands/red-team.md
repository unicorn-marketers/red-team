---
name: red-team
description: |
  Conversion-focused adversarial skill that grills landing pages, ad creative, ad copy, and image prompts from the perspective of specific in-market ICP buyers carrying real psychological priors (burned by a competitor, has a spouse-veto, comparison-shopping with 5 tabs open, hyper-skeptical researcher, etc.). Dispatches a persona-variant matrix of 4-6 hostile buyer simulations in parallel, each walking the asset top-to-bottom asking "would I convert?", alongside 3 universal conversion-mechanics auditors (Promise-Proof, Objection-Stack, Decision-Moment) and 1 narrow legal/PR safety net. Outputs every reason an ICP would NOT buy. NOT a rule-compliance skill (those live in unicorn-page-review-panel + voice-authenticator + Phase 3 visual QA). Brand-aware: auto-detects whose work it is and loads that brand's personas + voice + VOC + verified-claims library.
---

# RED TEAM

Load and follow the full skill specification at `skills/red-team/SKILL.md`.

## Quick Reference

- **What:** Conversion-focused red-team. Persona-variant matrix attacks every asset from the perspective of specific in-market buyers carrying real psychological priors.
- **Default position:** the buyer does NOT convert. The asset must give them specific structural reasons to override that default.
- **Roster (3-tier per domain):**
  - **Tier A:** 3-6 persona-variant attacks (e.g., Postponer x Burned-by-Competitor, STR Investor x Researcher). Brand-driven, selected from brand profile's persona list x the 8-variant taxonomy.
  - **Tier B:** 3 universal conversion mechanics (Promise-Proof Auditor, Objection-Stack Mapper, Decision-Moment Walkthrough).
  - **Tier C:** 1 narrow legal/PR safety net (AI face of named real person, fabricated press attribution, banned regulated claims).
- **NOT this skill's job:** design-standards banned patterns, em dashes in code, banned phrases, voice drift, sticky-bar conflicts. Those go to `/unicorn-page-review-panel`, `voice-authenticator`, and Phase 3 visual QA.
- **Modes:**
  - Default: human-in-the-loop loop, ranked fix list per round
  - `--auto-apply`: applies fixes without per-round approval (trust mode)
  - `--critic-only`: one-shot teardown, no loop
- **Threshold:** kill_score below 30 with zero P0s = ship-survivable (configurable via `--threshold`)
- **Brand-aware:** Phase 0 detects brand context and loads THAT brand's voice/VOC/claims library

## Invocation

```
/red-team <target> [--domain page|creative|copy|prompt] [--brand <slug>] [--critic-only] [--auto-apply] [--threshold N] [--max-rounds N]
```

Examples:
- `/red-team path/to/landing-page/index.html`
- `/red-team https://example.com/landing --critic-only`
- `/red-team path/to/ads/concept-3.png --domain creative`
- `/red-team content/draft-twitter-thread.md --brand my-brand`
- `/red-team` (with an image pasted into the same message): red-teams the attached creative
- `/red-team --domain copy` (with copy pasted below): red-teams the pasted text
- `/red-team --domain prompt` (with a Nano Banana / Midjourney / Flux prompt pasted below): red-teams the prompt BEFORE the image is generated (catches spec gaps, regen-cost risk, safe-zone violations, weak hooks)
- `/red-team prompts/concept-3.md --domain prompt`: red-teams an image-generation prompt saved to a file
- `/red-team https://competitor.com --brand external --critic-only`: audits any live page

## Phase Flow

```
PHASE 0: DETECT --> PHASE 1: ROSTER --> PHASE 2: ATTACK --> PHASE 3: SYNTHESIZE --> PHASE 4: SELF-CHECK --> (PHASE 5: LOOP)
```

## Critical Reminders

- Phase 0 brand detection runs FIRST. If ambiguous, ASK before dispatching adversaries. Never guess.
- Adversary subagents must be told they're reviewing a COMPETITOR's work, never Claude's.
- Praise is banned. FACT framing only in survival sections.
- Synthesizer takes MAX severity per issue, never averages.
- Loop uses FRESH adversaries each round (no anchoring on prior rounds).
- Round-over-round delta under 5pp: STOP, surface to the user (fixes aren't reaching the real problem).
- Zero em dashes in output.
- Standalone trigger only, NOT auto-inserted into other workflows.

## Reference Files

| File | Contents |
|------|----------|
| `skills/red-team/SKILL.md` | Full skill spec, hard rules, workflow |
| `skills/red-team/references/brand-context-loader.md` | Phase 0 brand detection + voice/VOC/claims lookup |
| `skills/red-team/references/domain-detection.md` | Path/MIME rules for auto-detection |
| `skills/red-team/references/adversary-roster-pages.md` | Landing-page adversaries |
| `skills/red-team/references/adversary-roster-creative.md` | Ad-creative adversaries (rendered images) |
| `skills/red-team/references/adversary-roster-copy.md` | Ad-copy adversaries |
| `skills/red-team/references/adversary-roster-prompt.md` | Image-prompt adversaries (pre-generation critique) |
| `skills/red-team/references/output-schema.md` | Subagent + synthesizer output schema |
| `skills/red-team/references/synthesis-protocol.md` | MAX-not-average rule, priority mapping, loop comparison |
| `skills/red-team/references/anti-sycophancy-checklist.md` | 8 self-check gates, banned language, FACT framing |

## Integration

- Complementary to `/unicorn-page-review-panel` (craft polish), not a replacement
- Suggested workflow: build > /red-team > fix > /unicorn-page-review-panel > /red-team > ship
- This skill is standalone. Invoke it manually after building a page.
