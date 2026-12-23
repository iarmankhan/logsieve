# File localization

For each failing job, the debugger got a masked excerpt and up to three
path guesses. A hit means an exact match to at least one path changed in
the next passing direct child commit. We counted all changed paths,
including potentially unrelated edits. The task measures file localization.
It cannot establish causation, diagnosis accuracy or successful repair.

## The 399 jobs

On 399 selected GitHub Actions failures from 280 repositories, v4 beat the
raw last 200 lines under the [decision rule](CLAIMS.md). With
`gpt-5.4-mini-2026-03-17`, hits were 333 vs 288, a gain of 11.28 percentage
points (95% repository interval +6.94 to +16.02). With
`claude-sonnet-4-6`, hits were 341 vs 294 (+11.78 points, adjusted
interval +4.60 to +19.80). Contexts averaged 3,988 vs 8,810 o200k_base
tokens. The mean was under half that of raw tail. This happened on
193 individual jobs. [All methods, recall, failures and hashes](v4/TEST.md)

The failures ran from 23 September to 22 December 2026, with 171 before
December. The sample favors active projects, accessible logs and small
fixes. Each passing child changed one to three files and at most 200
lines in total, counting additions and deletions. **Every log contained a
changed path.** We excluded one shared checkout before inference, leaving
399 of the 400 sealed jobs. A later review found a different overlap.
Job 156646814408 fetched a development repository with a custom script
that bypassed our standard checkout check. Neither debugger hit with
either v4 or tail. We kept it in the primary panel. Removing it post hoc
leaves 398 jobs in 279 repositories and the same hit counts. The GPT
difference becomes +11.31 points [+6.92, +16.07] and Sonnet +11.81
[+4.62, +19.76]. We cannot guarantee disjoint dependencies or exclude
prior exposure by the debuggers.

### Where the extra hits came from

We checked for a literal, case-sensitive changed path in the masked
excerpts after the run. The 56 jobs with a path visible only in v4
accounted for 38 of the 45 net GPT hits. This breakdown depends on the
outputs themselves. It does not isolate a causal effect of the ranking.

| Visible in | Jobs | GPT hits with v4 | GPT hits with tail |
|---|---:|---:|---:|
| Both | 322 | 287 | 279 |
| V4 only | 56 | 44 | 6 |
| Tail only | 1 | 1 | 1 |
| Neither | 20 | 1 | 2 |

### Cleaned tails, post hoc GPT checks

Both controls used v4's cleaning step before any file ranking. It removes
terminal codes, timestamps, common checkout prefixes and trailing spaces.
One control takes the last 200 cleaned lines. The other takes the longest
cleaned suffix fitting each original masked tail's token count. It can start
mid-line. Neither adds gap markers. We reused identical inputs within a
job and used the same GPT model, prompt and scorer as the main study.

| Context | Hits | Mean tokens | V4 minus control, percentage points | Nominal 95% repository interval |
|---|---:|---:|---:|---:|
| V4 | 333 | 3,988 | — | — |
| Cleaned last 200 | 291 | 5,122 | +10.53 | +6.38 to +15.08 |
| Longer cleaned suffix | 321 | 7,877 | +3.01 | −0.49 to +6.47 |

The longer suffix comparison is inconclusive. V4 averaged 50.6% of
its tokens. V4 used more tokens than cleaned 200 on 266 jobs despite
its lower mean. Before scoring, we corrected a token-boundary issue
and replaced 22 pilot inputs with slightly longer suffixes. The primary
study was unchanged. These controls have no multiplicity correction.

## History

On 410 earlier CI-REPAIR-BENCH and Long Code Arena jobs, GPT-5.4-mini
had 261 hits with the v3 tree model and 294 with raw tail.
[Historical per-case hits](v4/history.csv) use the original strict JSON
parser. The full archives later served as a source of development data.
Do not compare the two studies as a before-and-after experiment.

For v4 we compared rules with a learned path ranker in repository-grouped
development folds. Labels came from the files changed by a passing
successor. The matched learned version offered no consistent gain on
development jobs.
Rules prioritize recent output, diagnostics, stack frames, diff headers
and formatter messages. The filter tries the last 140 lines first and
reserves 43% of a soft 16,000 UTF-16 unit budget for other evidence.
It adds lines near highly ranked file references and error messages,
then fills gaps from the last 200 lines. Very long lines may be omitted.

## Replay

From the repository root, use Python 3.12 or newer with `venv` and
`pip` support for the pinned NumPy 2.5.5. On macOS, substitute
`shasum -a 256 -c` for `sha256sum -c` if needed. No network access,
API keys or model calls are needed once NumPy is installed.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
sha256sum -c runtime.sha256
sha256sum -c v4/PROTOCOL.sha256
sha256sum -c v4/LOGDX-AMENDMENT.sha256
.venv/bin/python v4/report.py
```

The report uses [job IDs](v4/test-cases.csv), [GPT](v4/test-gpt.csv),
[Sonnet](v4/test-sonnet.csv), [control](v4/controls.csv),
[visibility](v4/visibility.csv), [LogDx](v4/logdx.csv) and historical
measurements. It recomputes counts, means and intervals. It cannot
recreate the private logs, path lists, visibility labels, masks, tokenization
or answers from these measurements. New answers could vary. Some public
log links expire. [Source credits and terms](NOTICE.md)
