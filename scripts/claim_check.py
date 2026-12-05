#!/usr/bin/env python3
"""Compare a humanized text against the voice draft it came from.

Usage:
    uv run scripts/claim_check.py <draft.md> <final.md> [--json]

The draft is the step 5 voice draft; the final is the text after the humanizer
and the Massif edit. Both are plain text or Markdown with paragraphs separated
by blank lines. Headings (lines starting with #) are ignored.

For every aligned pair of paragraphs it reports:
  - figures: each number with its unit (%, points, months, rank, ...), flagged
    when it is missing or added, or when its explicit unit changed (points to
    %). A figure with no unit written next to it ("1.2 in Japan") matches the
    same value with any unit. Years are compared as a set.
  - binding: the markets named in the sentence that holds a figure, flagged
    when the draft and the final share none of them (a figure moved to the
    wrong market).
  - direction: words that say which way a comparison went (beat, lagged,
    better, worse, ...), flagged when the paragraph's balance flips sign.
  - certainty: hedges lost or added (we understand, can be, roughly, close
    to, ...) and absolute words added (always, never, every, clearly, ...).

It is a screen, not a verdict. The figure checks are reliable; binding,
direction and certainty flags are prompts to reread the sentence, and some
will be false alarms when a sentence was legitimately restructured. It does
not check meaning; that is the independent claim audit (SKILL.md step H2).

No third-party dependencies.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter

# "one" is left out: it is usually a pronoun ("the one that began that March").
WORD_NUMS = {
    "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
    "thirteen": "13", "fourteen": "14", "fifteen": "15", "sixteen": "16",
    "seventeen": "17", "eighteen": "18", "nineteen": "19", "twenty": "20",
    "thirty": "30", "forty": "40", "fifty": "50",
}
UNIT_WORDS = {
    "%": "%", "percent": "%", "per cent": "%",
    "point": "points", "points": "points", "pts": "points", "pt": "points",
    "percentage points": "points", "bp": "bp", "bps": "bp", "basis points": "bp",
    "month": "months", "months": "months", "year": "years", "years": "years",
    "week": "weeks", "weeks": "weeks", "day": "days", "days": "days",
    "x": "x", "million": "mn", "mn": "mn", "billion": "bn", "bn": "bn",
}
MARKETS = [
    (r"\bCanad(?:a|ian)\b|\bTSX\b", "Canada"),
    (r"\bU\.?S\.?\b|\bUnited States\b|\bS&P 500\b|\bUSA\b", "US"),
    (r"\bU\.?K\.?\b|\bUnited Kingdom\b|\bBritish\b", "UK"),
    (r"\bEurope(?:an)?\b|\bSTOXX\b", "Europe"),
    (r"\bJapan(?:ese)?\b|\bTOPIX\b", "Japan"),
    (r"\bemerging[- ]markets?\b|\bEM\b", "EM"),
]
UP = r"\b(beat|beats|outperform\w*|ahead|better|held up|gain\w*|rose|higher|above|faster|stronger|protect\w*)\b"
DOWN = r"\b(lag\w*|underperform\w*|behind|worse|trail\w*|fell further|weaker|lower|below|slower|poorly|hurt)\b"
HEDGES = r"\b(we understand|as we understand|can be|could be|may|might|roughly|about|approximately|around|likely|unlikely|perhaps|probably|we suspect|admittedly|have not tested|not tested|seems?|appears?|suggests?|close to|nearly|almost|largely|mostly|generally)\b"
ABSOLUTES = r"\b(always|never|every|entirely|completely|certainly|clearly|obviously|without exception|in all cases|invariably)\b"

NUM_RE = re.compile(
    r"(?<![\w.])(-?\$?\d+(?:,\d{3})*(?:\.\d+)?)(?:-(\d{2,4}))?"
    r"(st|nd|rd|th|%|x\b|bn\b|mn\b)?"
    r"(?:\s*(percentage points|basis points|per cent|percent|points?|pts?|bps?|months?|years?|weeks?|days?|million|billion)\b)?",
    re.IGNORECASE,
)
SPELLED_RE = re.compile(r"\b(" + "|".join(WORD_NUMS) + r")\b", re.IGNORECASE)


def paragraphs(text: str) -> list[str]:
    out = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if block and not block.startswith("#"):
            out.append(" ".join(block.split()))
    return out


def sentences(par: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.;:?!])\s+(?=[A-Z0-9(])", par) if s]


def figures(par: str) -> list[tuple[str, str, frozenset]]:
    """(value, unit, markets named in the sentence) for each figure."""
    par = SPELLED_RE.sub(lambda m: WORD_NUMS[m.group(0).lower()], par)
    out = []
    for sent in sentences(par):
        markets = frozenset(name for rx, name in MARKETS if re.search(rx, sent))
        found = []
        for m in NUM_RE.finditer(sent):
            value, range_end, suffix, word = m.groups()
            unit = ""
            if suffix:
                s = suffix.lower()
                unit = "rank" if s in ("st", "nd", "rd", "th") else UNIT_WORDS.get(s, s)
            elif word:
                unit = UNIT_WORDS.get(word.lower(), word.lower())
            v = value.replace(",", "")
            if range_end:
                v, unit = f"{v}-{range_end}", unit or "years"
            elif not unit and re.fullmatch(r"(19|20)\d\d", v):
                unit = "year"
            found.append([v, unit, m.start(), m.end()])
        # A unit at the end of a list applies to the list: "1.4, 1.2 and 2.1 points".
        for i in range(len(found) - 2, -1, -1):
            gap = sent[found[i][3]:found[i + 1][2]]
            if not found[i][1] and found[i + 1][1] not in ("", "year") and re.fullmatch(r"\s*(,|and|, and|or|to)\s*", gap):
                found[i][1] = found[i + 1][1]
        out += [(v, u, markets) for v, u, _, _ in found]
    return out


def words(par: str, pattern: str) -> Counter:
    return Counter(m.group(1).lower() for m in re.finditer(pattern, par, re.IGNORECASE))


def align(a: list[str], b: list[str]) -> list[tuple[int, int | None]]:
    if len(a) == len(b):
        return [(i, i) for i in range(len(a))]
    pairs, used = [], set()
    for i, pa in enumerate(a):
        fa = Counter((v, u) for v, u, _ in figures(pa))
        ta = set(re.findall(r"[a-z]{5,}", pa.lower()))
        best, score = None, 0.0
        for j, pb in enumerate(b):
            if j in used:
                continue
            fb = Counter((v, u) for v, u, _ in figures(pb))
            tb = set(re.findall(r"[a-z]{5,}", pb.lower()))
            s = 2 * sum((fa & fb).values()) + 10 * len(ta & tb) / (1 + len(ta | tb))
            if s > score:
                best, score = j, s
        if best is not None:
            used.add(best)
        pairs.append((i, best))
    return pairs


def check_pair(pa: str, pb: str, totals: Counter) -> list[str]:
    flags = []
    fa, fb = figures(pa), figures(pb)
    years = ("year", "years")
    ya = {v for v, u, _ in fa if u in years}
    yb = {v for v, u, _ in fb if u in years}
    ca = Counter((v, u) for v, u, _ in fa if u not in years)
    cb = Counter((v, u) for v, u, _ in fb if u not in years)
    totals["figures"] += sum(ca.values()) + len(ya)
    matched = ca & cb
    missing, added = ca - cb, cb - ca
    # A unitless figure on either side matches the same value with any unit.
    for key in list(missing):
        while missing[key] > 0:
            cands = [k for k in added if k[0] == key[0] and added[k] > 0 and (not key[1] or not k[1])]
            if not cands:
                break
            missing[key] -= 1
            added[cands[0]] -= 1
            matched[key] += 1
    missing, added = +missing, +added
    # Same value, two different explicit units: a unit change.
    for key in list(missing):
        while missing[key] > 0:
            cands = [k for k in added if k[0] == key[0] and added[k] > 0]
            if not cands:
                break
            flags.append(f"UNIT CHANGED: {key[0]} {key[1]} -> {cands[0][0]} {cands[0][1]}")
            missing[key] -= 1
            added[cands[0]] -= 1
    missing, added = +missing, +added
    totals["figures_matched"] += sum(matched.values()) + len(ya & yb)
    for (v, u), n in missing.items():
        flags.append(f"FIGURE MISSING: {v} {u}".rstrip() + (f" (x{n})" if n > 1 else ""))
    for (v, u), n in added.items():
        flags.append(f"FIGURE ADDED: {v} {u}".rstrip() + (f" (x{n})" if n > 1 else ""))
    flags += [f"YEAR MISSING: {v}" for v in sorted(ya - yb)]
    flags += [f"YEAR ADDED: {v}" for v in sorted(yb - ya)]

    ma, mb = {}, {}
    for v, u, mk in fa:
        ma.setdefault(v, set()).update(mk)
    for v, u, mk in fb:
        mb.setdefault(v, set()).update(mk)
    for v in sorted(ma.keys() & mb.keys()):
        if ma[v] and mb[v] and not (ma[v] & mb[v]) and not re.fullmatch(r"(19|20)\d\d(-\d+)?", v):
            flags.append(f"BINDING: {v} sits with {sorted(ma[v])} in the draft, {sorted(mb[v])} in the final")

    la = sum(words(pa, UP).values()) - sum(words(pa, DOWN).values())
    lb = sum(words(pb, UP).values()) - sum(words(pb, DOWN).values())
    if la * lb < 0:
        flags.append(f"DIRECTION FLIPPED: draft {dict(words(pa, UP) + words(pa, DOWN))}, final {dict(words(pb, UP) + words(pb, DOWN))}")

    ha, hb = words(pa, HEDGES), words(pb, HEDGES)
    if ha - hb:
        flags.append(f"HEDGE LOST: {sorted((ha - hb).keys())}")
    if hb - ha:
        flags.append(f"HEDGE ADDED: {sorted((hb - ha).keys())}")
    xa, xb = words(pa, ABSOLUTES), words(pb, ABSOLUTES)
    if xb - xa:
        flags.append(f"ABSOLUTE ADDED: {sorted((xb - xa).keys())}")
    return flags


def compare(draft: str, final: str) -> dict:
    a, b = paragraphs(draft), paragraphs(final)
    rep = {"paragraphs_draft": len(a), "paragraphs_final": len(b),
           "aligned_by": "position" if len(a) == len(b) else "content", "items": []}
    totals = Counter()
    for i, j in align(a, b):
        flags = check_pair(a[i], b[j] if j is not None else "", totals)
        if j is None:
            flags.insert(0, "NO MATCHING PARAGRAPH IN FINAL")
        totals["flags"] += len(flags)
        rep["items"].append({"draft_paragraph": i + 1, "final_paragraph": None if j is None else j + 1,
                             "opening": a[i][:70], "flags": flags})
    rep["totals"] = dict(totals)
    return rep


def main(argv: list[str]) -> int:
    args = [x for x in argv if not x.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    rep = compare(open(args[0], encoding="utf-8").read(), open(args[1], encoding="utf-8").read())
    if "--json" in argv:
        print(json.dumps(rep, indent=1))
        return 0
    t = rep["totals"]
    print(f"Paragraphs: draft {rep['paragraphs_draft']}, final {rep['paragraphs_final']} (aligned by {rep['aligned_by']})")
    print(f"Figures: {t.get('figures', 0)} in the draft, {t.get('figures_matched', 0)} matched")
    print(f"Flags: {t.get('flags', 0)}\n")
    for it in rep["items"]:
        if it["flags"]:
            print(f"[{it['draft_paragraph']} -> {it['final_paragraph']}] {it['opening']}...")
            for f in it["flags"]:
                print(f"    {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
