# How we interpret the measurements

The [frozen protocol](v4/PROTOCOL.md) governs file localization. We
fixed it after development and before opening the held-out set. A
separate collector within this project assembled the set. We recorded
the hashes locally without a public timestamp.
The [original manifest](v4/frozen.sha256) identifies the private research
checkout, including archived comparators, scripts and experiments. It is
a historical record. Use [runtime.sha256](runtime.sha256) to verify the
shipped CLI. The release isolates the same gap renderer from v3 and
updates the import and help text. No filtering rule changed.

## Primary comparison

Use every eligible paired job, and score one hit for naming any file
changed in the next passing commit, with at most three guesses. Count
invalid answers, abstentions and oversized inputs as misses. Deduplicate
identical inputs within a job and debugger. Use the same [parser](v4/score.py)
for each arm. Score one draw per distinct input. Mean tokens count just
the masked context, including gap markers.

Say v4 beats raw tail on this test only if GPT's paired hit-rate gain has
a strictly positive lower confidence bound and v4's unrounded mean token
count is no higher. Resample whole source repositories with replacement,
keeping all their jobs together and using case-weighted means. Use
50,000 draws, seed 42, two-sided 95% percentile limits.

For v4 against each of six other reducers on both debuggers, plus Sonnet
versus tail, use two-sided intervals with alpha 0.05/13. Apply the same
positive-bound and token rule separately. Do not pool debuggers. An
interval containing zero is inconclusive. The intervals condition on
the selected jobs and the recorded answers.

## Exploratory checks

The cleaned controls, file visibility breakdown, overlap sensitivity
and LogDx-CI check came later. The controls use nominal 95% repository
intervals. The overlap check retains the original alpha for each model.
For LogDx-CI we report nominal 95% paired case and repository bootstrap
intervals on one draw per model, with 20,000 draws, seed 42. A difference
is unresolved if either interval includes zero. We did not test equivalence.
The original [replacement record](v4/LOGDX-AMENDMENT.md) explains the
failed LogDx-CI attempt. No comparisons establish a general ranking,
error diagnosis on other workloads or a higher repair rate.
