# Synthesis Protocol (Phase 3)

## Contents
- Purpose
- The MAX-not-average rule
- Deduplication and consensus
- Priority mapping (P0/P1/P2)
- Shipping recommendation logic
- Loop comparison (round N vs round N-1)
- Examples

## Purpose

Merge the outputs of 5-7 parallel adversary subagents into a single ranked report. Without a strict protocol, synthesis collapses into averaging (which dilutes harsh critique) or last-write-wins (which loses signal). This protocol exists to preserve the highest-severity finding per issue and to ensure adversary consensus is surfaced.

## The MAX-Not-Average Rule

When two or more adversaries flag the same underlying issue (same location, same root cause), the synthesizer takes the MAX severity and MAX kill_score contribution. Never average.

**Why:** Averaging dilutes the harshest signal. If one adversary scores a banned-phrase violation at 85 (critical) and another scores it at 40 (minor because they didn't load the banned-phrase list), the right move is to surface the 85, that's the adversary who SAW the problem. The 40 is the adversary who missed it. Averaging to 62.5 obscures the real signal.

**Mechanic:** For each fail_point, group across adversaries by location (line/selector/quote). The merged severity = MAX. The merged kill_score contribution = MAX. The merged `flagged_by` list = all adversaries who raised it. The merged `replacement` = the most specific alternative offered (richest detail wins).

## Deduplication and Consensus

**Deduplication key:** location + root issue (not exact phrasing). Two adversaries describing the same problem in different words still merge.

Examples of issues that merge:
- Adversary A: "Hero CTA is below the fold on mobile (375x812)."
- Adversary B: "Above-the-fold tap target missing on mobile."
- Both flag the same problem: merged.

Examples of issues that do NOT merge:
- Adversary A: "Hero H1 is too long (7 lines wrap)."
- Adversary B: "Hero H1 uses 'unlock' (banned phrase)."
- Same location (hero H1), different root issues: keep separate.

**Consensus rule:** Any issue flagged independently by 3 or more adversaries is auto-elevated to P0, regardless of individual severities. Multiple-adversary detection of the same problem is the strongest signal that it's real.

## Priority Mapping (P0/P1/P2)

After deduplication, map each merged issue to a priority tier:

| Tier | Criteria |
|------|----------|
| **P0** | Severity = critical OR consensus_count 3 or more OR violates a hard rule from a loaded rule file (fabricated stat, banned phrase, banned brand stat, em dash, fabricated case study, etc.) |
| **P1** | Severity = major AND consensus_count = 1-2, OR severity = critical but flagged by only 1 adversary with medium confidence |
| **P2** | Severity = minor, OR adversary-specific subjective concerns, OR optimization opportunities |

**P0s gate ship.** Any P0 outstanding means shipping recommendation cannot be better than `high-priority-fixes-required`.

**Cap rule:** Surface at most 10 P0, 10 P1, 10 P2 in the final report. If more exist, group similar ones into thematic clusters (e.g., "Hero section: 5 violations" with sub-items). Otherwise the report becomes unactionable.

## Overall Kill Score Computation

```
overall_kill_score = MAX(adversary_kill_scores)
```

Not the average. The single worst adversary verdict drives the overall score. Rationale: if even one dimension is broken (e.g., Brand Fabrication Auditor scores 95 because there's a fabricated stat), the asset is not ship-survivable regardless of how well the other dimensions performed. Averaging would hide that.

**Tie-breaking:** If two or more adversaries hit the same max kill_score, prefer the adversary with the most consensus on individual fail_points.

## Shipping Recommendation Logic

| overall_kill_score | P0 count | Recommendation |
|--------------------|----------|----------------|
| 80-100 | any | `do-not-ship` |
| 60-79 | any | `major-rebuild` |
| 40-59 | 3 or more | `major-rebuild` |
| 40-59 | 1-2 | `high-priority-fixes-required` |
| 30-39 | 1 or more | `high-priority-fixes-required` |
| 30-39 | 0 | `survivable-with-fixes` |
| Below 30 | 0 | `ship-survivable` |
| Below 30 | 1 or more | `survivable-with-fixes` (a single P0 must be fixed even if overall score is low) |

## Loop Comparison (Round N vs Round N-1)

After applying fixes and re-attacking with fresh adversaries:

```
delta = round_n_minus_1.overall_kill_score - round_n.overall_kill_score
```

| Delta | Action |
|-------|--------|
| 15pp drop or more | Continue iterating if threshold not hit; loop is working. |
| 5-14pp drop | Continue but flag to the user: "Diminishing returns. Round N reduced kill score by only Xpp." |
| 0-4pp drop | STOP and surface. The fixes aren't reaching the real problem. Recommend strategic decision (different angle, different page type). |
| Negative (kill score went UP) | STOP and surface IMMEDIATELY. The fixes made it worse. Surface the new P0s that emerged and ask the user to roll back or rethink. |

**Threshold exit:** When `round_n.overall_kill_score < --threshold` (default 30) AND `round_n.priority_actions.p0` is empty: declare `ship-survivable`, exit loop.

**Max-rounds exit:** After `--max-rounds` rounds (default 4), exit regardless of state and surface the final report.

## Examples

### Example 1: Three adversaries flag the same hero issue

Adversary outputs:
- 3-Second Skeptic: fp-1 at `index.html:14`, severity critical, kill_score contribution 78. "Hero H1 takes 4 seconds to read. Reader bounced."
- Pattern-Matcher: fp-2 at `index.html:14`, severity major, kill_score contribution 65. "Hero H1 wraps to 7 lines, violates design-standards banned pattern (max 4 lines)."
- Mobile Thumb-Test: fp-3 at `index.html:14`, severity critical, kill_score contribution 82. "On 375x812, hero H1 occupies entire viewport. Zero density above fold."

Merged:
```yaml
p0:
  - merged_issue_id: p0-1
    flagged_by: [3-second-skeptic, pattern-matcher, mobile-thumb-test]
    adversary_consensus_count: 3
    max_severity: critical
    location:
      type: line
      value: index.html:14 (h1.hero-title)
    issue: Hero H1 wraps to 7 lines on mobile, violates the 4-line max design rule, and consumes the entire 375x812 viewport. Readers bounce within 3 seconds.
    replacement:
      what_to_change: Rewrite H1 shorter (under 12 words) and reduce font size to 56px desktop / 40px mobile
      proposed_alternative: "Stop paying for ad managers your CEO outranks."
      rationale: 8 words wraps to 2 lines at 56px in the 720px hero container. Tested against design-standards typography rules.
    steelman_opposite: <synthesized from adversary opposites>
    legend_or_principle: design-standards banned pattern (hero headline 5+ lines) + advertorial-standards hero headline rule
```

### Example 2: Diminishing returns triggers stop-and-surface

Round 0: kill_score 78, 5 P0s
Round 1: applied 3 P0 fixes. Kill_score 64. Delta -14pp. Continue (within 5-14 zone but on the edge, flag diminishing returns).
Round 2: applied 2 more fixes. Kill_score 61. Delta -3pp.

STOP. Surface to the user:
> "Round 2 kill score dropped by only 3pp despite 2 fixes applied. The remaining issues appear structural, not surface. Recommend reconsidering the angle (3-Second Skeptic flagged the hero hook as fundamentally wrong for the ICP) before further iteration. See steelman_opposite for alternative angle."

### Example 3: Single P0 with low overall score

Round 0: overall_kill_score 28, one P0 (Brand Fabrication Auditor flagged a fabricated stat).

Recommendation: `survivable-with-fixes`. Even though overall is below threshold, the P0 must be fixed. Ship-survivable does NOT apply when a P0 exists.

## v1.1 Additions

### A. Audience-weighted kill score (report BOTH, never replace MAX)

The MAX rule is correct for "could any buyer be lost," but it lets a tiny-share persona drive the headline number.
Compute and report TWO scores:

```
overall_kill_score          = MAX(adversary_kill_scores)               # worst-case, any buyer (unchanged)
audience_weighted_kill_score = Σ (persona_kill_score × audience_share)  # over Tier A personas with a known share
```

- `audience_share` comes from `brand_context.audience_mix`. Tier B (mechanics) and Tier C (legal) are NOT in the
  weighted sum (they are not a persona slice); they keep driving the MAX and P0 gating as before.
- If `audience_mix` is unknown, report only MAX and stamp the header "unweighted (audience mix unknown)".
- **P0 gating uses BOTH:** an issue is auto-P0 if it is critical, OR flagged by 3+ adversaries, OR raised by a persona
  whose `audience_share >= 25%`. A critical-scored finding from a `<10%`-share persona with no mechanic/legal overlap
  is **P1, not P0** (flag it, do not let it gate ship). State the share next to each persona finding.
- Report both in the header: "Kill (worst-case): NN. Kill (audience-weighted): MM." Decisions key off MM; MM far
  below NN is the signal that the harsh findings come from a minority segment.

### B. Recommendation filter against vertical rules (run during synthesis)

Before a `replacement` enters the report, test it against `brand_context.vertical_rules`. If a proposed fix would
violate a hard rule (e.g., "add a named reviewer" where the vertical bans named testimonials), do ONE of:
1. rewrite the replacement to a compliant equivalent ("add a 'Verified Patient' review, no name"), or
2. if no compliant equivalent exists, drop the replacement and keep the issue with `replacement: "BLOCKED by vertical
   rule <rule>; needs a category-legal alternative."`
Never ship a recommendation that breaks a loaded rule. (Enforced again at Phase 4, Gate 9.)

### C. Validation Plan (every report ends with one)

Kill scores are a SIMULATED PRIOR, not measured performance. Convert that honesty into action: aggregate the
mandatory `what_evidence_would_settle_the_question` from every P0 (and notable P1) into a single **Validation Plan**
section: the concrete A/B tests + the metric that would confirm or refute each finding (CTR, click-to-quiz-start,
bounce, refund/chargeback, retention), segmented by the persona/CTA the finding came from. If `perf_data` was loaded,
note where a finding agrees or conflicts with real metrics. The report is a hypothesis set with a test plan, never a verdict.
