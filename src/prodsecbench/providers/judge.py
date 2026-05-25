from __future__ import annotations
from typing import Protocol
from prodsecbench.models import BenchmarkResponse, ExpectedFinding, Task


class JudgeClient(Protocol):
    id: str

    def judge_finding(
        self, task: Task, expected: ExpectedFinding, response: BenchmarkResponse
    ) -> dict: ...
