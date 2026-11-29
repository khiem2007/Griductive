"""Bộ giải SAT bằng DPLL tự cài đặt với quy tắc chọn xác định."""

from __future__ import annotations

import sys
import time
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

Clause = list[int]

@dataclass(frozen=True)
class SolveStatistics:
    """Các bộ đếm được thu thập trong một lần tìm kiếm DPLL."""

    decisions: int = 0
    propagations: int = 0
    backtracks: int = 0
    runtime: float = 0.0


@dataclass(frozen=True)
class SolveResult:
    """Trạng thái SAT, mô hình đầy đủ, cờ quá hạn và thống kê tìm kiếm."""

    satisfiable: bool | None
    model: dict[int, bool] | None
    timed_out: bool
    statistics: SolveStatistics


class _DeadlineExceeded(Exception):
    """Tín hiệu điều khiển nội bộ để dừng mọi nhánh đệ quy."""


class _DPLLSolver:
    """Trạng thái có thể thay đổi và các thao tác đệ quy của một lần gọi DPLL."""

    def __init__(
        self,
        clauses: tuple[tuple[int, ...], ...],
        num_vars: int,
        deadline: float | None,
        started_at: float,
    ) -> None:
        self.clauses = clauses # Lưu công thức CNF đã được chuẩn hóa.
        self.num_vars = num_vars # Số lượng biến.
        self.deadline = deadline # Mốc thời hạn bộ giải phải hoàn tất.
        self.started_at = started_at # Thời điểm bắt đầu gọi bộ giải.
        self.assignment = [-1] * (num_vars + 1) # Phép gán theo chỉ số DIMACS, bỏ vị trí 0 để đồng nhất với số thứ tự biến.
        self.trail: list[int] = [] # Lưu thứ tự các biến đã gán để phục vụ quay lui.
        self.decisions = 0 # Đếm số lần DPLL chọn biến để phân nhánh.
        self.propagations = 0 # Đếm số phép gán suy ra từ mệnh đề đơn vị.
        self.backtracks = 0 # Đếm số nhánh đã thử và thất bại.

    def result(
        self,
        satisfiable: bool | None,
        *,
        model: dict[int, bool] | None = None,
        timed_out: bool = False,
    ) -> SolveResult:
        """Tạo kết quả từ các bộ đếm hiện tại và thời gian đã chạy."""

        return SolveResult(
            satisfiable=satisfiable,
            model=model,
            timed_out=timed_out,
            statistics=SolveStatistics(
                decisions=self.decisions,
                propagations=self.propagations,
                backtracks=self.backtracks,
                runtime=time.monotonic() - self.started_at,
            ),
        )

    def deadline_check(self) -> None:
        """Dừng toàn bộ tìm kiếm đệ quy khi hết thời hạn."""

        if self.deadline is not None and time.monotonic() >= self.deadline:
            raise _DeadlineExceeded

    def undo(self, mark: int) -> None:
        """Hoàn tác các phép gán sau vị trí đã ghi trong lịch sử."""

        while len(self.trail) > mark:
            variable = self.trail.pop()
            self.assignment[variable] = -1

    def assign_literal(self, literal: int) -> bool:
        """Gán một literal, trả về False khi xung đột với phép gán hiện có."""

        variable = abs(literal)
        value = 1 if literal > 0 else 0
        current = self.assignment[variable]
        if current == -1:
            self.assignment[variable] = value
            self.trail.append(variable)
            return True
        return current == value

    def propagate_units(self) -> bool:
        """Quét lặp các mệnh đề đến khi ổn định hoặc xuất hiện xung đột."""

        while True:
            self.deadline_check()
            changed = False
            for clause in self.clauses:
                self.deadline_check()
                satisfied, unassigned_count, unit_literal = self._analyze_clause(clause)
                if satisfied:
                    continue
                if unassigned_count == 0:
                    return False
                if unassigned_count == 1:
                    if not self.assign_literal(unit_literal):
                        return False
                    self.propagations += 1
                    changed = True
            if not changed:
                return True

    def choose_variable(self) -> int | None:
        """Chọn biến chưa gán có chỉ số nhỏ nhất trong mệnh đề chưa thỏa."""

        candidate: int | None = None
        for clause in self.clauses:
            self.deadline_check()
            if any(self._is_true(literal) for literal in clause):
                continue
            for literal in clause:
                variable = abs(literal)
                if self.assignment[variable] == -1 and (
                    candidate is None or variable < candidate
                ):
                    candidate = variable
        return candidate

    def search(self) -> bool:
        """Chạy DPLL đệ quy, thử True trước False tại mỗi lần phân nhánh."""

        self.deadline_check()
        level_mark = len(self.trail)
        if not self.propagate_units():
            self.undo(level_mark)
            return False

        variable = self.choose_variable()
        if variable is None:
            return True

        self.decisions += 1
        branch_mark = len(self.trail)
        for value in (True, False):
            literal = variable if value else -variable
            if not self.assign_literal(literal):
                raise AssertionError("selected DPLL variable was already assigned")
            if self.search():
                return True
            self.undo(branch_mark)
            self.backtracks += 1

        self.undo(level_mark)
        return False

    def build_model(self) -> dict[int, bool]:
        """Trả về mô hình đầy đủ, gán False cho các biến còn tự do."""

        return {
            variable: self.assignment[variable] == 1
            if self.assignment[variable] != -1
            else False
            for variable in range(1, self.num_vars + 1)
        }

    def _is_true(self, literal: int) -> bool:
        """Cho biết literal có đúng dưới phép gán bộ phận hiện tại hay không."""

        value = self.assignment[abs(literal)]
        return (literal > 0 and value == 1) or (literal < 0 and value == 0)

    def _analyze_clause(self, clause: tuple[int, ...]) -> tuple[bool, int, int]:
        """Trả về cờ đã thỏa, số literal tự do và literal tự do cuối cùng."""

        unassigned_count = 0
        unit_literal = 0
        for literal in clause:
            if self.assignment[abs(literal)] == -1:
                unassigned_count += 1
                unit_literal = literal
            elif self._is_true(literal):
                return True, unassigned_count, unit_literal
        return False, unassigned_count, unit_literal


