"""Append-only instrumentation for Path B.

This exists so the question 'does automated prospecting earn its complexity?'
is answered with data. If the promotion rate stays near zero across fifty
passages, delete prospect.py rather than defending it.

The spec is explicit that near-zero promotion must be stated honestly in
coverage output rather than hidden - verdict() exists for exactly that.
"""

import json
from pathlib import Path

DELETE_THRESHOLD_RUNS = 50
DELETE_THRESHOLD_RATE = 0.02


def record(path: Path, entry: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def summarize(path: Path) -> dict:
    path = Path(path)
    if not path.exists():
        return {"runs": 0, "candidates": 0, "promoted": 0, "promotion_rate": 0.0}

    runs = candidates = promoted = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        runs += 1
        candidates += entry.get("candidates", 0)
        promoted += entry.get("promoted", 0)

    return {
        "runs": runs,
        "candidates": candidates,
        "promoted": promoted,
        "promotion_rate": round(promoted / candidates, 4) if candidates else 0.0,
    }


def verdict(summary: dict) -> str:
    """An honest sentence about what the log shows. Never flattering."""
    if summary["runs"] == 0:
        return "No prospecting runs recorded yet; Path B's value is unmeasured."

    if summary["promoted"] == 0:
        detail = (
            f"{summary['runs']} runs, {summary['candidates']} candidates, "
            "zero promotions."
        )
    else:
        detail = (
            f"{summary['runs']} runs, {summary['candidates']} candidates, "
            f"{summary['promoted']} promoted "
            f"({summary['promotion_rate']:.1%})."
        )

    if (
        summary["runs"] >= DELETE_THRESHOLD_RUNS
        and summary["promotion_rate"] < DELETE_THRESHOLD_RATE
    ):
        detail += (
            " Promotion rate is near zero at scale: per the Bridge spec, "
            "Path B should be deleted rather than defended."
        )
    elif summary["promoted"] == 0:
        detail += " No proposal has ever been promoted by a human."

    return detail
