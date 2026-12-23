"""Recompute the release tables from identifiers and measurements only."""

import csv
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from paired import bootstrap, summarize

ROOT = Path(__file__).parent


def read(name):
    with (ROOT / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def index(rows, column="case"):
    result = {r[column]: r for r in rows}
    if not result or len(result) != len(rows):
        raise ValueError(f"Missing or duplicated {column}")
    return result


def compare(rows, cases, method, baseline, alpha):
    ids = list(cases)
    values = {}
    for arm in (method, baseline):
        block = index([r for r in rows if r["method"] == arm])
        values[arm] = np.array([int(block[k]["hit"]) for k in ids])
        tokens = [int(block[k]["tokens"]) for k in ids]
        print(arm, "hits", values[arm].sum(), "mean tokens", f"{np.mean(tokens):.2f}")
    _, clusters = np.unique([cases[k]["repo"] for k in ids], return_inverse=True)
    delta = values[method] - values[baseline]
    lo, hi = bootstrap(clusters, 50000)(delta, alpha)
    print(
        f"paired difference {100 * delta.mean():+.2f} pp [{100 * lo:+.2f}, {100 * hi:+.2f}]"
    )


def localization():
    cases = index(read("test-cases.csv"))
    visibility = index(read("visibility.csv"))
    if len(cases) != 399 or cases.keys() != visibility.keys():
        raise ValueError("Incomplete cohort")
    print(
        "Changed paths per job",
        Counter(r["changed_count"] for r in visibility.values()),
    )
    repos = {k: v["repo"] for k, v in cases.items()}
    subset = {
        k: r for k, r in cases.items() if not int(visibility[k]["custom_checkout"])
    }
    for label, file, alpha in (
        ("gpt-5.4-mini", "test-gpt.csv", 0.05),
        ("claude-sonnet-4-6", "test-sonnet.csv", 0.05 / 13),
    ):
        rows = read(file)
        if any(r["family"] != label for r in rows):
            raise ValueError("Unexpected debugger")
        summarize(rows, label, repos)
        ref = index([r for r in rows if r["method"] == "v4"])
        tail = index([r for r in rows if r["method"] == "tail"])
        print(
            "Paired v4 minus tail outcomes",
            Counter(int(ref[k]["hit"]) - int(tail[k]["hit"]) for k in cases),
        )
        print(
            "Invalid or oversized",
            Counter((r["method"], r["status"]) for r in rows if r["status"] != "valid"),
        )
        print(
            "Excluding the custom checkout",
            len(subset),
            "jobs",
            len({x["repo"] for x in subset.values()}),
            "repositories",
        )
        compare(rows, subset, "v4", "tail", alpha)

    gpt = read("test-gpt.csv")
    controls = read("controls.csv")
    hits = {(r["case"], r["method"]): int(r["hit"]) for r in gpt}
    print("Visibility in GPT inputs, jobs and hits for v4 and tail")
    groups = defaultdict(list)
    for k, row in visibility.items():
        groups[row["v4"], row["tail"]].append(k)
    for key, ids in sorted(groups.items()):
        print(key, len(ids), *(sum(hits[k, m] for k in ids) for m in ("v4", "tail")))
    for rival in ("tail", "clean200", "budget"):
        print("GPT nominal comparison with", rival)
        totals = {
            m: sum(int(r["tokens"]) for r in gpt + controls if r["method"] == m)
            for m in ("v4", rival)
        }
        print("V4 share of comparator tokens", f"{totals['v4'] / totals[rival]:.2%}")
        compare(gpt + controls, cases, "v4", rival, 0.05)
        cost = {(r["case"], r["method"]): int(r["tokens"]) for r in gpt + controls}
        print(
            "v4 uses more tokens on",
            sum(cost[k, "v4"] > cost[k, rival] for k in cases),
            "jobs",
        )
        print(
            "v4 uses under half on",
            sum(2 * cost[k, "v4"] < cost[k, rival] for k in cases),
            "jobs",
        )


def logdx_intervals(repos):
    groups = {repo: i for i, repo in enumerate(dict.fromkeys(repos))}
    cluster = np.array([groups[repo] for repo in repos])
    return bootstrap(np.arange(len(repos)), 20000), bootstrap(cluster, 20000)


def logdx():
    rows = read("logdx.csv")
    ref = index([r for r in rows if r["method"] == "v4"])
    if len(ref) != 35 or len(rows) != 175:
        raise ValueError("Incomplete LogDx panel")
    repositories = [r["repo"] for r in ref.values()]
    case_ci, repo_ci = logdx_intervals(repositories)
    print("LogDx-CI", len(ref), "jobs", len(set(repositories)), "repositories")
    for method in ("v4", "v3", "hybrid-v2", "hybrid-v3", "tail"):
        block = index([r for r in rows if r["method"] == method])
        if ref.keys() != block.keys() or any(
            ref[k]["repo"] != block[k]["repo"] for k in ref
        ):
            raise ValueError("Mismatched LogDx case")
        for field in ("tokens", "static", "sonnet", "haiku"):
            values = np.array([float(block[k][field]) for k in ref])
            gaps = np.array([float(ref[k][field]) for k in ref]) - values
            print(
                method,
                field,
                f"{values.mean():.5f}",
                "v4 minus method, case and repo intervals",
                " ".join(
                    f"{n:+.5f}"
                    for n in (gaps.mean(), *case_ci(gaps, 0.05), *repo_ci(gaps, 0.05))
                ),
            )
            if field not in ("sonnet", "haiku"):
                continue
            status = field + "_status"
            paired = [ref[k][status] == block[k][status] == "ok" for k in ref]
            if all(paired):
                continue
            case_ok, repo_ok = logdx_intervals(np.array(repositories)[paired])
            delta = gaps[paired]
            print(
                method,
                field,
                "parsed pairs only",
                len(delta),
                "v4 minus method, case and repo intervals",
                " ".join(
                    f"{n:+.4f}"
                    for n in (delta.mean(), *case_ok(delta, 0.05), *repo_ok(delta, 0.05))
                ),
            )


if __name__ == "__main__":
    localization()
    logdx()
    history = index(read("history.csv"))
    print(
        "Historical cases",
        len(history),
        "v3 and tail hits",
        *(sum(int(r[m]) for r in history.values()) for m in ("v3", "tail")),
    )
