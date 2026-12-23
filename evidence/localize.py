"""Offline repair-study transformations, with no model or network calls.

Use LogDx tools on PYTHONPATH. Work from a private directory containing
cases/<id>/raw.log, hr/<id> and the verified rtk executable. R is the
logsieve checkout. Send only masked contexts to an isolated debugger.
"""

import json
import os
import re
import subprocess
from pathlib import Path

from run_baseline import DEFAULT_GREP_REGEX, baseline_grep, baseline_tail

root = Path(os.environ["R"]).resolve()


def mask(t):
    t = re.sub(r"[\w.%+-]+@[\w.-]+\.[a-zA-Z]{2,}", "[email]", t)
    t = re.sub(r"/(home|Users)/[^/\s]+/", "/user/", t)
    t = re.sub(r"(?im)^.*git config .*user\.(name|email).*$", "[git identity]", t)
    return t.replace(Path.home().name, "[name]")


def contexts(k):
    p = Path("cases", k, "raw.log")
    t = p.read_bytes().decode()
    lines = t.splitlines()
    grep = baseline_grep(lines, regex=DEFAULT_GREP_REGEX, before=3, after=8).output_text
    tail = baseline_tail(lines, tail_lines=200).output_text
    v2 = v3 = grep
    if len(grep.encode()) // 4 > 120000:
        v2 = v3 = tail
        proc = subprocess.run(
            [
                "bwrap",
                "--unshare-all",
                "--die-with-parent",
                "--clearenv",
                "--new-session",
                "--ro-bind",
                "/usr",
                "/usr",
                "--symlink",
                "usr/lib",
                "/lib",
                "--symlink",
                "usr/lib64",
                "/lib64",
                "--dev",
                "/dev",
                "--tmpfs",
                "/tmp",
                "--ro-bind",
                str(p),
                "/raw.log",
                "--ro-bind",
                "rtk",
                "/rtk",
                "--setenv",
                "HOME",
                "/tmp",
                "--setenv",
                "PATH",
                "/usr/bin",
                "/rtk",
                "err",
                "cat",
                "/raw.log",
            ],
            check=True,
            capture_output=True,
        )
        if (
            b"filter input truncated" not in proc.stderr
            and len(proc.stdout) // 4 <= 120000
        ):
            v3 = proc.stdout.decode(errors="replace")

    def sieve(raw, *args):
        return subprocess.check_output(
            ["node", root / "logsieve.mjs", *args], input=raw.encode()
        ).decode()

    parts = t.splitlines(keepends=True)
    wide = "".join(
        sieve("".join(parts[len(parts) * i // 4 : len(parts) * (i + 1) // 4]))
        for i in range(4)
    )
    return {
        "model": sieve(t),
        "rules": sieve(t, "--rules"),
        "v2": v2,
        "v3": v3,
        "grep": grep,
        "tail": tail,
        "headroom": Path("hr", k).read_text(),
        "wide": wide,
    }


def normalize(s):
    return s.strip().removeprefix("./")


def score(status, result, paths):
    try:
        arr = json.loads(result)
        assert (
            type(arr) == list and len(arr) <= 3 and all(isinstance(s, str) for s in arr)
        )
        guesses = set(map(normalize, arr))
        assert len(guesses) == len(arr) and "" not in guesses
    except (AssertionError, ValueError):
        guesses = set()
        if status == "answer":
            status = "invalid"
    truth = set(map(normalize, paths))
    return [len(truth & guesses), len(truth), status]


def sensitive(text, truth):
    candidates = []
    for pos, ch in enumerate(text):
        if ch == "[":
            try:
                arr, _ = json.JSONDecoder().raw_decode(text[pos:])
            except ValueError:
                continue
            if type(arr) == list:
                candidates.append(arr)
    if len(candidates) != 1:
        return 0
    arr = candidates[0]
    if len(arr) > 3 or not all(isinstance(s, str) for s in arr):
        return 0
    guesses = set(map(normalize, arr))
    if len(guesses) != len(arr) or "" in guesses:
        return 0
    return len(guesses & truth)
