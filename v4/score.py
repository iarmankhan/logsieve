"""Score a single debugger answer against the recorded changed files."""

import json


def paths_in_answer(text):
    """Allow prose and fences around one unambiguous JSON list."""
    arrays = []
    decoder = json.JSONDecoder()
    end = 0
    for i, char in enumerate(text):
        if i < end or char != "[":
            continue
        try:
            value, end = decoder.raw_decode(text, i)
        except RecursionError:
            return None
        except ValueError:
            continue
        if isinstance(value, list):
            arrays.append(value)
    if len(arrays) != 1 or len(arrays[0]) > 3:
        return None
    guesses = arrays[0]
    if not all(isinstance(s, str) for s in guesses):
        return None
    names = {p.strip().removeprefix("./") for p in guesses}
    if "" in names or len(names) != len(guesses):
        return None
    return names


def score(text, changed):
    truth = {p.strip().removeprefix("./") for p in changed}
    if not truth or "" in truth:
        raise ValueError("Missing target")
    guesses = paths_in_answer(text)
    matches = truth.intersection(guesses or ())
    return int(bool(matches)), len(matches) / len(truth), guesses is not None
