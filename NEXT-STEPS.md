# Shipping misata-analytics-v1 (your-identity steps)

## 1. Push the repo

```bash
cd ~/misata-project/misata-analytics-env
gh repo create misata-analytics-env --public --source=. --push
```

## 2. Prime Intellect

- Install their CLI: `uv tool install prime`, then `prime login`.
- Their scaffold expects environments developed inside the verifiers repo or
  pushed to the Environments Hub; follow `prime env push` from this directory
  (the package already matches their `*_v1` taskset layout, wiki_search_v1
  conventions, hatchling build).
- Apply to the paid program: https://www.primeintellect.ai/blog/scaling-environments-program
  Application angle (three sentences, no fluff):
  "misata-analytics-v1 streams SQL data-analyst tasks over freshly generated
  relational databases whose answers are declared before the data exists and
  independently re-verified with DuckDB, so rewards are exact and noise-free.
  It is INFINITE with one-flag contamination reset: rotation regenerates every
  database and answer key. Built on my open-source engine (misata, MIT); the
  test suite proves oracle reward 1.0 / adversarial 0.0 without an API key."

## 3. Mercor vendor pitch (email/form, adapt freely)

Subject: Deterministic database environments with verifiable rewards

I build RL environments for data agents where the reward cannot be wrong:
answers are declared first, a deterministic solver constructs the database to
match, and an independent DuckDB pass re-verifies every gold query before a
task ships. Recent audits show 50%+ annotation error in the public SQL
benchmarks labs currently rely on; these environments are error-free and
contamination-free by construction, regenerable at any scale in any business
domain. Working sample: [repo link]. Open-source engine behind it: misata
(MIT, on PyPI). I can produce custom domains (finance, healthcare, logistics)
with certified answer keys on request. Available for contract environment
work.

## 4. Also worth firing the same week

- Centific (RL environments-as-a-service): same pitch as Mercor.
- The eval-SKU pitches to text-to-SQL vendors (see outreach-kit/revenue-plan.md).
