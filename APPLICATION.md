# Prime Intellect Application-Only bounty application

Form: https://form.typeform.com/to/jLfT7v7o
Status: environment is LIVE on the hub as `rasinmuhammed/misata-analytics-v1`
(their validation suite passes with the `tags` metadata fix; re-run
`prime env push` after pulling this commit to show 4/4).

## Bounties to request, in order of preference

1. **Pandas ($2000)** - primary ask
2. **verifiers ($2500)** - alternate
3. **numpy + scipy ($3000)** - alternate
4. **SKLearn ($2500)** - alternate
5. **FastAPI ($2000)** - alternate

All five are "Software Library Evals": curated tasks measuring competency at
using the library, with verifiable checks. Say you are happy to take whichever
they prefer to assign first.

## Their question: "share relevant examples showing that you've..."

**Completed open-access bounties:** None yet. I entered the program directly
with a novel environment on the Hub (below). Happy to complete an open-access
task first if that's preferred.

**Created novel environments on the Environments Hub:**
`rasinmuhammed/misata-analytics-v1` - an INFINITE verifiers-v1 taskset where
an agent answers analytical questions over relational databases through
read-only SQL tools. Every expected answer is declared before the data
exists, constructed into the rows by my open-source engine, and independently
re-verified with DuckDB before a task ships, so rewards are exact with no
judge. The repo's test suite proves the loop without an API key:
byte-identical builds per db_id, oracle reward 1.0 on every task,
adversarial answers 0.0. Repo:
https://github.com/rasinmuhammed/misata-analytics-env

**Independent projects involving LLM agents, evaluations, or RL:**
1. misata (MIT, PyPI) - a deterministic synthetic-data engine whose
   exact-aggregate mechanism is formalised in an arXiv preprint
   (arxiv.org/abs/2606.08736: 0.00 error on declared aggregates where
   imitation synthesizers trained on the same data miss by 74-86%).
2. Its evalpack module: verified eval databases with certified answer keys;
   three public packs on Hugging Face and Kaggle; plus a closed-book
   contamination experiment (models score above chance on public SQL
   benchmarks without the database, at chance on freshly rotated packs).
3. The misata MCP server in the official MCP registry - agents design
   schemas, the engine guarantees the math and returns an integrity proof.
4. pytest-misata on PyPI.

## Pitch paragraph for the Pandas bounty

For Pandas specifically I bring two things. First, depth: misata is roughly
50k lines of production pandas engineering with 1263 tests, including the
edge cases that separate real pandas competency from tutorials (string-dtype
inference differences between pandas 2.x and 3.x, copy-on-write read-only
arrays from Series.to_numpy, groupby transform semantics, categorical dtype
pitfalls). Second, a structural advantage for the eval itself: I generate
each task's input DataFrames with declared ground truth, so expected outputs
are constructed and independently verified rather than hand-computed, and the
taskset regenerates from a seed to prevent contamination. Task families:
reshaping (melt/pivot/stack), groupby-aggregate-transform, joins and merge
validation, time series resampling, missing-data handling, dtype and memory
correctness, window operations; difficulty calibrated per your rule (not
near-perfect for gpt-4.1-mini, not near-zero for gpt-5).

## Rules noted from their sheet

- Do NOT ask Will for help over 1-1 DMs (their sheet says so, in bold).
  Questions go to #environments-hub on their Discord.
- Program participants get Prime Intellect inference credits; use them for
  the difficulty-calibration runs.
- "Projects which smell fully vibecoded will not be considered" - every
  artifact we submit ships with its own no-API-key proof harness.
