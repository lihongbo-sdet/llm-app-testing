from pathlib import Path
from assertions import check
import pytest
import yaml
import metrics

# 从本文件向上两级目录，再进入data/，safe_load加载yaml文件读成list格式
CASES = yaml.safe_load(
    (Path(__file__).parent.parent / "data" / "cases.yaml").read_text(encoding="utf-8")
)


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_case(llm, case):
    if "messages" in case:
        result = llm.chat(messages=case["messages"])
    else:
        result = llm.chat(case["input"])

    check(result["text"], case["expect"])
    metrics.record(case["id"], result)
