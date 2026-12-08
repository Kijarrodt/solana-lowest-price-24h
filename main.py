"""Solana lowest-price call for the next 24 hours.

One line out: a single exact SOL low in USD plus the concrete reason
behind it. The number is a judgement call written down when the entry
was built (SOL spot $58.90, down 2.1% on the day, sliding from $61.15
two days earlier); the program itself runs offline and simply states
that call, then proves the line fits the bounty gate before writing it.

Gate (from the kit): /output/entry.txt must be UTF-8 text, 1 to 180
characters, not only white space.
"""

from __future__ import annotations

import os
import re
import sys

# --- the call ---------------------------------------------------------------
# Spot when the call was written: $58.90 (8 Dec 2026, ~23:55 WIB).
# Two-day slide $61.15 -> $58.93, two straight red days, momentum down.
# The $56 shelf is the last obvious support; once it gives way the next
# resting bids cluster near $55.40, so the low prints just under it.
SPOT_WHEN_WRITTEN_USD = 58.90
SUPPORT_SHELF_USD = 56.00
PREDICTED_LOW_USD = 55.42

REASON_BITS = (
    "breaks the $56 support",
    "after two straight red days",
    "and a lower low",
)

DESTINATION = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 180

PRICE_PATTERN = re.compile(r"\$\d+\.\d{2}")
HEDGE_WORDS = ("maybe", "could", "around", "roughly", "or lower", "or higher",
               "between", "range", "possibly", "might")


def assemble_line() -> str:
    """Join the price and its reason into one tight line."""
    price = f"${PREDICTED_LOW_USD:.2f}"
    reason = " ".join(REASON_BITS)
    return f"{price} \u2014 {reason}."


def gate_ok(line: str) -> list[str]:
    """Return a list of gate failures; empty means the line passes."""
    failures: list[str] = []
    if not line or not line.strip():
        failures.append("line is empty or whitespace only")
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        failures.append(f"length {len(line)} outside {MIN_CHARS}-{MAX_CHARS}")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        failures.append("line is not valid UTF-8 text")
    found = PRICE_PATTERN.findall(line)
    if len(found) != 1:
        failures.append(f"expected exactly one price, found {len(found)}")
    elif found[0] != f"${PREDICTED_LOW_USD:.2f}":
        failures.append(f"price in line {found[0]} != predicted ${PREDICTED_LOW_USD:.2f}")
    # A "lowest price" call only makes sense below both the support shelf
    # it claims to break and the spot it was written against.
    if not PREDICTED_LOW_USD < SUPPORT_SHELF_USD < SPOT_WHEN_WRITTEN_USD:
        failures.append("predicted low is not below support and spot")
    lowered = line.lower()
    for word in HEDGE_WORDS:
        if word in lowered:
            failures.append(f"hedge word present: {word!r}")
    return failures


def publish(line: str) -> None:
    """Write the line with no trailing newline, mode 0644."""
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    with open(DESTINATION, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    os.chmod(DESTINATION, 0o644)


def run() -> int:
    line = assemble_line()
    problems = gate_ok(line)
    if problems:
        for problem in problems:
            print(f"gate failed: {problem}", file=sys.stderr)
        return 1
    publish(line)
    print(f"wrote {len(line)} chars to {DESTINATION}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
