"""Deterministic evalpack builds keyed by db_id.

A ``db_id`` like ``saas-137`` fully determines the database bytes: the domain
picks a bundled misata schema, the numeric suffix derives the generation seed,
and misata's engine is deterministic per (version, schema, seed). Taskset and
toolset never need to coordinate; both resolve a db_id through this module and
meet at the same on-disk cache.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any, Dict, List

_HERE = Path(__file__).parent

DOMAINS: Dict[str, Path] = {
    "saas": _HERE / "saas_finance.misata.yaml",
    "ecommerce": _HERE / "ecommerce_gmv.misata.yaml",
    "edtech": _HERE / "edtech_practice.misata.yaml",
}


def cache_root() -> Path:
    return Path(
        os.environ.get(
            "MISATA_ANALYTICS_CACHE",
            str(Path.home() / ".cache" / "misata_analytics_v1"),
        )
    )


def parse_db_id(db_id: str) -> tuple[str, int]:
    domain, _, suffix = db_id.rpartition("-")
    if domain not in DOMAINS or not suffix.isdigit():
        raise ValueError(
            f"Unknown db_id {db_id!r}; expected <domain>-<int> with domain in "
            f"{sorted(DOMAINS)}"
        )
    return domain, int(suffix)


def generation_seed(db_id: str) -> int:
    """Stable seed derived from the id itself, independent of Python's hash."""
    return int.from_bytes(
        hashlib.blake2b(db_id.encode(), digest_size=4).digest(), "big"
    )


def build_or_get(db_id: str) -> Path:
    """Return the pack directory for db_id, building it once if missing.

    Concurrent workers may race; each builds into a private temp dir and the
    first atomic rename wins, so every worker ends up reading identical bytes.
    """
    domain, _ = parse_db_id(db_id)
    dest = cache_root() / db_id
    if (dest / "questions.jsonl").exists():
        return dest

    from misata.evalpack import build_evalpack
    from misata.yaml_schema import load_yaml_schema

    schema = load_yaml_schema(str(DOMAINS[domain]))
    schema.seed = generation_seed(db_id)

    cache_root().mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{db_id}.", dir=cache_root()))
    try:
        build_evalpack(schema, tmp)
        try:
            os.replace(tmp, dest)
        except OSError:
            # Another worker finished first; use theirs.
            shutil.rmtree(tmp, ignore_errors=True)
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return dest


def load_questions(db_id: str) -> List[Dict[str, Any]]:
    pack = build_or_get(db_id)
    out: List[Dict[str, Any]] = []
    for line in (pack / "questions.jsonl").read_text().splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def tables_dir(db_id: str) -> Path:
    return build_or_get(db_id) / "tables"
