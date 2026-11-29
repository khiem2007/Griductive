"""Ghi truy vấn thực tế và suy luận được chấp nhận để hiển thị truy vết."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from core.models import Clue, PublicState, Verdict
from solver.agent import LogicAgent, SatQuery, TraceStep


class TracedAgent(LogicAgent):
    """Thu thập bản ghi truy vấn SAT từ quá trình phân loại."""

    def __init__(self) -> None:
        super().__init__()
        self.queries: list[SatQuery] = []

    def _classify_cells(
        self, state: PublicState, cells: Iterable[str]
    ) -> Iterator[tuple[str, Verdict, tuple[SatQuery, ...]]]:
        for cell, verdict, queries in super()._classify_cells(state, cells):
            self.queries.extend(queries)
            yield cell, verdict, queries


@dataclass(frozen=True)
class TraceEntry:
    """Nước đi được chấp nhận cùng tiền đề công khai, truy vấn và manh mối mới mở."""

    deduction: TraceStep
    source: str
    new_clue: Clue
