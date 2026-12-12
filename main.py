#!/usr/bin/env python3
"""One-line excuse: it works on my machine, and here is the confession.

The excuse claims the author whispered a polite word to the laptop a
certain number of times in the comments before running the code. That
number is not typed in by hand: this program counts the word in its own
comment lines every time it runs, so the claim stays true even if the
comments are edited later.
"""

import os
import re
import sys
from pathlib import Path

# please keep this deterministic: no clock, no network, no randomness.
# please do not add an environment lookup that changes the wording.
POLITE_WORD = "please"
MAX_LINE_LENGTH = 180


def own_source() -> str:
    """Return this file's own source text.

    Reading __file__ works when the grader copies the program elsewhere
    and runs it from an unrelated working directory, which a relative
    path would not survive.
    """
    return Path(__file__).resolve().read_text(encoding="utf-8")


def count_whispers(source: str) -> int:
    """Count the polite word in comment lines only.

    # please count only comment lines, never the excuse template itself,
    # or the count would include the quoted word in the printed line.
    """
    total = 0
    pattern = re.compile(r"\b" + POLITE_WORD + r"\b", re.IGNORECASE)
    for raw_line in source.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("#"):
            total += len(pattern.findall(stripped))
    return total


def build_line(whispers: int) -> str:
    """Build the single excuse sentence around the counted number."""
    # please keep the excuse under the length cap and in one sentence,
    # with the counted detail woven in rather than listed as statistics.
    line = (
        "It works on mine because I whispered 'please' to this laptop "
        f"{whispers} times in the comments before daring to run it; "
        "you just pressed run like you owned the place."
    )
    return line


def check_line(line: str, whispers: int) -> None:
    """Fail loudly in development if the line ever breaks its promises."""
    if "\n" in line or "\r" in line:
        raise ValueError("the excuse must be exactly one line")
    if len(line) >= MAX_LINE_LENGTH:
        raise ValueError(f"the excuse is {len(line)} characters, too long")
    if str(whispers) not in line:
        raise ValueError("the counted number is missing from the excuse")
    if whispers <= 0:
        raise ValueError("no whispers counted; the confession would be false")


def output_targets() -> list[Path]:
    """Return where entry.txt should be written, best option first."""
    # please write entry.txt into MAKEFUN_OUTPUT_DIR when the grader sets
    # it, and fall back to beside this file for a plain local run.
    targets: list[Path] = []
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        targets.append(Path(output_dir) / "entry.txt")
    targets.append(Path(__file__).resolve().parent / "entry.txt")
    targets.append(Path.cwd() / "entry.txt")
    # De-duplicate while keeping the priority order.
    seen: set[Path] = set()
    unique: list[Path] = []
    for target in targets:
        if target not in seen:
            seen.add(target)
            unique.append(target)
    return unique


def write_entry(line: str) -> bool:
    """Write the line to the first writable target; never crash on this."""
    # please leave the fallback quiet: a read-only directory (the grader
    # may run as nobody from /) must not stop the line being printed.
    for target in output_targets():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(line + "\n", encoding="utf-8")
            return True
        except OSError:
            continue
    return False


def self_test() -> int:
    """Verify the counted claim and the one-line promise, then report."""
    source = own_source()
    whispers = count_whispers(source)
    line = build_line(whispers)
    check_line(line, whispers)
    # The template quotes the polite word once in code, not in a comment,
    # so the comment count must stay below the whole-file count.
    whole_file = len(re.findall(r"\b" + POLITE_WORD + r"\b", source, re.I))
    if not 0 < whispers < whole_file:
        raise ValueError("comment count does not look like a real subset")
    if build_line(whispers) != line:
        raise ValueError("building the line twice gave different results")
    print(f"self-test ok: {whispers} whispers, {len(line)} characters")
    print(line)
    return 0


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        return self_test()
    whispers = count_whispers(own_source())
    line = build_line(whispers)
    check_line(line, whispers)
    write_entry(line)
    # please print exactly one line, whatever happened to entry.txt.
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
