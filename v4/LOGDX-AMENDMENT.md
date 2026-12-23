# LogDx-CI post hoc replacement amendment

Recorded 2026-12-23 02:25:04 UTC, before starting the replacement.

The first v4 LogDx-CI attempt lost 12 calls. The private runner tried to
save text from a subprocess with a binary writer. It failed before saving
answers or parsing and scoring them. No scores were seen. The only change
to the runner was to save that text as UTF-8. We checked the fix with
synthetic subprocess output.

Replace the failed attempt once, using one full 35-case draw per Claude
debugger (Haiku 4.5 and Sonnet 4.6). Keep the filter, prompt, metadata,
masking, parser, scoring and comparators unchanged. Keep overage disabled
and stop scheduling at 75% five-hour or 60% weekly subscription use. No
further replacement without approval. This comparison is exploratory.
Neither held-out localization panel is affected.

SHA-256 of the original private LogDx runner manifest is
`8a155815dd5a5a4a76986bf02f941cffea172e9823b60847f2d6f108729599c3`.
SHA-256 of the corrected manifest is
`a9846b3d7a77003a6555cfa19e63ff0fa2e0c48e67fbf4f9c64d0af25d7d04d4`.
