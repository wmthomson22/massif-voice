# Changelog

All notable changes to the massif-voice skill. Versions follow semantic versioning: patch for wording and calibration fixes, minor for new rules or reference material, major for a change in how the skill is meant to be used. The version lives in two places that must agree: `metadata.version` in `SKILL.md` frontmatter and the top entry here.

## 1.5.1 (2026-12-09)

- Date format. Dates in prose put the month first and carry an ordinal suffix ("November 20th", "July 11th, 2008"), never day first ("20 November") and never without the suffix. The rule 5 example changed from "11 July 2008" to "July 11th, 2008". File names, frontmatter, tables and data keep ISO dates.
- Decision (Will, 2026-12-09).

## 1.5.0 (2026-12-05)

- Phrasly removed. The skill is restored to its 1.0.2 content, as in 1.3.0: voice draft, style check, prose. Humanized mode, the edit tiers, the Phrasly step, `scripts/claim_check.py` and `references/claim-audit.md` are gone. The 1.1.0 to 1.4.0 entries below are kept as history.
- Decision (Will, 2026-12-05): reverse every humanizer change and go back to the pre-humanization skill. On the Hume paper (2026-12-05) both Phrasly passes rewrote most sentences, invented a Hume quotation, dropped quotation placeholders and inverted several claims; after the medium edit restored the facts, the text scored 87% AI on Pangram 4.1.

## 1.4.0 (2026-12-05)

- Humanized mode is back, wired to the Phrasly Business MCP in place of Rephrasy, in the 1.2.0 shape: opt-in only, standard mode unchanged. H1 sends the prose to Phrasly `humanize_text` (20 to 5,000 words per call, billed per word, `content_type` set to the kind of piece); H2 to H7 are as in 1.2.0 (claim_check screen, tiered Massif edit, claim_check plus independent claim audit, second style check, Pangram 4.1 map, score block). `scripts/claim_check.py` and `references/claim-audit.md` restored.
- Changes from 1.2.0 beyond the swap: quotations from other writers are replaced with placeholders before the humanizer and restored verbatim after (the Hume paper lesson); Phrasly refusals are relayed as given, with no retry loop and no substitute humanizer; the score block reports Phrasly words billed and balance instead of Rephrasy credits; Phrasly has no preservation report, so claim_check is the first screen.
- Decision (Will, 2026-12-05): try Phrasly the same way Rephrasy was wired.

## 1.3.0 (2026-12-05)

- Rephrasy removed. The skill is restored to its 1.0.2 content: voice draft, style check, prose. Humanized mode, the edit tiers, the superstealth exception in the detection guidance, `scripts/claim_check.py` and `references/claim-audit.md` are gone. The 1.1.0 and 1.2.0 entries below are kept as history.
- Decision (Will, 2026-12-05): reverse every change made since Rephrasy was introduced. On the Hume paper (2026-12-05) superstealth rewrote all of Hume's quotations, invented one, and inverted several claims; the result after a medium edit and claim-audit fixes still scored 97% AI on Pangram 4.1.

## 1.2.0 (2026-12-05)

- Rephrasy is now opt-in. Standard mode (the default) is the voice draft, the style check and the prose, with no Rephrasy and no Pangram call. Humanized mode (steps H1 to H6: superstealth, figures and claims check, tiered Massif edit, second style check, Pangram 4.1 map, score block) runs only when Will asks for a humanized Massif voice ("humanize it", "run it through Rephrasy", "superstealth"). "Make this sound like me", "de-AI" and "in my voice" stay standard; if unclear, standard plus a one-line offer.
- Fact and claim checking in humanized mode, after the first real run (mining bear market paper, 2026-12-05) found superstealth inverting claims, changing units and inventing a rank and a date range while its preservation report showed few problems, and found the Massif edit itself firming up two hedged claims and softening a third:
  - New `scripts/claim_check.py`: ties each figure to its unit and market and flags figures missing, added or changed in unit, figures moved to another market, flipped comparisons, and hedges lost or added. Tested on the mining run: it caught the invented rank, every points-to-% change, the dropped 7.7 and 1998, the invented "22 years", and two of the three drifts; it does not read meaning.
  - New `references/claim-audit.md`: the brief for an independent claim audit by a fresh subagent that sees only the two texts, splitting the draft into atomic claims and labelling each matched, changed or missing, with a severity.
  - Humanized mode is now H1 to H7: H2 screens the superstealth output with claim_check, H3 fixes the flags in the Massif edit, H4 runs claim_check and the independent audit on the edited text and fixes what they find, and the score block reports the audit counts.
