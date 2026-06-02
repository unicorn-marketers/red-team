# Persona-Variant Taxonomy

## Contents
- Purpose
- The 8 core variants
- How to combine a persona with a variant
- Selection heuristic (which variants to dispatch per brand)
- Worked example
- Adding new variants

## Purpose

The red-team's core conversion-finding mechanism is the persona-variant matrix. Brands have named primary personas (in the brand profile). A persona alone is a partial buyer model: it says "a 47-year-old fitness studio owner." That's a demographic, not a psychological state.

The variant is the psychological prior the buyer carries INTO the page. The same persona reading the page with different priors produces different objections, different bounce reasons, different "if only this had..." gaps.

Persona x variant = a specific buyer state the orchestrator can ask "would you buy?" and get a sharply-grounded answer. Multiple combinations per page mean multiple distinct attack vectors, each surfacing different conversion holes.

## The 8 Core Variants

### 1. Burned-by-Competitor
**Psychological prior:** Has bought in this category before. Got burned. Defaults to distrust. Reads every claim looking for the catch and the gap.

**Attack pattern:**
- Highlights every claim that "sounds like the bad actor I dealt with."
- Demands proof that this vendor is structurally different from the one that hurt them.
- Bounces on any claim that pattern-matches to the prior failed promise.
- Specifically wants to see WHY this is different, not just IS different.

**Useful when:** The category has known horror stories. The brand's positioning is "we're different from the broken model." Anti-agency plays, direct-vs-traditional comparisons, any category with common contractor/vendor fraud.

### 2. Spouse-Veto
**Psychological prior:** Cannot make this decision alone. Will have to defend it in a partner conversation tonight. Reading not to decide, reading to gather ammunition.

**Attack pattern:**
- Flags any claim they can't easily repeat to the partner.
- Looks for a shareable summary above the fold (often missing).
- Wants pricing in writing so the partner conversation doesn't get blindsided.
- Wants the "is this real" proof (real photos, real names, real reviews).
- Bounces if the page assumes a single decision-maker.

**Useful when:** Purchase is $1k+ B2C, household financial decision, anything that requires partner sign-off.

### 3. Comparison-Shopping
**Psychological prior:** Has 3-5 competitor tabs open. Already partway through the consideration set. Looking for the specific dealbreaker that picks one.

**Attack pattern:**
- Demands a clear "vs. [competitor]" line item.
- Flags any benefit claim that EVERY competitor in this category also makes.
- Wants the unique mechanism, not the category mechanism.
- Bounces on vague differentiation ("the best", "industry-leading").

**Useful when:** The category is mature, competition is identifiable, the buyer knows alternatives exist.

### 4. Procrastinator
**Psychological prior:** Already mentally moved this decision to "next month / next quarter / next year." Looking for permission to defer. Every claim is weighed against "could this wait?"

**Attack pattern:**
- Demands a real cost-of-waiting calculation.
- Flags soft urgency (countdowns, fake scarcity) and ignores it.
- Responds to real timeline anchors: "another summer gone", "the rate changes Q3", "the cohort closes Oct 15."
- Bounces if the page reads "buy whenever you're ready."

**Useful when:** Purchase has a time-anchored value (seasonal, cohort-based, rate-locked).

### 5. Researcher
**Psychological prior:** Will spend weeks researching before buying. Allergic to marketing puff. Wants substance, math, mechanism, third-party validation.

**Attack pattern:**
- Demands specs, dimensions, materials, methodology, math.
- Flags any vague claim ("more durable", "premium", "advanced").
- Wants third-party sources cited inline, not just brand-marketing copy.
- Bounces on emotional appeals without mechanism.
- Will fact-check claims against external sources mid-read.

**Useful when:** Purchase is high-consideration, B2B, technical product, or the ICP self-identifies as analytical.

### 6. Risk-Averse
**Psychological prior:** Hyperfocused on worst case. What if it breaks, doesn't fit, doesn't arrive, fails to perform? Needs the escape valve clearly named.

**Attack pattern:**
- Wants guarantee, refund policy, return window, warranty, support response time clearly stated.
- Bounces if those signals are buried in footer or absent.
- Flags any claim with no fallback ("if X happens, we do Y").
- Wants real recourse, not "satisfaction guaranteed" platitudes.

**Useful when:** Purchase is high-ticket, irreversible, or category has known failure modes.

### 7. Price-Anxious
**Psychological prior:** Cannot move forward without understanding cost. Bounces if no price signal within the first viewport or two.

**Attack pattern:**
- Demands price range, "starting from", or clear cost-of-entry signal.
- Reads pages with no pricing as "they're hiding it because it's too high."
- Flags vague pricing language ("affordable", "competitive", "premium").
- Wants a price-related action: get a quote, see pricing, request a sample.

**Useful when:** Category has a wide price range, or the brand sits at a premium price point relative to category average.

