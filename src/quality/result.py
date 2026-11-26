from dataclasses import dataclass


@dataclass
class RuleResult:
    table: str
    rule: str
    status: str
    severity: str
    failed_rows: int
    message: str
    execution_time: float
