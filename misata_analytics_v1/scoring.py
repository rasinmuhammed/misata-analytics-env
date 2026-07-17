"""Programmatic answer scoring, factored out of the reward for unit testing.

Mirrors the comparison rules of the pack's own verify.py: strings compare
exactly, numerics compare after rounding to the question's declared decimals.
"""

from __future__ import annotations

import re
from typing import Any, Optional

_NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
_FINAL_RE = re.compile(r"final answer\s*[:\-]\s*(.+)", re.IGNORECASE)


def extract_answer(reply: str, lenient: bool = True) -> str:
    """Pull the answer out of a model reply.

    Strict contract: the reply's last non-empty line is the answer. Lenient
    mode additionally honours a "Final answer: X" line anywhere and, failing
    that, falls back to the last number in the reply.
    """
    text = (reply or "").strip()
    if not text:
        return ""
    if lenient:
        m = _FINAL_RE.search(text)
        if m:
            return m.group(1).strip().rstrip(".")
    last_line = text.splitlines()[-1].strip().rstrip(".")
    if lenient and not _NUM_RE.search(last_line):
        nums = _NUM_RE.findall(text)
        if nums:
            return nums[-1]
    return last_line


def _to_float(value: Any) -> Optional[float]:
    try:
        return float(str(value).replace(",", "").replace("$", "").strip())
    except (TypeError, ValueError):
        return None


def score_reply(
    reply: str,
    expected: Any,
    answer_type: str,
    round_decimals: int = 0,
    lenient: bool = True,
) -> float:
    candidate = extract_answer(reply, lenient=lenient)
    if answer_type == "string":
        return float(candidate.strip().strip("'\"").lower() == str(expected).strip().lower())
    observed = _to_float(candidate)
    if observed is None and lenient:
        # Prose reply like "The total is 1,234.50 dollars": take its last number.
        nums = _NUM_RE.findall(reply or "")
        observed = _to_float(nums[-1]) if nums else None
    target = _to_float(expected)
    if observed is None or target is None:
        return 0.0
    return float(
        abs(round(observed, round_decimals) - round(target, round_decimals)) < 1e-9
    )
