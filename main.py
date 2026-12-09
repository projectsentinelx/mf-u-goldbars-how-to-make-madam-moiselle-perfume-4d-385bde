#!/usr/bin/env python3
"""How to Make Madam Moiselle Perfume - DIY at-home recipe entry.

The competition harness (program/v1) runs this program with no network and
reads exactly one artifact: /output/entry.txt. That file must be UTF-8 text of
1 to 280 characters, not only white space. The judge then compares that text
against other entries two at a time, weighing fidelity to the published scent
notes first, then how followable the steps are, then safety and clarity.

So the whole entry is the string below: a complete drop-by-drop formula that
walks the published pyramid (top / heart / base), states the carrier volume and
the maceration time, and closes on the two safety steps a home perfumer must
not skip.
"""

import os
import sys
import tempfile

# 10 ml of ethanol carries 30 drops (a 15% extrait strength), and the drops are
# split 8 top / 10 heart / 12 base, the base-weighted pyramid a warm floral
# oriental needs: bright citrus lifts the rose and jasmine, patchouli, tonka and
# opoponax settle the drydown. The counts sum to exactly 30.
RECIPE = (
    "Madam Moiselle: 10 ml ethanol, 30 drops - top orange 3, mandarin 2, "
    "bergamot 2, orange blossom 1; heart Turkish rose 4, jasmine 3, ylang 2, "
    "mimosa 1; base patchouli 3, white musk 3, vanilla 2, vetiver 1, tonka 2, "
    "opoponax 1. Macerate 4 weeks dark, filter; patch-test, no eyes/sun."
)

# Absolute maximum the sealed gate accepts, in characters.
LIMIT = 280

# The published profile, used only to self-check that no note was dropped.
NOTES = (
    "orange", "mandarin", "bergamot", "orange blossom",
    "rose", "jasmine", "ylang", "mimosa",
    "patchouli", "white musk", "vanilla", "vetiver", "tonka", "opoponax",
)


def check_entry(text):
    """Raise ValueError unless the text passes the competition's gate as read."""
    if not text.strip():
        raise ValueError("entry is only white space")
    if len(text) > LIMIT:
        raise ValueError("entry is %d characters, over the %d cap" % (len(text), LIMIT))
    if len(text.encode("utf-8")) != len(text):
        raise ValueError("entry is not pure ASCII: its byte count would drift from its character count")
    missing = [note for note in NOTES if note not in text]
    if missing:
        raise ValueError("entry drops published notes: %s" % ", ".join(missing))


def write_entry(text, out_dir):
    """Write the text atomically to <out_dir>/entry.txt and return the path."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Write beside the target, then replace: a half-written artifact can never
    # be read by the grader, and a rerun always leaves the same bytes.
    handle, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as out:
            out.write(text)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return path


def main():
    text = RECIPE
    try:
        check_entry(text)
    except ValueError as problem:
        sys.exit("recipe breaks the gate: %s" % problem)

    # The sandbox provides /output; a local run does not, so fall back to a
    # directory beside this file (git-ignored) and never let it leak into git.
    for out_dir in ("/output", os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")):
        try:
            path = write_entry(text, out_dir)
        except OSError:
            continue
        with open(path, "r", encoding="utf-8", newline="") as handle:
            if handle.read() == text:
                return 0
    sys.exit("could not write a verifiable entry.txt")


if __name__ == "__main__":
    sys.exit(main())
