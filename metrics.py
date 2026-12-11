import json
from pathlib import Path

RECORDS: list[dict] = []  # 每条API调用的记录
OUTCOMES: list[dict] = []  # 每条用例的结果


def record(case_id: str, result: dict) -> None:
    RECORDS.append({
        "id": case_id,
        "latency_ms": result["latency_ms"],
        "tokens": result["tokens"]["total"],
        "attempts": result["attempts"],
    })


def record_outcome(nodeid: str, outcome: str, duration: float, reason: str) -> None:
    OUTCOMES.append({
        "nodeid": nodeid,
        "outcome": outcome,
        "duration": duration,
        "reason": reason,
    })


def dump(path: str = "report.json") -> None:
    payload = {"calls": RECORDS, "outcomes": OUTCOMES}
    Path(path).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