def solve(
    clauses: Sequence[Clause],
    num_vars: int,
    assumptions: Iterable[int] = (),
    deadline: float | None = None,
) -> SolveResult:
    """Giải công thức CNF theo dạng DIMACS bằng DPLL xác định.

    Các biến được đánh số từ 1 đến ``num_vars``. Literal dương biểu thị True,
    literal âm biểu thị False. ``deadline`` là mốc tuyệt đối theo
    ``time.monotonic()``. Khi quá hạn, kết quả chưa xác định SAT hay UNSAT.
    """

    started_at = time.monotonic()
    if not isinstance(num_vars, int) or isinstance(num_vars, bool) or num_vars < 0:
        raise ValueError("num_vars must be a non-negative integer")

    normalized_clauses = _normalize_clauses(clauses, num_vars)
    normalized_assumptions = _validate_assumptions(assumptions, num_vars)
    required_recursion_limit = num_vars + 200
    if required_recursion_limit > sys.getrecursionlimit():
        sys.setrecursionlimit(required_recursion_limit)

    solver = _DPLLSolver(
        normalized_clauses,
        num_vars,
        deadline,
        started_at,
    )

    for literal in normalized_assumptions:
        if not solver.assign_literal(literal):
            return solver.result(False)

    try:
        solver.deadline_check()
        satisfiable = solver.search()
    except _DeadlineExceeded:
        return solver.result(None, timed_out=True)

    if not satisfiable:
        return solver.result(False)
    return solver.result(True, model=solver.build_model())


def _normalize_clauses(
    clauses: Sequence[Clause], num_vars: int
) -> tuple[tuple[int, ...], ...]:
    """Kiểm tra các mệnh đề, loại literal trùng và bỏ mệnh đề hằng đúng."""

    normalized: list[tuple[int, ...]] = []
    for clause_index, clause in enumerate(clauses):
        if not isinstance(clause, Sequence) or isinstance(clause, (str, bytes)):
            raise ValueError(f"clause {clause_index} must be a sequence of literals")
        seen: set[int] = set()
        cleaned: list[int] = []
        tautology = False
        for literal in clause:
            _validate_literal(literal, num_vars, f"clause {clause_index}")
            if -literal in seen:
                tautology = True
            if literal not in seen:
                seen.add(literal)
                cleaned.append(literal)
        if not tautology:
            normalized.append(tuple(cleaned))
    return tuple(normalized)


def _validate_assumptions(
    assumptions: Iterable[int], num_vars: int
) -> tuple[int, ...]:
    """Chuyển các literal giả định tạm thời thành danh sách và kiểm tra hợp lệ."""

    try:
        materialized = tuple(assumptions)
    except TypeError as exc:
        raise ValueError("assumptions must be an iterable of literals") from exc
    for literal in materialized:
        _validate_literal(literal, num_vars, "assumptions")
    return materialized


def _validate_literal(literal: int, num_vars: int, context: str) -> None:
    if not isinstance(literal, int) or isinstance(literal, bool) or literal == 0:
        raise ValueError(f"{context} contains a non-zero-integer literal violation")
    if abs(literal) > num_vars:
        raise ValueError(
            f"{context} literal {literal} exceeds declared variable count {num_vars}"
        )


if __name__ == "__main__":
    smoke_sat = solve([[1, 2], [-1, 2]], 2)
    assert smoke_sat.satisfiable is True
    assert smoke_sat.model == {1: True, 2: True}
    smoke_unsat = solve([[1], [-1]], 1)
    assert smoke_unsat.satisfiable is False
