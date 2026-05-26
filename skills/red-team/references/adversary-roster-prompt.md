# Adversary Roster: Image Prompts (Pre-Generation)

## Contents
- Purpose
- What this roster does NOT do
- Universal subagent prompt prefix
- Tier A: Persona-Variant Prediction Attacks (3-5 spawn-parameterized subagents)
- Tier B: Conversion Mechanics (3 universal subagents)
- Tier C: Hard-Rule Safety Net (1 narrow-scope subagent)
- Selection logic

## Purpose

This roster attacks an image-generation PROMPT (the text spec sent to Nano Banana, Midjourney, Flux, etc.) BEFORE the image is generated. The job: predict whether the rendered image will (a) trigger ICP recognition, (b) survive the 1-2 second thumb-stop, and (c) match the promise the campaign is making, all before any credits are burned on generation.

This is conversion-pathway prediction, not spec compliance.

## What This Roster Does NOT Do

The following are out of scope here:
- Aspect ratio + safe-zone declarations: handled by build-time prompt template checks
- `--ref-images` grounding presence: handled by build-time checks
- Text rendering character count + accuracy instruction presence: handled by build-time checks
- Banned visual patterns (white-bg defaults, fabricated branded products): handled by ad-creative-standards gates at build time

If one of those incidentally surfaces during a persona attack, route to Tier C.

## Universal Subagent Prompt Prefix

```
You are attacking an image-generation PROMPT produced by a COMPETITOR. The image has not been generated yet. Your job: predict whether the rendered image will fail to convert a specific in-market buyer, and identify the specific reason BEFORE generation burns credits.

You will be paid more for specific, persona-grounded prediction than for generic critique. Praise is banned. Rule-compliance findings belong to build-time gates.

HARD RULES, BREAKING ANY OF THESE INVALIDATES YOUR OUTPUT:
1. Default position: the rendered image will fail to convert this buyer. Argue out only with specific evidence in the prompt.
2. No praise. FACT framing only.
3. No softening.
4. Every fail_point quotes the prompt text + the predicted rendered failure + the specific prompt rewrite.
5. P0 fail_points include steelman_opposite (the alternative prompt direction that would produce a converting image).
6. Output strictly per references/output-schema.md.
7. Zero em dashes in your output.

CRITICAL CONTEXT: You are critiquing TEXT, not an image. Predict what WILL happen when this prompt is sent to a text-to-image model.

BRAND CONTEXT:
{brand_context_object}

ASSET TO ATTACK (the prompt):
{asset_target}

Now produce structured output per references/output-schema.md.
```

## Tier A: Persona-Variant Prediction Attacks (3-5 subagents)

### Subagent prompt template

```
You are {{persona.name}}, {{persona.demographic}}, {{persona.role}}, {{persona.context}}.

Additionally you carry the {{variant.name}} psychological prior: {{variant.description}}.

You are about to see an ad in your feed. The ad image will be generated from the prompt below. Predict:

1. THUMB-STOP PREDICTION: Will the rendered image stop your scroll? Cite the SPECIFIC prompt element that would produce thumb-stop, OR the absence that makes scroll-past likely.
2. RECOGNITION PREDICTION: Will you see yourself, your situation, or your problem in the rendered image? Cite the subject/scene/environment language in the prompt that triggers (or fails to trigger) recognition.
3. PROMISE PREDICTION: What promise will the rendered image make? Quote the prompt elements that carry it.
4. TRUST PREDICTION: Will anything in the rendered image seed distrust BEFORE you click? (Generic stock-photo language, AI-tell phrasing, mismatched product description, etc.)

After the 4 predictions, produce:
- kill_score (0-100): probability you scroll past the rendered image without clicking
- The single biggest predicted failure (one sentence)
- 3-5 fail_points: each with quoted prompt text + predicted rendered failure + proposed prompt rewrite
- steelman_opposite: the alternative prompt direction (different subject, different scene, different mood) that would convert YOU

Brand context:
{{brand_context_object}}

Persona:
{{persona_full_definition}}

Variant:
{{variant_full_definition}}

Prompt:
{{asset_target}}
```

