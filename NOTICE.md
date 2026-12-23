# Sources and terms

Logsieve's original code is [MIT licensed](LICENSE). The released CLI uses
hand-written rules. It contains no trained weights or third-party code.
The CSV files contain public identifiers and our measurements. Where
copyright applies to our measurements, we share them under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit logsieve
contributors and the sources below. Upstream material retains its own terms.

## Current evaluation

- The 399 jobs come from public GitHub Actions. [Run links and commit
  IDs](v4/test-cases.csv) identify each source project. The retained
  repositories reported MIT, Apache-2.0 or BSD-3-Clause licenses at
  collection. A source license does not establish a license for all
  emitted log text. We share identifiers and derived measurements only.
  No logs, patches, changed-file lists, replies or private credentials
  are included. Public links identify GitHub accounts and may expire.
- [LogDx-CI](https://github.com/eyuansu62/LogDx/tree/a55d03f6ce1890944afc2189797da61be923c367)
  by Bowen Qin supplies the 35 diagnosis cases, scoring system and
  baselines. Its [data license](https://github.com/eyuansu62/LogDx/blob/a55d03f6ce1890944afc2189797da61be923c367/LICENSE-DATA)
  covers results under CC BY 4.0. Code and prompts are Apache-2.0.
  We ran the providers and recomputed per-case measurements. The license's
  explicit directory list omits the original dev, stress and holdout case
  directories. We include neither the cases nor their excerpts or prompts.
  The system prompt in the file-localization protocol is our own.

## Historical and development inputs

- [CI-REPAIR-BENCH](https://huggingface.co/datasets/ci-benchmark-user/ci-repair-bench/tree/7ea7828bd13d098015e88cd9b8f6470df5b38595)
  by ci-benchmark-user and [Long Code Arena](https://huggingface.co/datasets/JetBrains-Research/lca-ci-builds-repair/tree/ebf12dad7a97c3c0cdc38705403d8bc8ddde47dc)
  by JetBrains Research supplied the historical repair jobs. The pinned
  cards give no dataset-wide redistribution license. The history table
  contains only zero-based row identifiers and our binary outcomes.
  Eligible cases and other public Actions failures informed v4 design.
- V3 used [LogChunks](https://zenodo.org/records/3632351) by Carolin
  Brandt, Annibale Panichella and Moritz Beller (CC BY 4.0),
  [GHALogs](https://zenodo.org/records/14796970) by Florent Moriconi,
  Thomas Durieux, Jean-Rémy Falleri, Raphaël Troncy and Aurélien
  Francillon ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/))
  and [BugSwarm analyzer fixtures](https://github.com/BugSwarm/bugswarm/tree/2b276ac5c475bcc71c9d62384943206c7768408f/tests/analyzer)
  (University of California, repository-level BSD 3-Clause). We distribute
  no v3 model, training material, fixture or derived line labels.

The frozen [baseline recipe](evidence/localize.py) records our evaluation
transforms. Running it requires private inputs, the original research
checkout and separately installed tools. It is unnecessary for using the
CLI or [replaying the aggregate results](RESULTS.md#replay).
