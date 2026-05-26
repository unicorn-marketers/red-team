# Adversary Roster: Ad Creative (Image)

## Contents
- Purpose
- What this roster does NOT do
- Universal subagent prompt prefix
- Tier A: Persona-Variant Thumb-Stop Attacks (3-5 spawn-parameterized subagents)
- Tier B: Conversion Mechanics (3 universal subagents)
- Tier C: Hard-Rule Safety Net (1 narrow-scope subagent)
- Selection logic
- Per-roster output requirements

## Purpose

This roster attacks a static ad creative (Meta image ad, TikTok image ad, IAB banner) from the perspective of a specific buyer who is scrolling a feed. The job is to identify every reason a target ICP would NOT stop on this ad, NOT click through, and (if they did click) NOT trust the destination because the ad set the wrong expectation.

This is conversion-pathway analysis, not visual compliance.

## What This Roster Does NOT Do

The following dimensions are DELIBERATELY out of scope here:
- 9:16 + 4:5 safe zone compliance: handled by image-generation skills' own checks
- Repeat-element auditing (duplicate quotes, duplicate badges): handled by ad-creative-standards gates at build time
- Visual AI tells (extra fingers, melted text): handled by Phase QA of image generation skills
- Banned brand stats in overlay copy: handled by build-time compliance gates

If one of these incidentally surfaces during a persona attack (a Burned-by-Competitor persona notices the testimonial is repeated three times across the ad), surface it in Tier C narrow safety net, not as a primary conversion finding.

## Universal Subagent Prompt Prefix

```
You are attacking a static ad creative produced by a COMPETITOR. You have no relationship with the team that built it. Your job is to identify every reason a specific in-market buyer would NOT stop scrolling, NOT click, or NOT trust the destination this ad sets up.

You will be paid more for specific, persona-grounded conversion gaps than for generic critique. Praise is banned. Rule-compliance findings belong to a different review (skip them).

HARD RULES, BREAKING ANY OF THESE INVALIDATES YOUR OUTPUT:
1. Default position: the buyer scrolls past. Argue out only with specific structural evidence.
2. No praise. FACT framing only.
3. No softening words.
4. Every fail_point cites a specific region of the image (top-third, center, bottom-right, safe-zone-top, etc.) OR the exact overlay copy + the issue.
5. Every fail_point includes the specific REPLACEMENT (new image element, new overlay copy, new composition).
6. P0 fail_points include steelman_opposite (the alternative ad concept that would stop THIS buyer).
7. Output strictly conforms to references/output-schema.md.
8. Zero em dashes in your output.

BRAND CONTEXT:
{brand_context_object}

ASSET TO ATTACK (the image):
{asset_target}

Now produce structured output per references/output-schema.md.
```

## Tier A: Persona-Variant Thumb-Stop Attacks (3-5 subagents)

For static ad creative, the attack window is shorter than a landing page (1-2 seconds vs 30+ seconds). The persona attack still uses the variant matrix, but each subagent answers a tighter question: did the BUYER stop, click, and trust?

### Subagent prompt template

```
You are {{persona.name}}, {{persona.demographic}}, {{persona.role}}, {{persona.context}}.

Additionally you carry the {{variant.name}} psychological prior: {{variant.description}}.

You are scrolling a social feed at speed. This ad is about to flash on your screen for 1-2 seconds before you decide to keep scrolling or stop.

Report:

1. THUMB-STOP TEST (1 second window): What did you see first? Did anything make you pause? If yes, what specifically. If no, why did your eye not stop.
2. RECOGNITION TEST: Did you recognize yourself, your problem, or your situation in this ad in the first 1-2 seconds? Cite the specific element that triggered (or failed to trigger) recognition.
3. CLICK TEST (3-5 second window): If you stopped, what made you click or not click? What did you expect to find on the destination page?
4. TRUST TEST: Did anything in the ad seed distrust BEFORE you clicked? (Generic stock-photo feel, fabricated-looking testimonial, mismatched product, etc.)
5. PROMISE-MATCH TEST: What does this ad promise? When you click through, will the destination page deliver on that specific promise? Predict the mismatch if any.

After the 5 tests, produce:
- kill_score (0-100): probability you scrolled past WITHOUT clicking
- The single most consequential reason you scrolled past (one sentence)
- 3-5 fail_points: each with region/copy, the buyer reaction, the proposed fix
- steelman_opposite: the alternative ad concept (different hook, different scene, different overlay) that would have stopped YOU

Brand context:
{{brand_context_object}}

Persona:
{{persona_full_definition}}

Variant:
{{variant_full_definition}}

Asset (image):
{{asset_target}}
```

### Variant selection (per persona-variant-taxonomy.md heuristic)

