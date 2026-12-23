# LogDx-CI diagnosis, post hoc

On these 35 jobs, v4 used **42% fewer context tokens than v3**. Its
Sonnet score was lower by 0.0283 and its Haiku score higher by 0.0056.
Both paired intervals included zero for each debugger. The sample leaves
room for a meaningful loss or gain. It cannot establish that v4 preserves
diagnosis quality.

| Method | Mean tokens | Critical recall | Sonnet 4.6 diagnosis score (0–1) | Haiku 4.5 diagnosis score (0–1) |
|---|---:|---:|---:|---:|
| v4 | 4,146 | 0.8730 | 0.7276 | 0.6989 |
| v3 | 7,132 | 0.8698 | 0.7559 | 0.6933 |
| Grep → tail 120k | 32,243 | 0.8189 | 0.7254 | 0.6107 |
| Grep → RTK → tail 120k | 32,814 | 0.8225 | 0.7332 | 0.6614 |
| Last 200 lines | 8,769 | 0.7536 | 0.6333 | 0.5578 |

## Paired differences

Each difference subtracts the comparator from v4. The 95% percentile
intervals resample cases or whole source repositories, preserving the
case weighting. We used 20,000 draws and seed 42. The comparisons are
exploratory and unadjusted for multiplicity. Against the hybrids, only
Haiku versus Grep → tail had both intervals above zero. That result
depends on two unreadable Haiku replies for Grep → tail that scored zero.
On the other 33 jobs the difference was +0.0506 (case −0.0095 to +0.1074,
repository −0.0164 to +0.1116). Both intervals include zero. Neither a
gain nor a loss was established against the three-way hybrid.

Tail scored lower on both debuggers in this draw. One Haiku reply for
tail also failed to parse and scored zero. On the other 34 jobs v4
still led by +0.1158 (case +0.0390 to +0.1955, repository +0.0359 to
+0.1935). These exclusions are post hoc checks. The table includes all
35 jobs and all three zero scores from unreadable replies.

| Comparator | Metric | Difference | Case interval | Repository interval |
|---|---|---:|---:|---:|
| v3 | Critical recall | +0.00313 | −0.06286 to +0.06340 | −0.06667 to +0.06122 |
| v3 | Sonnet | −0.02831 | −0.09541 to +0.03188 | −0.09454 to +0.03420 |
| v3 | Haiku | +0.00564 | −0.05959 to +0.06624 | −0.06169 to +0.06576 |
| Grep → tail | Critical recall | +0.05401 | −0.06149 to +0.17116 | −0.07312 to +0.18796 |
| Grep → tail | Sonnet | +0.00213 | −0.06682 to +0.07075 | −0.07091 to +0.07917 |
| Grep → tail | Haiku | +0.08824 | +0.01409 to +0.16924 | +0.01144 to +0.16138 |
| Grep → RTK → tail | Critical recall | +0.05044 | −0.06510 to +0.16714 | −0.07616 to +0.18449 |
| Grep → RTK → tail | Sonnet | −0.00568 | −0.07421 to +0.06315 | −0.07700 to +0.07214 |
| Grep → RTK → tail | Haiku | +0.03747 | −0.02841 to +0.10091 | −0.03265 to +0.10105 |
| Last 200 lines | Critical recall | +0.11939 | +0.04714 to +0.20674 | +0.04942 to +0.20655 |
| Last 200 lines | Sonnet | +0.09423 | +0.03557 to +0.15450 | +0.03591 to +0.15903 |
| Last 200 lines | Haiku | +0.14110 | +0.05562 to +0.23393 | +0.05852 to +0.22067 |

## What was run

We requested this comparison after the GPT localization result. We used
[LogDx-CI](https://github.com/eyuansu62/LogDx/tree/a55d03f6ce1890944afc2189797da61be923c367) SDK 0.5.0, all 35 jobs from 27
repositories, the v1 debugger prompt and safe metadata, the Claude CLI
with no tools or MCP, and diagnosis_score_v1_1. We counted o200k_base
tokens on the context alone. One v4 context needed privacy masking.
We reused the saved first local draw for v3, tail and both hybrids. These cases
were already familiar and several repositories overlap v3 development.

Our private answer writer failed before it saved or scored any output in
the first v4 attempt. We lost 12 calls. We fixed the writer and recorded
a [dated amendment](v4/LOGDX-AMENDMENT.md) with a [hash](v4/LOGDX-AMENDMENT.sha256)
before replacing that attempt. All 70 v4 answers in the replacement draw
parsed and scored. We kept the raw and parsed answers privately. The
[held-out file test](v4/TEST.md) was a separate run and used a different task.

The Claude models were `claude-sonnet-4-6` and
`claude-haiku-4-5-20251001`. The diagnosis score combines failure category,
mentions, paths, tests and quotes with penalties. Critical signal recall is
a static text measure. Neither measures actual repairs. The requested
third model, gpt-5-mini, returned HTTP 404 model_not_found on the earlier
attempt. There is no three-family score or leaderboard claim here.

[Replay the measurements](RESULTS.md#replay) from the [case table](v4/logdx.csv).
