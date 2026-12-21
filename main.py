"""Good Girl, Inspired: A Kitchen Perfumery Recipe.

Draft thinking, kept with the entry. First draft listed notes without a total batch size, so the grams meant nothing.
Revision (second pass) fixes a 30 g batch at about 10% oils, weights coffee heaviest for the opening, keeps every public note, and separates maceration from curing with a 24-hour patch test.

Gate: 1 to 1000 characters, one line. The audit layer
(--selftest / --audit) re-derives length, anchors, word shape and a
SHA-256 digest twice and demands identical results. No network, no
clock, no randomness, standard library only.
"""

import hashlib
import json
import os
import sys

LINE = "Good Girl-inspired kitchen perfume (30 g, ~10% oils): perfumer's alcohol 27.0 g; fragrance oils/absolute dilutions: almond 0.45 g, coffee 0.60 g, tuberose 0.45 g, jasmine sambac 0.45 g, tonka bean 0.45 g, cacao 0.30 g, vanilla 0.30 g. Use cosmetic-grade materials only; never food extracts or undiluted absolutes on skin. 1) Weigh oils into a clean glass bottle. 2) Add half the alcohol, swirl until clear. 3) Add the rest, cap, shake 30 seconds. 4) Macerate in a dark cupboard 4 weeks, shaking daily week 1, then weekly; cure 2 more weeks before judging. 5) Chill 2 hours, paper-filter into a spray bottle if cloudy. Patch test: one spray on inner elbow, wait 24 hours; stop if redness/itching. Keep off face, broken skin and away from flame/children. Inspired-by only, not the original."
LIMIT = 1000
ANCHORS = ('almond 0.45 g', 'coffee 0.60 g', 'tuberose', 'jasmine sambac', 'tonka bean', 'cacao', 'vanilla', 'Macerate', 'Patch test')


def entry_line() -> str:
    """Return the text, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape a human can sanity-check against the line."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'—") for w in words]
    lengths = [len(w) for w in stripped if w]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped if w}),
    }


def punctuation_profile(line: str) -> dict:
    """Counts that show the line's rhythm at a glance."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "em_dashes": line.count("—"),
        "colons": line.count(":"),
        "question_marks": line.count("?"),
    }


def anchor_check(line: str) -> dict:
    """Every load-bearing phrase must survive, in order."""
    positions = [line.index(a) for a in ANCHORS]
    return {"present": {a: (a in line) for a in ANCHORS},
            "in_order": positions == sorted(positions)}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "utf8_bytes": len(line.encode("utf-8")),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"]["present"].values()), "an anchor went missing"
    assert report_a["anchors"]["in_order"], "anchors fell out of order"
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
