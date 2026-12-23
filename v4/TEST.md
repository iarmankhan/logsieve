# Held-out file localization

The cohort was selected for small changes and a visible target path.
[Cleaned-tail controls and an overlap check](../RESULTS.md) limit the
claim. The longer cleaned suffix comparison was inconclusive.

## GPT-5.4-mini, primary result

**V4 beat tail on this test.** GPT-5.4-mini named a changed file in
333 of 399 cases (83.46%) with v4 and 288 (72.18%) with tail. V4 alone
hit 53 times, tail alone eight times. The gain was **11.28 percentage
points** with a 95% repository bootstrap interval of **+6.94 to +16.02**.
V4 used 4,822 fewer context tokens per job on average (54.7% less).

| Input | Hits | Recall | Mean tokens | Invalid | Too long | V4 minus input, pp | Repository interval, pp |
|---|---:|---:|---:|---:|---:|---:|---:|
| v4 | 333 | 69.88% | 3,988 | 1 | 0 | — | — |
| Last 200 lines | 288 | 59.61% | 8,810 | 0 | 0 | +11.28 | +6.94 to +16.02 |
| Grep → tail | 279 | 58.60% | 7,853 | 2 | 0 | +13.53 | +7.09 to +20.35 |
| Grep → RTK → tail | 282 | 59.11% | 7,742 | 2 | 0 | +12.78 | +6.28 to +19.57 |
| Grep | 278 | 58.35% | 15,309 | 2 | 8 | +13.78 | +7.28 to +20.62 |
| v3 rules | 246 | 50.46% | 2,806 | 0 | 0 | +21.80 | +13.59 to +30.43 |
| v3 default | 267 | 56.14% | 2,778 | 0 | 0 | +16.54 | +9.34 to +24.16 |
| Headroom | 264 | 55.93% | 2,734 | 0 | 0 | +17.29 | +10.21 to +25.00 |

All secondary intervals use the 13-comparison correction. V4 also met
both conditions against the hybrids and grep. V3, its rules-only mode
and Headroom used fewer tokens than v4. The primary metric is any exact
match. Recall averages the fraction of all distinct changed paths named.
We counted would-be context tokens even for oversized inputs.

The API resolved to gpt-5.4-mini-2026-03-17. One response per distinct
input within each case yielded 2,393 saved answers. One HTTP 503 with
no answer was retried. Reported usage was $8.9803725 with $0.33 reserved
for the failed request. The interval quantifies job sampling conditional
on this draw. We did not measure variability across debugger draws.

