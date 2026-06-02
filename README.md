# Red Team

A Claude Code skill that grills landing pages, ad creative, ad copy, and image prompts from the perspective of specific in-market ICP buyers carrying real psychological priors. Not a rubric. Not a best-practice checklist. An adversarial conversion pre-mortem run by buyers who default to NOT converting.

Built and used by the President of Unicorn Marketers, [Max Finn](https://x.com/maxwellfinn), on landing pages and ad campaigns generating millions in revenue. Open-sourced for the community.

## What It Does

Most "AI page reviews" give you generic best-practice feedback that reads the same for every page. This skill is different.

The red-team dispatches 8-10 parallel subagents, each embodying a specific in-market buyer carrying a specific psychological prior: the buyer who was burned by your last competitor, the one who needs to sell this decision to their partner tonight, the one with 5 competitor tabs open, the one who just saw a viral horror story about your industry. Each walks the asset top-to-bottom asking the only question that actually matters: would I convert?

The output is every reason an ICP would NOT buy. Every unanswered objection. Every orphan promise that lacks proof. Every moment the buyer carried a question past the section that should have answered it. Once the feedback loop closes, there is no remaining reason for an in-market ICP to walk away.

## Why It's Different From Typical AI Page Reviews

Typical AI reviews critique from outside the buyer's head. They evaluate structure, design patterns, best practices. They score the page against a rubric the buyer never sees.

This skill is different in one fundamental way: the adversaries are not reviewers. They are buyers. Each one is a specific demographic, a specific role, a specific psychological state, walking through the specific experience of reading your page for the first time. The question is not "does this page follow best practices?" It is "would this specific buyer convert right now, given everything they believe and fear and have experienced before clicking?"

That gap is the difference between a page that scores 90 on a rubric and a page that converts cold traffic.

## The 3-Tier Roster

Every red-team run dispatches three tiers of adversaries in parallel.

### Tier A: Persona-Variant Attacks (3-6 subagents, brand-driven)

The core of the red-team. The orchestrator reads your brand file to get your persona definitions, then selects 3-6 persona x variant combinations from the 8-variant psychological taxonomy. Each combination spawns one subagent that embodies a SPECIFIC in-market buyer.

Example for a B2C high-ticket product: "You are a 47-year-old homeowner who has a budget and motivation to buy, and additionally you carry the Burned-by-Competitor prior: you hired a contractor last year who took a deposit and ghosted you. You are reading this sales page through that lens."

That subagent walks the page top-to-bottom as that buyer. At every section: what did you notice first, what question did you carry in, did the section answer it, what would have moved you from skeptical to convinced?

The 8 psychological variants: Burned-by-Competitor, Spouse-Veto, Comparison-Shopping, Procrastinator, Researcher, Risk-Averse, Price-Anxious, Newly-Burned-by-the-Industry.

### Tier B: Conversion Mechanics (3 subagents, universal)

Three brand-agnostic conversion architects that audit the structural mechanics every converting page needs:

- **Promise-Proof Auditor:** Maps every claim to its proof. Flags orphan promises (claim without proof) and orphan proofs (proof without a corresponding claim). Kill score = percentage of promises that lack proof on the page.
- **Objection-Stack Mapper:** Lists every objection the ICP carries into the decision. Classifies each as ADDRESSED, HAND-WAVED, or IGNORED. Ignored objections are P0s.
- **Decision-Moment Walkthrough:** Walks the asset section by section predicting the mental question the buyer arrives with. Flags sections that let the buyer carry the question forward without resolving it.

### Tier C: Hard-Rule Safety Net (1 subagent, narrow scope)

One adversary for the legal/PR floor the asset cannot cross regardless of conversion design: AI-generated face of a named real person, fabricated case study with named company, banned regulated-category claims (FDA, FTC, SEC), and banned brand stats.

Everything else routes back to the existing gates. This skill does not audit design patterns, banned phrases, voice drift, or animation compliance. Those live in other skills.

## 5-Phase Workflow

```
PHASE 0: DETECT ──> PHASE 1: ROSTER ──> PHASE 2: ATTACK ──> PHASE 3: SYNTHESIZE ──> PHASE 4: SELF-CHECK
(domain + brand       (load adversaries     (parallel subagents   (MAX severity per      (anti-sycophancy
 + context brief)      + brand files)        in isolation,         issue, P0/P1/P2,       scrub before
                                             no shared context)    kill_score)            output)

                                                                      |
                                                                      v

                                                           PHASE 5 (optional loop):
                                                           apply fixes > re-attack
                                                           with fresh adversaries >
                                                           compare kill scores
```

Phase 0 is non-negotiable. Critiquing a client asset against the wrong brand's voice produces wrong fixes that make the asset worse. The brand detection always runs first.

## Install

### Option 1: Clone into your Claude Code project

```bash
cd /path/to/your/claude-code-project

# Clone the skill into your project
git clone https://github.com/unicorn-marketers/red-team.git _tmp-red-team

# Move the skill and command into place
cp -r _tmp-red-team/skills/red-team ./skills/
cp -r _tmp-red-team/.claude/commands/red-team.md ./.claude/commands/

# (Optional) Copy the brand-guide template
mkdir -p ./brand && cp _tmp-red-team/brand/brand-guide.example.md ./brand/

rm -rf _tmp-red-team
```

### Option 2: Use as a standalone project

```bash
git clone https://github.com/unicorn-marketers/red-team.git
cd red-team
# Launch Claude Code from this directory. The .claude/commands/ loader makes the /red-team slash command available immediately.
```

## Usage

### Red-team a live URL

```
/red-team https://example.com/landing
```

### Red-team a local HTML file

```
/red-team ./path/to/page.html
```

### One-shot teardown (no iteration loop)

```
/red-team https://example.com/landing --critic-only
```

### Red-team an ad image

```
/red-team ./ads/concept-3.png --domain creative
```

### Red-team ad copy

```
/red-team ./copy/email-draft.md --domain copy
```

Or paste copy directly:

```
/red-team --domain copy
[paste copy below]
```

### Red-team an image-generation prompt BEFORE generating

```
/red-team --domain prompt
[paste your Midjourney / Nano Banana / Flux prompt below]
```

This catches spec gaps, persona-recognition misses, and promise mismatches before you burn generation credits.

### Red-team a competitor's page

```
/red-team https://competitor.com/landing --brand external --critic-only
```

### Auto-apply fixes and iterate

```
/red-team ./path/to/page.html --auto-apply --max-rounds 3
```

### All flags

```
/red-team <target> [--domain page|creative|copy|prompt] [--brand <slug>] [--critic-only] [--auto-apply] [--threshold N] [--max-rounds N]
```

- `<target>` = local file path, URL, directory, or omit and paste/attach the asset in the same message
- `--domain` = override auto-detection
- `--brand <slug>` = force a specific brand context
- `--critic-only` = one-shot teardown, no iteration loop
- `--auto-apply` = applies fixes without per-round approval
- `--threshold N` = kill-score below N = ship-survivable (default 30)
- `--max-rounds N` = cap on iteration rounds (default 4)

## The brand-guide.md Requirement

The red-team's Tier A persona-variant attacks require your brand's persona definitions. Without them, the skill falls back to Tier B + Tier C only (universal mechanics + safety net), which is useful but weaker than the full persona-variant matrix.

To enable the full attack:

1. Copy `brand/brand-guide.example.md` to `brand/brand-guide.md`
2. Fill in your brand's fields, especially:
   - **Target ICP** with named persona definitions (who are your buyers, what is their context, what is their dominant stall)
   - **Universal objection** (the top reason your leads go silent before buying)
   - **Verified claims / stats** (what you can actually prove)
   - **Banned claims / stats** (what must never appear in copy)
   - **Competitors** (who the Comparison-Shopping buyer has tabs open for)

The more specific your brand file, the more grounded the persona attacks. A brand file that says "our ICP is business owners who want better results" produces generic attacks. A brand file that says "our ICP is a 45-year-old e-commerce founder spending $30k/month on Meta who has fired two agencies in the past 18 months and is allergic to anyone who talks in CPM and impressions" produces attacks that surface the specific conversion holes in your specific page.

## Output

The skill produces a structured report with:

- **Kill score** (0-100, computed as MAX across all adversaries, not average)
- **Shipping recommendation** (do-not-ship / major-rebuild / high-priority-fixes-required / survivable-with-fixes / ship-survivable)
- **P0 action list** (fix before ship, includes specific replacement for every item)
- **P1 action list** (high priority)
- **P2 action list** (polish, optional)
- **Elements that survive** (FACT-framed, no praise)
- **Per-adversary breakdown** (each adversary's kill score and one-line verdict)
- **Review limitations** (what couldn't be fully assessed without a brand file, etc.)

### What P0/P1/P2 mean

- **P0:** Fix before ship. Any P0 outstanding means the shipping recommendation cannot be better than `high-priority-fixes-required`. If the kill score is 80+ OR a safety-net violation exists, recommendation is `do-not-ship`.
- **P1:** High priority. Fix in the next round.
- **P2:** Polish. Fix if capacity allows.

### The kill score

- 90-100: near-certain failure in market
- 70-89: high failure risk
- 50-69: mixed, fix the P0s before shipping
- 30-49: survivable but optimizable
- Below 30: ship-survivable on this adversary's dimension

The overall kill score is the MAX across all adversaries, not the average. If even one adversary dimension is broken, the asset is not ship-survivable regardless of how other dimensions performed.

### The loop

By default, the skill operates in a human-in-the-loop iteration mode. After each round, you get a ranked fix list and pick which to apply. The skill then dispatches fresh adversaries (no anchoring from the prior round) and re-scores.

The loop exits when:
- Kill score drops below `--threshold` (default 30) with no P0s remaining
- Round-over-round delta drops below 5pp (fixes aren't reaching the real problem -- stop and rethink the strategy)
- `--max-rounds` is hit (default 4)

## Complementary Skills

The red-team is a conversion pre-mortem, not a craft review. It is complementary to, not a replacement for, design review and voice compliance tools.

Suggested workflow: **build** > **/red-team** > **fix** > **/unicorn-page-review-panel** (craft) > **/red-team** > **ship**

The [Unicorn Page Review Panel](https://github.com/unicorn-marketers/unicorn-page-review-panel) is another open-source Claude Code skill by the same team that scores pages across 15+ expert disciplines (copywriting, CRO, design, behavioral science, etc.) and is particularly useful for craft and compliance review after the conversion pre-mortem.

## v1.1 (proposed via PR)

Five additive fixes from production use in a regulated vertical (full notes in [CHANGELOG.md](CHANGELOG.md)):

1. **Audience-weighted scoring**: personas are weighted by `% of profitable traffic`, so a niche objection no longer
   shouts as loud as the dominant buyer. The report shows both worst-case (MAX) and audience-weighted kill scores.
2. **Kill score = a simulated prior, not measured performance**: labeled as such, with a mandatory **Validation Plan**
   (the A/B tests + metrics to confirm each finding) and an optional real-metrics calibration input.
3. **Vertical-rule guardrail**: loads or asks the category's hard rules first, then strikes/rewrites any
   recommendation that would break them (no more "add a named reviewer" in a no-names vertical).
4. **Ground-truth pre-pass for images**: OCR + vision extract verified overlay text and scene before adversaries run,
   so a misread can't become a finding. Optional helper: `skills/red-team/scripts/extract_ground_truth.py`.
5. **Brand-aware Tier-C compliance**: the legal floor loads the brand's real compliance/banned-claims docs while
   staying an explicit pre-filter, not the authority.

## Credits

Built by Max Finn, President & Co-founder of [Unicorn Marketers](https://unicornmarketers.com). Follow on [X](https://x.com/maxwellfinn).

## License

MIT. See [LICENSE](LICENSE).

## Contributing

Issues and PRs welcome. Particularly helpful contributions:

- New psychological variants for the persona-variant taxonomy
- Additional domain-specific adversary rosters (e.g., email sequences, VSLs, quiz funnels)
- Brand guide templates for specific verticals (e-commerce, SaaS, lead gen, info products)
- Bug reports with reproducible page URLs or HTML
