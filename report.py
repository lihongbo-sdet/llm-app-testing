import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).parent


def case_id_from_nodeid(nodeid: str) -> str | None:
    m = re.search(r"\[(.+?)\]", nodeid)
    return m.group(1) if m else None


def main() -> None:
    data = json.loads((ROOT / "report.json").read_text(encoding="utf-8"))
    cases = yaml.safe_load((ROOT / "data" / "cases.yaml").read_text(encoding="utf-8"))
    categories = {c["id"]: c["category"] for c in cases}

    # 只统计"测模型"的用例，test_assertions.py是测尺子的，不算通过率
    outcomes = [o for o in data["outcomes"] if "test_assertions" not in o["nodeid"]]
    total = len(outcomes)
    failed = [o for o in outcomes if o["outcome"] != "passed"]
    passed = total - len(failed)
    rate = passed / total * 100 if total else 0

    calls = data["calls"]
    avg_lat = sum(c["latency_ms"] for c in calls) / len(calls) if calls else 0
    total_tok = sum(c["tokens"] for c in calls)
    retried = sum(1 for c in calls if c["attempts"] > 1)

    by_cat = defaultdict(lambda: {"total": 0, "failed": 0})
    for o in outcomes:
        cid = case_id_from_nodeid(o["nodeid"])
        if cid and cid in categories:
            cat = categories[cid]
        elif "smoke" in o["nodeid"]:
            cat = "冒烟"
        else:
            cat = "其他"
        by_cat[cat]["total"] += 1
        if o["outcome"] != "passed":
            by_cat[cat]["failed"] += 1

    lines = [
        "# LLM 应用测试报告",
        "",
        f"- 生成时间：{datetime.now():%Y-%m-%d %H:%M}",
        f"- 模型：deepseek-flash",
        f"- 用例数：{total}（含 3 条冒烟）",
        "",
        "## 总体指标",
        "",
        "| 指标 | 数值 |",
        "|---|---|",
        f"| 通过 | {passed} |",
        f"| 失败 | {len(failed)} |",
        f"| 通过率 | {rate:.1f}% |",
        f"| API 调用次数 | {len(calls)} |",
        f"| 平均耗时 | {avg_lat:.0f} ms |",
        f"| 总 token | {total_tok:,} |",
        f"| 平均 token/次 | {total_tok / len(calls):.0f} |" if calls else "| 平均 token/次 | 0 |",
        f"| 触发重试的调用 | {retried} |",
        "",
        f"> 指标仅统计成功记录的 {len(calls)} 次 API 调用；失败用例在断言处中断，未计入 token。",
        "",
        "## 分类通过情况",
        "",
        "| 类别 | 用例 | 失败 | 通过率 |",
        "|---|---|---|---|",
    ]
    for cat, s in sorted(by_cat.items(), key=lambda kv: -kv[1]["total"]):
        c_rate = (s["total"] - s["failed"]) / s["total"] * 100
        lines.append(f"| {cat} | {s['total']} | {s['failed']} | {c_rate:.0f}% |")

    lines += ["", "## 失败用例", ""]
    if failed:
        lines += ["| 用例 | 失败原因 |", "|---|---|"]
        for o in failed:
            reason = o["reason"].replace("|", "\\|")
            lines.append(f"| `{o['nodeid'].split('::')[-1]}` | {reason} |")
    else:
        lines.append("无。")

    out = ROOT / "summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已生成 {out}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