- Decision (Will, 2026-12-05): use Rephrasy only on request.

## 1.1.0 (2026-12-05)

- Every output now runs through a fixed pipeline: voice draft, Rephrasy `superstealth` (`humanize_text`, always on), a figures check against the preservation report, a Massif edit of the humanized text, a second style check, then one Pangram 4.1 check (`check_for_ai`, `model="pangram-4.1"`, segments on) used as a map of where Will's own rewrite will move the score most, not as a gate.
- New "Edit tiers" section: light (mechanical fixes only), medium (default: mechanical fixes plus rewording of openings, concessions, verdicts and first-person judgments, and paragraph structure; evidence sentences left as humanized), full (free rewrite).
- Output is now the prose plus a short score block (Pangram result, the 3 to 5 most AI-like passages, tier used, Rephrasy credits left).
- Detection guidance changed: the blanket ban on humanizers is lifted for superstealth on Will's testing against Pangram; hand-made tricks (typos, homoglyphs, synonym swaps, round-trip translation) stay banned. `references/ai-traits-and-detection.md` notes the exception.
- Decision (Will, 2026-12-05): the goal is a good score that his own editing takes higher, not a clean Pangram pass from Claude alone.

## 1.0.2 (2026-11-01)

- The style-check invocation in SKILL.md no longer hardcodes a machine path. It names the skill folder generically and gives the plugin location (`${CLAUDE_PLUGIN_ROOT}/skills/massif-voice`) so the same file works as a direct install, as a Claude app upload, and inside the massif-house-style plugin.

## 1.0.1 (2026-11-01)

- Shortened the frontmatter description to under 1,024 characters so the skill packages for the Claude app (claude.ai), which enforces that limit. Triggers unchanged.

## 1.0.0 (2026-11-01)

First release of the corpus-built skill, replacing the rule-based massif-voice skill of 2026-08 to 2026-10.

Built from 42 published Massif Capital pieces (37 quarterly letters Q4 2016 to Q2 2026, 4 working papers and investment reports from 2026; 210,798 words, 9,122 sentences). Informed by "How AI Writes: A Critical Literature Review of Linguistic and Stylistic Traits" and the Pangram 4 Technical Report (Glickenhaus et al., 2026).

Contents:

- `SKILL.md`: workflow, input classification, three registers (letter, paper, personal), ten rules that most separate Will's prose from machine prose, a "Manufactured cleverness" section, the strip list, detection guidance, coordination notes.
- `references/voice-profile.md`: measured distribution (sentence length deciles, paragraph lengths, punctuation and stance rates) and the habits behind them, with verbatim examples.
- `references/ai-traits-and-detection.md`: what the literature review and the Pangram 4 report found, and what each finding implies.
- `references/exemplars.md`: verbatim passages by job (performance opening, admission of error, thesis opening, verdict, footnote, heading).
- `scripts/style_check.py`: measures a draft against the corpus profile; `--register personal` for posts and emails; `--corpus DIR` to recompute targets.
- `evals/`: three test cases in `claude plugin eval` layout (AI copper draft rewrite, Will's Enovix notes to a letter section, LinkedIn reaction to an FT article).

Decisions taken during review (three evaluation rounds, 2026-11-01):

- Hedging is sparse by design: first-person claim verbs ("we believe") stay, explicit hedges are capped at about one per section. Will's review: "I dont like that many personal hedges."
- The construction "we may be early, but we are not wrong" is retired in all forms and paraphrases at Will's request, although it appears in his past letters.
- Rhetorical gadgets (reveal clauses, self-commenting sentences, echo constructions, negative-definition zingers, semicolon-joined quips, dramatic one-line paragraphs) are struck on sight; each was flagged by Will in a test draft as obviously machine-written.
- Personal register (LinkedIn, email) is casual and plain, not a letter paragraph.
- Contraction target corrected from 12.4% to 1.7% of sentences after the first measurement was found to count possessives.
- "robust", "landscape", "comprehensive", "crucial" and "nuanced" removed from the strike list because Will uses them at roughly one per letter.

Dropped from the earlier skill: the opt-in Commentary Register (Grant toolkit) and the blader/humanizer-derived word list as a primary mechanism.
