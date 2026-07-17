"""Data-analytics agent taskset with certified programmatic rewards.

Each task drops the agent in front of a relational database it has never seen
(generated fresh by the misata engine) and asks one analytical question whose
answer was DECLARED before the data existed, constructed into the rows, and
independently re-verified with DuckDB at build time. Rewards are therefore
exact and noise-free: no judge, no annotation error, and no contamination,
because rotating ``--taskset.rotation`` regenerates every database and answer
key from scratch.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterator

import verifiers.v1 as vf

from misata_analytics_v1 import builder
from misata_analytics_v1.scoring import score_reply
from misata_analytics_v1.servers.sql import MisataSqlToolset

SYSTEM = (
    "You are a data analyst. A relational database is available through the "
    "SQL tools: call `sql_schema` with the db_id to see the tables, then "
    "`sql_run` with the db_id and one read-only SELECT at a time. When you "
    "know the answer, reply with it on a single final line, formatted as "
    "`Final answer: <value>` with no units or commentary."
)


class AnalyticsTaskConfig(vf.TaskConfig):
    # Strict mode requires the exact `Final answer:` contract; lenient also
    # accepts a bare last line or trailing number.
    lenient: bool = True


class AnalyticsTaskData(vf.TaskData):
    db_id: str
    question: str
    answer: str
    answer_type: str
    round_decimals: int


class AnalyticsTask(vf.Task[AnalyticsTaskData, vf.State, AnalyticsTaskConfig]):
    @vf.reward
    async def exact_match(self, trace: vf.Trace) -> float:
        return score_reply(
            trace.last_reply or "",
            self.data.answer,
            self.data.answer_type,
            self.data.round_decimals,
            lenient=self.config.lenient,
        )


class MisataAnalyticsConfig(vf.TasksetConfig):
    # Bump to regenerate EVERY database and answer key (contamination reset).
    rotation: int = 0
    questions_per_db: int = 12
    tools: vf.SharedToolsetConfig = vf.SharedToolsetConfig()
    task: AnalyticsTaskConfig = AnalyticsTaskConfig()


class MisataAnalyticsTaskset(vf.Taskset[AnalyticsTask, MisataAnalyticsConfig]):
    INFINITE = True

    tools = (MisataSqlToolset,)

    def load(self) -> Iterator[AnalyticsTask]:
        domains = sorted(builder.DOMAINS)
        idx = 0
        for round_no in itertools.count():
            for domain in domains:
                db_id = f"{domain}-{self.config.rotation * 1000 + round_no}"
                questions = builder.load_questions(db_id)
                for q in questions[: self.config.questions_per_db]:
                    yield AnalyticsTask(
                        AnalyticsTaskData(
                            idx=idx,
                            db_id=db_id,
                            question=q["question"],
                            answer=str(q["expected_answer"]),
                            answer_type=q.get("answer_type", "number"),
                            round_decimals=int(q.get("round_decimals", 0) or 0),
                            prompt=(
                                f"{SYSTEM}\n\ndb_id: {db_id}\n"
                                f"Question: {q['question']}"
                            ),
                        ),
                        self.config.task,
                    )
                    idx += 1
