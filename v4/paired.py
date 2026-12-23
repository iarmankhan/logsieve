"""Aggregate complete paired rows and resample source repositories."""

import csv
import sys
from collections import defaultdict

import numpy as np

METHODS = ("v4", "tail", "hybrid-v2", "hybrid-v3", "grep", "rules", "v3", "headroom")


def bootstrap(cluster, repetitions):
    counts = np.bincount(cluster)
    rng = np.random.default_rng(42)
    samples = rng.integers(len(counts), size=(repetitions, len(counts)))
    denominators = counts[samples].sum(axis=1)

    def interval(delta, alpha):
        sums = np.bincount(cluster, weights=delta)
        boot = sums[samples].sum(axis=1) / denominators
        return np.quantile(boot, [alpha / 2, 1 - alpha / 2])

    return interval


def summarize(rows, label, expected):
    by_method = defaultdict(dict)
    for row in rows:
        key = row["case"]
        if key in by_method[row["method"]] or key not in expected:
            raise ValueError(f"Unknown or duplicate case {key}")
        by_method[row["method"]][key] = row
    if set(by_method) != set(METHODS) or any(
        set(m) != set(expected) for m in by_method.values()
    ):
        raise ValueError("Incomplete panel")
    repositories, cluster = np.unique(
        [expected[i].lower() for i in expected], return_inverse=True
    )
    interval = bootstrap(cluster, 50000)
    print(label, len(expected), "cases", len(repositories), "repositories")
    for method in METHODS:
        selected = [by_method[method][i] for i in expected]
        hits = np.array([int(r["hit"]) for r in selected])
        recall = np.array([float(r["recall"]) for r in selected])
        tokens = np.array([int(r["tokens"]) for r in selected])
        if not (
            np.all(np.isin(hits, [0, 1]))
            and np.all(tokens >= 0)
            and np.all((0 <= recall) & (recall <= 1))
        ):
            raise ValueError("Invalid metric")
        print(
            method, hits.sum(), f"{recall.mean():.5f}", f"{tokens.mean():.2f}", end=" "
        )
        if method == "v4":
            reference, budget = hits, tokens.sum()
            print()
            continue
        delta = reference - hits
        alpha = 0.05 if method == "tail" and label == "gpt-5.4-mini" else 0.05 / 13
        lo, hi = interval(delta, alpha)
        print(
            f"delta {delta.mean():+.5f} [{lo:+.5f}, {hi:+.5f}]",
            "token condition",
            bool(budget <= tokens.sum()),
        )


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        ids = list(csv.DictReader(f))
    expected = {r["case"]: r["repo"] for r in ids}
    if not expected or len(expected) != len(ids):
        raise ValueError("Empty or duplicated cases")
    with open(sys.argv[2]) as f:
        data = list(csv.DictReader(f))
    labels = {r["family"] for r in data}
    if not labels or labels - {"gpt-5.4-mini", "claude-sonnet-4-6"}:
        raise ValueError("Missing or unknown debugger")
    for label in sorted(labels):
        summarize((r for r in data if r["family"] == label), label, expected)