After [setting up the replay environment](../RESULTS.md#replay),
reproduce the paired intervals from the repository root.

```sh
.venv/bin/python v4/paired.py v4/test-cases.csv v4/test-gpt.csv
```

## Claude Sonnet 4.6, secondary result

With Sonnet, v4 hit 341 of 399 cases (85.46%) and tail hit 294 (73.68%).
V4 alone hit 62 times and tail alone 15 times. The gain was
+11.78 percentage points with a Bonferroni interval of +4.60 to +19.80.
Context tokens were identical to the GPT panel. The subscription reached
its five-hour stop during job 324. We hashed 1,943 saved responses, verified
the reset and those hashes, then collected only the remaining 450 answers.

| Input | Hits | Recall | Invalid | Too long | V4 minus input, pp | Adjusted repository interval, pp |
|---|---:|---:|---:|---:|---:|---:|
| v4 | 341 | 73.18% | 3 | 0 | — | — |
| Last 200 lines | 294 | 61.36% | 7 | 0 | +11.78 | +4.60 to +19.80 |
| Grep → tail | 269 | 56.06% | 5 | 0 | +18.05 | +10.12 to +26.23 |
| Grep → RTK → tail | 271 | 56.56% | 5 | 0 | +17.54 | +9.56 to +25.63 |
| Grep | 266 | 55.56% | 5 | 8 | +18.80 | +10.82 to +27.07 |
| v3 rules | 242 | 50.08% | 3 | 0 | +24.81 | +15.83 to +34.05 |
| v3 default | 247 | 52.67% | 3 | 0 | +23.56 | +15.14 to +32.40 |
| Headroom | 267 | 56.93% | 3 | 0 | +18.55 | +11.14 to +26.30 |

```sh
.venv/bin/python v4/paired.py v4/test-cases.csv v4/test-sonnet.csv
```

## What the test measures

Given a failing CI job and up to three guesses, can a debugger name a file
changed in the next passing commit? The [protocol](PROTOCOL.md) compares
v4 with the last 200 lines on GPT-5.4-mini, paired by job. The primary
claim requires a positive lower bound for hit-rate improvement and no
increase in mean context tokens. The other six comparisons on GPT and
seven on Sonnet use a joint Bonferroni correction. We report each family
separately. A passing successor can contain unrelated edits. A hit does
not establish that a debugger identified the cause or could fix it.

## Cohort

A separate collector within this project sealed 400 public GitHub Actions
jobs from 281 repositories. The freeze hashes are local records with no
public timestamp. We used 399 jobs from 280 repositories. The failures
ran from 23 September to 22 December 2026, with 171 before December.
Each had a failed push followed by a successful run of the same workflow
and job on a direct child commit.
All runs had a recognizable failure and a literal changed path in the log.
Sources came from SHA-256 buckets 0 and 1, withheld from v4 development.
The collector excluded likely automation, infrastructure failures, repeats,
recognized credentials, prior repository matches and changes larger than
three files or 200 added and deleted lines. It kept at most five jobs per
repository. Of the 399 changes, 253 touched one file, 99 touched two and
47 touched three.

Active projects, accessible logs, small fixes and visible paths are
overrepresented. Account and diagnostic checks can miss bots, flakes,
renames or copied projects. Log access can expire. [Case IDs and run
links](test-cases.csv) identify each pair. The repository column uses
ordinal IDs in the same sorted order as the lowercased source names for
reproducible resampling. The target digest covers the JSON list of paths
in collector order, ASCII escaped with compact separators. Logs, diffs,
file lists and answers remain private.

A later review found a missed custom checkout of a development dependency
in one retained job. Both debuggers missed with both v4 and raw tail.
The original panel remains 399 jobs. Excluding that job leaves the same
hits on 398 jobs in 279 repositories.

## Preflight decisions on 22 December 2026

Both decisions preceded the first request. The product, comparators,
protocol, prompt and scoring code remained frozen.

- **One exclusion.** The collector's exclusion list missed a shared secondary
  checkout in position 384 (job 145280086735) and an earlier job,
  157034441262. The latter had been excluded from v4 development. The
  sources and transcripts differed. We preserved the original seal and
  removed only position 384 under the protocol's overlap check.
- **Faster privacy checks.** Two 400,000-character words in position 376
  made repeated URL and email searches quadratic. The original scan had
  not finished that job after more than three minutes. We restricted
  redundant search starting positions uniformly in the private runner.
  We checked both masked text and screening decisions against the original
  on all ordinary inputs. For the long words we repeated that comparison
  with shortened copies and independently verified the full lines lacked
  the required email and URL delimiters. All checks agreed. Full-length
  inputs went through the same rules as every other job.

The following SHA-256 hashes were recorded before inference. The private
eligibility manifest contains only case and lowercase repository name in
seal order. The public file adds identifiers and substitutes repository IDs.

| Record | SHA-256 |
|---|---|
| Collection rules | `fed08f2cab7336c642a7b9e2ff81b2cdad11ad5d7c78a2b686e101c45d055757` |
| Original seal | `2196370f733801767ae2c1efbd1240ab8c72ba15725e2a0a740f135f282286a8` |
| Eligible manifest | `fb29d44cb525a20717f664b0b190f980e4260592656bab617972b982fa0caaca` |
| Ordered case, source, log and target digests | `8b03e8435fd392c14cb827ba98fecc03f399d5d462bec5f4e4fcf2301602e3c4` |
| Frozen filter and scoring manifest | `bd0960c3f3f2470a0c0d60a7bd828de94cb04448f1852e2bd20056ca145ec297` |
| Test protocol | `1cc35f09b3ac6f420fc3d3889f1cf7b2a91abbe4f4e23627f83d3ee041adf3dc` |
| Private runner manifest, original | `486fc0559c267036a92aa2c71d790e6b0b042132763321fc7d25b74df471007c` |
| With search optimization and comparison | `17e08909b3bde996d23ffe8775c172162463ed968f078fa2817dd15801af4bcb` |
| With overlap exclusion | `eb3205cf5a29d0ba334e58c680da8bdfb0818eb5cf57a69963b80145b7a021b5` |
| Final preflight manifest | `f2f9c86a53ceb406e3b58a0c8bf13d304bb3ec9f7bf0c7abed40d9f78708d178` |
