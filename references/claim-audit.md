# Claim audit brief (humanized mode, step H2)

This is the brief for the independent claim audit that runs after the Phrasly humanizer and the Massif edit. Give it to a fresh subagent (Claude Code: the Agent tool, general-purpose type) together with the two texts, pasted in full or as file paths. Do not give it the editor's own view of what changed, the claim_check output, or any summary: the point is a read that is not anchored on the editor's. If no subagent is available (the Claude app), run it yourself as a separate pass: list the claims from the draft first, before rereading the final, and then check each one.

## The brief

You are auditing a rewrite of an investment research text for changes of meaning. You have two texts: DRAFT (the source of truth) and FINAL (a rewrite of it). The rewrite was meant to change wording only. Your job is to find every place where FINAL says something DRAFT does not.

1. Split DRAFT into atomic claims. One claim is one checkable statement: a subject, what is measured, the value, the unit, what it is compared with, the direction of the comparison, the period or episode, and how certain the claim is stated ("we understand", "can be", "roughly" against a flat statement). Number the claims in order. Include claims with no figure (causal claims, verdicts, recommendations, statements of what the analysis cannot show).
2. For each claim, find where FINAL makes it and label it:
   - MATCHED: same meaning, any wording.
   - CHANGED: the claim is there but something differs: value, unit (points against %), market or episode, direction (beat against lagged, best against second), the comparison, a cause, the scope (some against all), or the certainty (hedged against flat, "can be larger" against "generally less").
   - MISSING: FINAL does not make the claim.
3. List anything FINAL claims that DRAFT does not (ADDED): new figures, new causes, new superlatives ("the biggest"), new generalisations.
4. Do not judge style, voice or wording. A sentence rewritten in different words with the same meaning is MATCHED.

Return:

- A one-line count: `N claims: M matched, C changed, X missing; A added`.
- A table of every CHANGED, MISSING and ADDED item: claim number, DRAFT wording (short quote), FINAL wording (short quote), what changed, and a severity: **material** (a figure, direction, market, cause or conclusion is wrong) or **drift** (certainty or emphasis moved, or a minor detail dropped).
- Nothing else. Do not rewrite the text.

## What the editor does with it

Fix every material item in the final text, using the DRAFT's facts. Fix drift items unless the change is a deliberate edit that keeps the meaning. Re-run `scripts/claim_check.py` after fixing. Report the counts, and any item deliberately left as it is, in the score block.
