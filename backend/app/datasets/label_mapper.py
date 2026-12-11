"""Map campaign-specific Galaxy Zoo columns onto shared soft targets.

Vote fractions are soft targets. A row is masked when the question has too few
votes, the fraction is missing, or the artifact/problem answer dominates.
Campaigns that never asked a question stay masked. Nothing here invents a label.
"""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np

TASKS = ("smooth_featured", "edge_on", "spiral", "bar", "merger")

_SMOOTH_ANSWER = re.compile(
    r"^(?P<qid>smooth-or-featured-[A-Za-z0-9]+)_"
    r"(?P<answer>smooth|featured-or-disk|features|artifact|problem)_fraction$"
)
_EDGE = re.compile(r"^(?P<qid>disk-edge-on-[A-Za-z0-9]+)_(?P<answer>yes|no)_fraction$")
_SPIRAL = re.compile(r"^(?P<qid>has-spiral-arms-[A-Za-z0-9]+)_(?P<answer>yes|no)_fraction$")
_BAR = re.compile(
    r"^(?P<qid>bar-[A-Za-z0-9]+)_(?P<answer>yes|no|strong|weak)_fraction$"
)
_MERGER = re.compile(
    r"^(?P<qid>merging-[A-Za-z0-9]+)_"
    r"(?P<answer>merger|both|neither|none|tidal-debris|minor-disturbance|major-disturbance)_fraction$"
)


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    try:
        number = float(value)
    except (TypeError, ValueError):
        return True
    return math.isnan(number)


def _float(value: Any) -> float | None:
    if _is_missing(value):
        return None
    return float(value)


def _votes(row: dict[str, Any], qid: str) -> int | None:
    value = _float(row.get(f"{qid}_total-votes"))
    if value is None:
        return None
    return int(value)


def _group(columns: list[str], pattern: re.Pattern[str]) -> dict[str, dict[str, str]]:
    grouped: dict[str, dict[str, str]] = {}
    for name in columns:
        match = pattern.match(name)
        if not match:
            continue
        grouped.setdefault(match.group("qid"), {})[match.group("answer")] = name
    return grouped


def _choose_qid(row: dict[str, Any], grouped: dict[str, dict[str, str]]) -> str | None:
    best_qid = None
    best_votes = -1
    for qid in grouped:
        votes = _votes(row, qid)
        score = votes if votes is not None else -1
        if score > best_votes:
            best_votes = score
            best_qid = qid
    return best_qid


def _blank() -> dict[str, dict[str, float | int | str | None]]:
    payload: dict[str, dict[str, float | int | str | None]] = {}
    for task in TASKS:
        payload[task] = {
            "target": None,
            "mask": 0.0,
            "votes": None,
            "question": None,
        }
    return payload


def map_vote_row(
    row: dict[str, Any],
    columns: list[str] | None = None,
    min_votes: int = 5,
    artifact_max_fraction: float = 0.5,
) -> dict[str, dict[str, float | int | str | None]]:
    """Return soft targets in [0, 1] and masks in {0, 1} for each canonical task."""

    names = columns if columns is not None else list(row.keys())
    mapped = _blank()

    smooth_groups = _group(names, _SMOOTH_ANSWER)
    qid = _choose_qid(row, smooth_groups)
    if qid is not None:
        answers = smooth_groups[qid]
        smooth = _float(row.get(answers.get("smooth", "")))
        featured_name = answers.get("featured-or-disk") or answers.get("features")
        featured = _float(row.get(featured_name, None)) if featured_name else None
        artifact_name = answers.get("artifact") or answers.get("problem")
        artifact = _float(row.get(artifact_name, None)) if artifact_name else None
        votes = _votes(row, qid)
        usable = (
            smooth is not None
            and featured is not None
            and votes is not None
            and votes >= min_votes
            and (artifact is None or artifact < artifact_max_fraction)
        )
        denom = 0.0 if smooth is None or featured is None else smooth + featured
        if usable and denom > 1e-6:
            mapped["smooth_featured"] = {
                "target": featured / denom,
                "mask": 1.0,
                "votes": votes,
                "question": qid,
            }

    edge_groups = _group(names, _EDGE)
    eqid = _choose_qid(row, edge_groups)
    if eqid is not None:
        yes = _float(row.get(edge_groups[eqid].get("yes", "")))
        votes = _votes(row, eqid)
        if yes is not None and votes is not None and votes >= min_votes:
            mapped["edge_on"] = {
                "target": min(max(yes, 0.0), 1.0),
                "mask": 1.0,
                "votes": votes,
                "question": eqid,
            }

    spiral_groups = _group(names, _SPIRAL)
    sqid = _choose_qid(row, spiral_groups)
    if sqid is not None:
        yes = _float(row.get(spiral_groups[sqid].get("yes", "")))
        votes = _votes(row, sqid)
        if yes is not None and votes is not None and votes >= min_votes:
            mapped["spiral"] = {
                "target": min(max(yes, 0.0), 1.0),
                "mask": 1.0,
                "votes": votes,
                "question": sqid,
            }

    bar_groups = _group(names, _BAR)
    bqid = _choose_qid(row, bar_groups)
    if bqid is not None:
        answers = bar_groups[bqid]
        votes = _votes(row, bqid)
        target = None
        if "yes" in answers:
            target = _float(row.get(answers["yes"]))
        elif "strong" in answers or "weak" in answers:
            strong = _float(row.get(answers.get("strong", ""))) or 0.0
            weak = _float(row.get(answers.get("weak", ""))) or 0.0
            if "strong" in answers or "weak" in answers:
                target = min(max(strong + weak, 0.0), 1.0)
        if target is not None and votes is not None and votes >= min_votes:
            mapped["bar"] = {
                "target": target,
                "mask": 1.0,
                "votes": votes,
                "question": bqid,
            }

    merger_groups = _group(names, _MERGER)
    mqid = _choose_qid(row, merger_groups)
    if mqid is not None:
        answers = merger_groups[mqid]
        votes = _votes(row, mqid)
        parts = []
        for answer, column in answers.items():
            value = _float(row.get(column))
            if value is not None:
                parts.append((answer, value))
        if votes is not None and votes >= min_votes and parts:
            positive = 0.0
            total = 0.0
            for answer, value in parts:
                total += value
                if answer in {"merger", "both"}:
                    positive += value
            if total > 1e-6:
                mapped["merger"] = {
                    "target": positive / total,
                    "mask": 1.0,
                    "votes": votes,
                    "question": mqid,
                }
    return mapped


def available_tasks(columns: list[str]) -> list[str]:
    """Tasks that have at least one matching column. Does not imply every row is labelled."""

    probe = {name: 1.0 for name in columns if name.endswith("_fraction")}
    for name in columns:
        if name.endswith("_total-votes"):
            probe[name] = 100
    mapped = map_vote_row(probe, columns, min_votes=1, artifact_max_fraction=1.1)
    return [task for task, payload in mapped.items() if payload["mask"] == 1.0]


def hard_label(target: float | None, mask: float) -> int | None:
    if mask < 0.5 or target is None or (isinstance(target, float) and np.isnan(target)):
        return None
    return 1 if float(target) >= 0.5 else 0