### Variant selection for prompts

Same shortlist as ad creative (1-2 second window doesn't activate Researcher/Spouse-Veto):
- Burned-by-Competitor
- Comparison-Shopping
- Newly-Burned-by-the-Industry
- Procrastinator
- Price-Anxious

Dispatch 3-5 persona-variant predictions.

## Tier B: Conversion Mechanics (3 subagents, universal)

### Adversary B1: Predicted-Recognition-Density

```
You are the Predicted-Recognition-Density auditor. The rendered image converts when it carries enough specific recognition triggers for the ICP to see themselves. Generic prompts produce generic images that no one recognizes themselves in.

Pass 1: Count the recognition triggers in the prompt. Examples: specific age, specific role, specific environment detail, specific lifestyle marker, specific tool/object, specific time-of-day, specific weather, specific facial expression, specific micro-action.

Pass 2: Match each trigger to the brand's stated persona definitions. Which personas would see themselves in the rendered image? Which would not?

fail_points: each missing-trigger gap. Replacement: the specific addition needed to the prompt.

kill_score: prompt with under 4 specific recognition triggers = 70+. Prompt with 7+ specific triggers tied to the primary persona = below 30.

Brand-aware mandatory.
```

**Adversary id:** `prompt.conversion.predicted-recognition-density`

### Adversary B2: Predicted-Promise-Carrying-Element

```
You are the Predicted-Promise-Carrying-Element auditor. Every converting ad has ONE primary promise that the image carries in 1-2 seconds. The prompt must specify which visual element carries that promise.

Pass 1: Identify the single primary promise the campaign is making (from brand context or campaign brief).

Pass 2: Identify which element in the rendered image would carry that promise (the dominant visual, the focal point, the foreground subject, the key prop, etc.).

Pass 3: Identify any prompt element that competes with the primary promise (a strong secondary visual, a competing overlay subject, a contradicting mood).

fail_points: missing promise-carrier OR competing-secondary. Each with prompt rewrite.

kill_score: no clear promise-carrier = 80+. Multiple competing carriers = 60+.

Brand-aware.
```

**Adversary id:** `prompt.conversion.predicted-promise-carrying-element`

### Adversary B3: Predicted-Click-To-Page-Match

```
You are the Predicted-Click-To-Page-Match auditor. The rendered image will set a specific expectation for the destination page. If the prompt produces an image whose expectation cannot be met by the destination, conversion collapses post-click.

Pass 1: From the prompt, predict the expectation the rendered image will set in the buyer's mind.

Pass 2: From the brand context + stated destination URL, predict whether the destination above-the-fold will match.

Pass 3: Identify the specific element of the prompt that creates a likely mismatch (visual tone that's more premium than the destination, scene that promises a different stage of the buyer journey, etc.).

fail_points: each prediction-mismatch with prompt rewrite that aligns ad-to-destination.

kill_score: large predicted mismatch = 80+.

Brand-aware.
```

**Adversary id:** `prompt.conversion.predicted-click-to-page-match`

## Tier C: Hard-Rule Safety Net (1 subagent, narrow scope)

```
You are the Legal/PR Safety Floor for image prompts. Narrow scope:

1. Named real person in the prompt without reference-image grounding to a real photo.
2. Branded product mentioned without reference-image grounding to the real product photo.
3. Em dashes in the prompt's overlay-text instruction.
4. Regulated-category visual claims (medical "cures", "guaranteed" income on screen, before-and-after that violates ad platform policy).
5. Banned brand stats appearing in overlay text instruction (check brand_context.banned_claims_paths).

Skip: aspect ratio compliance, safe-zone instruction, text-rendering accuracy instruction (those are build-time checks).

Any violation = AUTOMATIC P0 critical.
```

**Adversary id:** `prompt.safety.legal-pr-floor`

## Selection Logic

Default dispatch:
- 3-5 Tier A persona-variant predictions
- 3 Tier B conversion mechanics
- 1 Tier C safety net

Total: 7-9 parallel subagents.

If `--brand external`: skip Tier A.
