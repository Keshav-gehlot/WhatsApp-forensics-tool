"""Scoring rules for the validation method in docs/paper (Section "Metrics").

Ground truth (GT) is a list of dicts with a unique ``marker`` and the fields
``text``, ``sender``, ``chat`` and ``ts`` (Unix seconds). A tool's output is a
list of reports in the order the tool lists them; each report may carry a
``marker`` (or None), the same fields, and ``inconclusive=True``.

Matching (paper rules): a conclusive report whose marker names an unmatched GT
record is an *exact* match if text, sender, chat and ts (to the second) all
agree, otherwise *partial*. A further report of an already matched record is a
*duplicate*; a report that names no GT record is a *false recovery*.

Decisions not fixed by the paper text, made here and stated so they can be
checked: precision, duplicate rate and false-discovery rate use conclusive
reports as the denominator; a GT record is *inconclusive* when it received an
inconclusive report and no conclusive match; conditional accuracy is exact
matches over GT records that received a conclusive match; unconditional
accuracy counts inconclusive as a miss and equals exact recall.

Standard library only, so it runs wherever the tool's tests run.
"""
from __future__ import annotations

import math
import random

FIELDS = ("text", "sender", "chat", "ts")


def match(gt: list[dict], reports: list[dict]) -> dict:
    by_marker = {g["marker"]: g for g in gt}
    if len(by_marker) != len(gt):
        raise ValueError("ground-truth markers must be unique")
    matched = {}          # marker -> (kind, report)
    order = []            # GT markers in the order the tool first reported them
    inconclusive = set()
    dup = false = conclusive = 0
    for r in reports:
        m = r.get("marker")
        if r.get("inconclusive"):
            if m in by_marker:
                inconclusive.add(m)
            continue
        conclusive += 1
        if m not in by_marker:
            false += 1
        elif m in matched:
            dup += 1
        else:
            g = by_marker[m]
            kind = "exact" if all(r.get(f) == g[f] for f in FIELDS) else "partial"
            matched[m] = (kind, r)
            order.append(m)
    return {"by_marker": by_marker, "matched": matched, "order": order,
            "inconclusive": inconclusive - set(matched), "duplicates": dup,
            "false": false, "conclusive": conclusive, "n_gt": len(gt)}


def kendall_distance(gt_by_marker: dict, order: list) -> tuple[float | None, int]:
    """Normalised Kendall tau distance of the reported order against GT time.
    Pairs tied in GT are excluded; returns (distance or None, tied pair count)."""
    pos = {m: i for i, m in enumerate(order)}
    ms = list(order)
    discordant = pairs = ties = 0
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            a, b = gt_by_marker[ms[i]]["ts"], gt_by_marker[ms[j]]["ts"]
            if a == b:
                ties += 1
                continue
            pairs += 1
            if (a < b) != (pos[ms[i]] < pos[ms[j]]):
                discordant += 1
    return (discordant / pairs if pairs else None), ties


def score(gt: list[dict], reports: list[dict]) -> dict:
    m = match(gt, reports)
    n, c = m["n_gt"], m["conclusive"]
    kinds = [k for k, _ in m["matched"].values()]
    exact, partial = kinds.count("exact"), kinds.count("partial")
    hit = exact + partial

    def ratio(a, b):
        return a / b if b else None

    field_acc = {f: ratio(sum(r.get(f) == m["by_marker"][mk][f]
                              for mk, (_, r) in m["matched"].items()), hit)
                 for f in FIELDS}
    kd, ties = kendall_distance(m["by_marker"], m["order"])
    return {
        "n_gt": n, "conclusive_reports": c,
        "exact": exact, "partial": partial,
        "duplicates": m["duplicates"], "false_recoveries": m["false"],
        "inconclusive": len(m["inconclusive"]),
        "recall_exact": ratio(exact, n),
        "recall_with_partial": ratio(hit, n),
        "precision_exact": ratio(exact, c),
        "precision_with_partial": ratio(hit, c),
        "duplicate_rate": ratio(m["duplicates"], c),
        "false_discovery_rate": ratio(m["false"], c),
        "field_accuracy": field_acc,
        "kendall_distance": kd, "kendall_tied_pairs": ties,
        "inconclusive_coverage": ratio(len(m["inconclusive"]), n),
        "accuracy_conditional": ratio(exact, hit),
        "accuracy_unconditional": ratio(exact, n),
    }


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson score interval for k successes in n trials (95% by default)."""
    if n <= 0:
        raise ValueError("n must be positive")
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def cluster_bootstrap(runs: list[tuple[int, int]], reps: int = 10000,
                      seed: int = 0, level: float = 0.95) -> tuple[float, float]:
    """Percentile interval for a pooled proportion sum(k)/sum(n), resampling
    runs (the independent replicates) with replacement."""
    if len(runs) < 2:
        raise ValueError("need at least two runs")
    rng = random.Random(seed)
    stats = []
    for _ in range(reps):
        s = [runs[rng.randrange(len(runs))] for _ in runs]
        den = sum(n for _, n in s)
        if den:
            stats.append(sum(k for k, _ in s) / den)
    stats.sort()
    lo = stats[int((1 - level) / 2 * len(stats))]
    hi = stats[min(len(stats) - 1, int((1 + level) / 2 * len(stats)))]
    return lo, hi
