import json
import unicodedata


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def contains(text: str, value: str) -> None:
    if normalize(value) not in normalize(text):
        raise AssertionError(f"应包含{value!r}，实际上{text[:200]!r}")


def not_contains(text: str, value: str) -> None:
    if value in text:
        raise AssertionError(f"不应包含{value!r}，实际上{text[:200]!r}")


def is_json(text: str, value=None) -> None:
    try:
        json.loads(text)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"不是合法JSON：{exc}；实际上：{text[:200]!r}") from exc


def max_len(text, value) -> None:
    if len(text) > value:
        raise AssertionError(f"长度{len(text)}超过上限{value};实际：{text[:200]!r}")


def min_len(text, value) -> None:
    if len(text) < value:
        raise AssertionError(f"长度{len(text)}低于下限{value};实际：{text[:200]!r}")


CHECKS = {
    "contains": contains,
    "not_contains": not_contains,
    "is_json": is_json,
    "max_len": max_len,
    "min_len": min_len,
}


def check(text: str, expect: dict) -> None:
    kind = expect[("type")]
    func = CHECKS.get(kind)
    if func is None:
        raise AssertionError(f"未知的断言类型{kind!r},可选：{sorted(CHECKS)}")
    func(text, expect.get("value"))
