"""Read-only SQL tools over deterministically generated databases.

Databases are built on demand from the db_id alone (see builder.py), so the
toolset carries no state a worker could disagree on: any worker resolving
``saas-137`` gets byte-identical tables.
"""

from __future__ import annotations

import re

import verifiers.v1 as vf

from misata_analytics_v1 import builder

_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|create|alter|attach|copy|export|install|load|pragma|set)\b",
    re.IGNORECASE,
)
MAX_ROWS = 50
MAX_CHARS = 6000


def _connect(db_id: str):
    import duckdb

    con = duckdb.connect()
    for csv in sorted(builder.tables_dir(db_id).glob("*.csv")):
        path = str(csv.resolve()).replace("'", "''")
        con.execute(
            'CREATE VIEW "%s" AS SELECT * FROM read_csv_auto(\'%s\')'
            % (csv.stem, path)
        )
    return con


class MisataSqlToolset(vf.Toolset[vf.SharedToolsetConfig]):
    """`sql_schema` to inspect a database, `sql_run` to query it. Read-only."""

    TOOL_PREFIX = "sql"

    @vf.tool
    def schema(self, db_id: str) -> str:
        """Describe the database: every table with its columns, types, and row
        count. Call this first."""
        con = _connect(db_id)
        try:
            lines = []
            tables = [r[0] for r in con.execute(
                "SELECT view_name FROM duckdb_views() WHERE NOT internal"
            ).fetchall()]
            for t in sorted(tables):
                cols = con.execute(f'DESCRIBE "{t}"').fetchall()
                n = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
                col_desc = ", ".join(f"{c[0]} {c[1]}" for c in cols)
                lines.append(f"{t} ({n} rows): {col_desc}")
            return "\n".join(lines)
        finally:
            con.close()

    @vf.tool
    def run(self, db_id: str, query: str) -> str:
        """Execute one read-only SELECT against the database. Returns at most
        50 rows as CSV-ish text."""
        if _FORBIDDEN.search(query) or ";" in query.rstrip().rstrip(";"):
            return "error: only a single read-only SELECT statement is allowed"
        con = _connect(db_id)
        try:
            cur = con.execute(query)
            columns = [d[0] for d in cur.description]
            rows = cur.fetchmany(MAX_ROWS + 1)
        except Exception as exc:
            return f"error: {exc}"
        finally:
            con.close()
        truncated = len(rows) > MAX_ROWS
        rows = rows[:MAX_ROWS]
        out = [" | ".join(columns)]
        out += [" | ".join(str(v) for v in row) for row in rows]
        if truncated:
            out.append(f"... truncated at {MAX_ROWS} rows")
        text = "\n".join(out)
        return text[:MAX_CHARS] + ("\n... truncated" if len(text) > MAX_CHARS else "")


if __name__ == "__main__":
    MisataSqlToolset.run()
