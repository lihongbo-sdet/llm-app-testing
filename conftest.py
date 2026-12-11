import pytest
import yaml
from pathlib import Path
from llm_client import LLMClient
import metrics


@pytest.fixture(scope="session")
def llm():
    return LLMClient()


@pytest.fixture(scope="session")
def cases():
    path = Path(__file__).with_name("data") / "cases.yaml"
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def pytest_runtest_logreport(report):
    if report.when != "call":
        return
    reason = ""
    if report.failed and report.longrepr:
        text = str(report.longrepr)
        err_lines = [ln for ln in text.splitlines() if ln.strip().startswith("E ")]
        reason = (err_lines[-1].strip()[2:].strip() if err_lines else text.splitlines()[-1].strip())[:300]
    metrics.record_outcome(report.nodeid, report.outcome, report.duration, reason)


def pytest_sessionfinish(session, exitstatus):
    metrics.dump()
