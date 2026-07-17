"""Proof harness: determinism, oracle reward 1.0, wrong-answer reward 0.0,
tool round-trips, and read-only enforcement. Runs without any LLM or API key.
"""

import hashlib
import shutil
from pathlib import Path

import pytest

from misata_analytics_v1 import builder
from misata_analytics_v1.scoring import extract_answer, score_reply
from misata_analytics_v1.servers.sql import MisataSqlToolset, _connect

DB_ID = "saas-9001"


@pytest.fixture(scope="module")
def pack(tmp_path_factory) -> Path:
    builder_cache = tmp_path_factory.mktemp("cache")
    import os

    os.environ["MISATA_ANALYTICS_CACHE"] = str(builder_cache)
    return builder.build_or_get(DB_ID)


def _dir_hash(path: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(path.rglob("*.csv")):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def test_build_is_deterministic(pack: Path, tmp_path: Path):
    first = _dir_hash(pack / "tables")
    rebuilt = tmp_path / "rebuild"
    import os

    old = os.environ["MISATA_ANALYTICS_CACHE"]
    os.environ["MISATA_ANALYTICS_CACHE"] = str(rebuilt)
    try:
        again = builder.build_or_get(DB_ID)
        assert _dir_hash(again / "tables") == first
    finally:
        os.environ["MISATA_ANALYTICS_CACHE"] = old
        shutil.rmtree(rebuilt, ignore_errors=True)


def test_pack_ships_verified_questions(pack: Path):
    questions = builder.load_questions(DB_ID)
    assert len(questions) >= 10
    for q in questions:
        assert q["gold_sql"] and q["expected_answer"] is not None


def test_oracle_scores_full_reward(pack: Path):
    """Executing every gold SQL through the environment's own connection and
    replying with the observed value must score 1.0 on every question."""
    questions = builder.load_questions(DB_ID)
    con = _connect(DB_ID)
    try:
        for q in questions:
            row = con.execute(q["gold_sql"]).fetchone()
            observed = row[0] if row else None
            reply = f"I ran the query.\nFinal answer: {observed}"
            reward = score_reply(
                reply, q["expected_answer"], q.get("answer_type", "number"),
                int(q.get("round_decimals", 0) or 0),
            )
            assert reward == 1.0, f"{q['id']}: oracle answer {observed!r} scored 0"
    finally:
        con.close()


def test_wrong_answers_score_zero(pack: Path):
    questions = builder.load_questions(DB_ID)
    for q in questions[:10]:
        reward = score_reply(
            "Final answer: 123456789.42",
            q["expected_answer"],
            q.get("answer_type", "number"),
            int(q.get("round_decimals", 0) or 0),
        )
        if str(q["expected_answer"]) != "123456789.42":
            assert reward == 0.0, q["id"]


def test_sql_tools_roundtrip(pack: Path):
    ts = MisataSqlToolset.__new__(MisataSqlToolset)  # tools are plain methods
    schema_text = MisataSqlToolset.schema.__wrapped__(ts, DB_ID) \
        if hasattr(MisataSqlToolset.schema, "__wrapped__") else ts.schema(DB_ID)
    assert "rows" in schema_text

    run = MisataSqlToolset.run.__wrapped__ \
        if hasattr(MisataSqlToolset.run, "__wrapped__") else MisataSqlToolset.run
    out = run(ts, DB_ID, "SELECT COUNT(*) AS n FROM mrr_movements")
    assert "n" in out.splitlines()[0]
    assert int(out.splitlines()[1].strip()) > 0


def test_read_only_enforced(pack: Path):
    ts = MisataSqlToolset.__new__(MisataSqlToolset)
    run = MisataSqlToolset.run.__wrapped__ \
        if hasattr(MisataSqlToolset.run, "__wrapped__") else MisataSqlToolset.run
    for bad in (
        "DROP TABLE mrr_movements",
        "INSERT INTO mrr_movements VALUES (1)",
        "SELECT 1; SELECT 2",
        "CREATE TABLE x AS SELECT 1",
    ):
        assert "error" in run(ts, DB_ID, bad)


def test_answer_extraction_contract():
    assert extract_answer("blah\nFinal answer: 42") == "42"
    assert extract_answer("Final answer: Pro plan.") == "Pro plan"
    assert score_reply("Final answer: 1,234.5", "1234.50", "number", 2) == 1.0
    assert score_reply("The total is 1,234.50 dollars", "1234.50", "number", 2) == 1.0
    assert score_reply("Final answer: Pro", "pro", "string") == 1.0
    assert score_reply("no idea", "42", "number") == 0.0
    # strict mode refuses prose
    assert score_reply("The total is 1,234.50 dollars", "1234.50", "number", 2,
                       lenient=False) == 0.0
