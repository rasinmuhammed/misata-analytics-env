# misata-analytics-v1

SQL data-analyst tasks over freshly generated relational databases, with
certified exact-match rewards. No judge, no annotation error, no contamination.

## Why this environment is different

Every other database benchmark scores against answers a human wrote down after
looking at scraped data. Recent audits found more than half of those answers
wrong (52.8% of BIRD Mini-Dev, 62.8% of Spider 2.0-Snow), and the databases
themselves sit in every training corpus.

Here the direction is reversed. The answer is **declared first**, the
[misata](https://github.com/rasinmuhammed/misata) engine **constructs** a
relational database whose rows provably produce it, and an independent DuckDB
pass re-executes every gold query against the written files before a question
ships. Questions that fail exact verification are dropped, never shipped.
The reward signal is therefore noise-free by construction, which is exactly
what RL training wants.

Because databases are generated, not scraped:

- **`INFINITE = True`**: the taskset streams forever across rotating domains
  (SaaS finance, ecommerce GMV, edtech practice), each database deterministic
  from its `db_id` alone.
- **Contamination reset in one flag**: `--taskset.rotation 1` regenerates
  every database and every answer key from scratch. A model that memorized
  the old ones starts over.
- **Byte-determinism**: any worker resolving `saas-137` builds identical
  tables (misata is deterministic per version, schema, and seed).

## Task shape

The agent gets two read-only MCP tools:

- `sql_schema(db_id)` — tables, columns, types, row counts
- `sql_run(db_id, query)` — one SELECT at a time, 50-row cap

and one analytical question ("What is the total of gmv during February 2025,
rounded to 2 decimals?"). It must reply `Final answer: <value>`. Reward is
exact match under the question's declared rounding, computed in pure Python.

Question families: period aggregates against declared outcome curves, grand
totals, plan/segment row counts, argmax periods (tie-guarded), rate anchors
(verification-gated), FK orphan counts.

## Configuration

| Knob | Default | Meaning |
|:--|:--|:--|
| `--taskset.rotation` | 0 | Regenerates every database + answer key |
| `--taskset.questions-per-db` | 12 | Questions taken per generated database |
| `--taskset.task.lenient` | true | Also accept a bare final line or trailing number |

## Verification

`tests/test_environment.py` proves the loop without any API key: two builds of
the same `db_id` hash identical; an oracle that runs each gold SQL through the
environment's own connection scores 1.0 on every question; wrong answers score
0.0; write statements are rejected.

```bash
pip install -e . && pytest tests/ -q
```

## Provenance

No real data anywhere in the loop. Databases are generated locally by a
deterministic solver; no network calls and no model in the data path. Each
pack carries its `certificate.json` and `manifest.json` (spec hash, seed,
engine version, dropped questions).