### 8. Newly-Burned-by-the-Industry
**Psychological prior:** Just consumed media about category horror stories (a news article, a friend's bad experience, a viral thread). Reading the page through that recency-biased lens. Allergic to anything that sounds like the bad actors.

**Attack pattern:**
- Bounces on category-language that the bad actors also use.
- Wants explicit distancing: "we're not [bad actor], here's why."
- Flags marketing tropes that recently went viral as scams.
- Hypersensitive to anything that feels rehearsed or stock.

**Useful when:** Category has had recent negative press, viral horror stories, or a regulatory action.

## How to Combine a Persona with a Variant

Pseudocode the orchestrator follows:

```
for each detected primary persona in brand_context:
    select 1-2 variants from the 8 above based on:
        - which variants reflect the brand's stated ICP psychology
        - which variants surface conversion holes most relevant to the asset type
        - which variants haven't been used by another persona in this batch
    spawn one subagent prompted with:
        - the persona's demographic + role + context (from brand profile)
        - the variant's psychological prior + attack pattern (from this file)
        - the standard universal prefix
        - the asset to attack
```

A persona-variant subagent prompt looks like:

> "You are a 47-year-old fitness studio owner in a converted warehouse gym (the Postponer persona from the brand profile). You have additionally been BURNED by a previous pool contractor who took a deposit, ghosted for 6 months, and left you with a permitted hole in your backyard. You are reading this sales page through that lens. Walk top to bottom. At each section, report what made you not buy, what unanswered objection killed it, and what specific addition would have moved you from skeptical to convinced. Default position: I will not buy. Argue out of that position only when the page gives me specific structural reasons to."

## Selection Heuristic

For each red-team run, dispatch 4-6 persona-variant attacks. Selection rules:

1. **Always include the primary persona x the variant most aligned with the brand's stall hypothesis.** The brand's "Universal Objection" or "dominant stall" field identifies the right variant to start with.

2. **Cover at least 3 distinct variants across the batch.** Don't dispatch 5 Researchers. Variety surfaces variety.

3. **Cover at least 2 distinct personas across the batch (if brand has multiple).** A page targeting only one persona is a brief mistake the page review should surface separately.

4. **For B2C high-ticket: always include Spouse-Veto.** Household financial decisions need it.

5. **For B2B: skip Spouse-Veto, include Procurement-Veto instead.** (Procurement-Veto is functionally similar but the partner is a procurement department. Add to taxonomy below when first encountered.)

6. **For categories with recent horror stories: include Newly-Burned-by-the-Industry.**

7. **For mature categories with competitive set: include Comparison-Shopping.** Most direct-response categories qualify.

8. **For first-time-in-category buyers (new SaaS category, new wellness category): skip Burned-by-Competitor, include Researcher.** They haven't been burned yet.

## Worked Example

Consider a brand profile with 5 personas:
- **postponer** (Yes-But-When Homeowner): primary
- **tightlot** (Tight-Lot Owner)
- **builder** (Production Builder)
- **investor** (Short-Term Rental Investor)
- **architect** (Luxury Architect)

For a sales page targeting the postponer, dispatch:

| # | Persona | Variant | Why this combination |
|---|---------|---------|---------------------|
| 1 | Postponer | Burned-by-Competitor | They previously tried to start. Got burned. Reading through "is this another contractor disaster?" lens. |
| 2 | Postponer | Spouse-Veto | High-ticket household decision. Partner is saying "wait until next summer." They need ammunition. |
| 3 | Postponer | Procrastinator | The stall IS the persona's defining trait. Need someone testing whether the page closes the "wait until next year" loop. |
| 4 | Tight-Lot Owner | Risk-Averse | Different persona for cross-validation. Worried the access claim is bullshit and the install will fail. |
| 5 | STR Investor | Researcher | Different persona. Will model the ROI. Allergic to vibes. Wants math and per-market evidence. |

Five attacks, three personas covered, four variants covered (Burned + Spouse + Procrastinator + Risk-Averse + Researcher), one shared brand context. Each subagent runs in parallel isolation.

## Adding New Variants

When you encounter a buyer state not covered by the 8 above:

1. Name the variant in a short noun phrase.
2. Write the psychological prior in 1-2 sentences.
3. Write the attack pattern as 3-5 specific behaviors.
4. State the "useful when" condition.
5. Add to this file in alphabetical order.
6. Update the selection heuristic if the new variant changes the rules.

Candidates flagged for future addition (encountered but not yet codified):
- **Procurement-Veto** (B2B equivalent of Spouse-Veto)
- **Brand-Loyal-Already** (existing customer of a competitor, switching is mentally expensive)
- **Resentful-Late-Adopter** (skipped the trend, now finally considering, defensive about being late)
- **Authority-Seeker** (will only buy after an expert endorses, allergic to peer-only proof)

## v1.1: Tag every dispatched persona with its audience share

When the orchestrator selects the 3-6 `persona x variant` combinations, it now also reads
`brand_context.audience_mix` and tags each dispatched persona with its `audience_share` (% of profitable traffic).

```
for each selected (persona x variant):
    audience_share = brand_context.audience_mix.get(persona.slug, None)
    pass audience_share into the subagent label AND into synthesis
```

Why: synthesis ([synthesis-protocol.md](synthesis-protocol.md) v1.1-A) weights the kill score by share, and P0
gating treats a high-kill finding from a `>=25%`-share persona differently from a `<10%`-share persona. Without the
tag, every persona votes equally and a minority objection can wrongly dominate the headline.

Selection rule addition: still cover >=3 variants and >=2 personas, BUT ensure the **highest-audience-share
persona is always dispatched** (you cannot leave the dominant buyer un-tested). If `audience_mix` is unknown, tag
all as `audience_share: unknown`, dispatch as before, and the report runs unweighted with a header flag.