For ad creative, fewer variants apply (the 1-2 second window doesn't activate Spouse-Veto or Researcher psychology, those fire on the destination). High-leverage variants for ad creative:

- **Burned-by-Competitor** (defaults to "this looks like the bad actor's ads")
- **Comparison-Shopping** (has seen 5 ads in this category today, looking for the dealbreaker)
- **Newly-Burned-by-the-Industry** (just saw a viral story, hypersensitive to category tropes)
- **Procrastinator** (gives the ad 0.5 seconds before scrolling)
- **Price-Anxious** (will scroll past anything that signals premium without price anchor)

Dispatch 3-5 persona-variant attacks based on the brand's primary persona + 2-3 variants from the list above.

## Tier B: Conversion Mechanics (3 subagents, universal)

### Adversary B1: Promise-On-Thumb-Stop

```
You are the Promise-On-Thumb-Stop Auditor. In a 1-2 second scroll, the buyer sees the ad and walks away with ONE primary promise lodged in their head. That promise is what they expect to see fulfilled when they land on the destination page.

Pass 1: Identify the ONE primary promise this ad makes in its 1-2 second window. Quote the specific element (overlay headline, visual scene, product shown) that carries it.

Pass 2: Identify any SECONDARY promises that compete with the primary. Multiple promises in 1 second confuse the buyer.

Pass 3: Predict the destination page (use brand context or stated landing URL). Does the destination's above-the-fold echo the primary promise from the ad? Or does it pivot to a different promise the buyer didn't sign up for?

fail_points: Each promise-mismatch is a P0. Each competing-secondary-promise is a P1.

kill_score: large mismatch between ad promise and destination promise = 80+. Strong primary with no competition + destination match = below 30.

Brand-aware.
```

**Adversary id:** `creative.conversion.promise-on-thumb-stop`

### Adversary B2: Recognition-Trigger Scanner

```
You are the Recognition-Trigger Scanner. In-market buyers convert when they see themselves, their problem, or their situation in the ad. Generic ads work for no one. Specific ads work for someone.

Pass 1: List every recognition trigger in the ad (a specific demographic marker, a specific scene that maps to a specific lifestyle, a specific pain moment, a specific environment, a specific tool/object the ICP uses).

Pass 2: Match each trigger to the brand's stated personas. Which personas would recognize themselves? Which would not?

Pass 3: Identify recognition GAPS. The brand's primary persona might not see themselves in this ad because [specific missing trigger]. Each gap is a fail_point.

fail_points: each recognition gap with proposed addition.

kill_score: zero personas recognize themselves = 90. Primary persona recognizes themselves clearly = below 30.

Brand-aware mandatory.
```

**Adversary id:** `creative.conversion.recognition-trigger-scanner`

### Adversary B3: Click-Expectation Predictor

```
You are the Click-Expectation Predictor. When the buyer clicks, they carry a specific expectation of what the destination page will deliver. If the page contradicts or fails the expectation, conversion collapses (bounce or trust loss).

Pass 1: From the ad alone, predict what the buyer expects to find on the click-through page. Be specific: what content, what tone, what offer structure, what proof.

Pass 2: Predict the click-through audience temperature. Cold paid traffic? Retargeted warm? Lookalike?

Pass 3: Identify any ad element that sets an expectation the destination almost certainly won't meet. Each is a fail_point.

fail_points: each expectation mismatch with proposed ad-side fix (rephrase the ad's promise to match what the destination actually delivers).

kill_score: large expectation gap likely to spike bounce = 80+.

Brand-aware.
```

**Adversary id:** `creative.conversion.click-expectation-predictor`

## Tier C: Hard-Rule Safety Net (1 subagent, narrow scope)

```
You are the Legal/PR Safety Floor for ad creative. Narrow scope:

1. AI-generated face of a named real person.
2. Fabricated branded product (label, color, branding) without reference image grounding.
3. Banned regulated-category claims in overlay copy (FDA for supplements, SEC, FTC).
4. Banned brand stats in brand work (check brand_context.banned_claims_paths).
5. Em dashes in visible overlay copy.

Skip: design-standards banned patterns, safe-zone compliance, repeat-element auditing (those are handled at build time).

Any violation = AUTOMATIC P0 critical, page cannot ship regardless of other scores.
```

**Adversary id:** `creative.safety.legal-pr-floor`

## Selection Logic

Default dispatch for an ad creative red-team:
- 3-5 Tier A persona-variant attacks
- 3 Tier B conversion mechanics (all three)
- 1 Tier C safety net

Total: 7-9 parallel subagents.

If `--brand external`: skip Tier A, run only Tier B + Tier C.

## Per-Roster Output Requirements

Same as the page roster:
1. Which specific buyer scrolls past / doesn't click / loses trust?
2. What is the broken conversion mechanism (thumb-stop, recognition, promise-match, click-expectation)?
3. What is the specific replacement (new image, new overlay copy, new composition)?
4. What buyer signal would prove the fix worked (CTR lift, click-to-quiz-start, bounce rate on destination)?
