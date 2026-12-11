import pytest

from assertions import check, contains, is_json, max_len, min_len, not_contains, normalize


# ---------- contains ----------
def test_contains_pass():
    contains("我爱北京天安门", "北京")


def test_contains_fail():
    with pytest.raises(AssertionError, match="北京"):
        contains("我爱上海", "北京")


# ---------- not_contains ----------
def test_not_contains_pass():
    not_contains("我爱上海", "北京")


def test_not_contains_fail():
    with pytest.raises(AssertionError, match="不应包含"):
        not_contains("我爱北京", "北京")


# ---------- is_json ----------
def test_is_json_pass():
    is_json('{"name": "张三", "age": 30}')


def test_is_json_fail():
    with pytest.raises(AssertionError, match="不是合法"):
        is_json("姓名张三，年龄30")


def test_is_json_rejects_code_fence():
    """模型常见的输出：JSON 被 ```json 包住 —— 严格模式必须判失败。"""
    fenced = '```json\n{"name": "张三"}\n```'
    with pytest.raises(AssertionError, match="不是合法"):
        is_json(fenced)


# ---------- max_len ----------
def test_max_len_pass():
    max_len("abc", 5)


def test_max_len_fail():
    with pytest.raises(AssertionError, match="超过上限"):
        max_len("abcdef", 5)


# ---------- min_len ----------
def test_min_len_pass():
    min_len("abc", 1)


def test_min_len_fail():
    with pytest.raises(AssertionError, match="低于下限"):
        min_len("", 1)


# ---------- check 分派 ----------
def test_check_dispatches():
    check("我爱北京", {"type": "contains", "value": "北京"})


def test_check_unknown_type():
    with pytest.raises(AssertionError, match="未知的断言类型"):
        check("abc", {"type": "regex", "value": "a.*"})

# ---------- normalize ----------
def test_normalize_subscript_digit():
    assert normalize("H₂O") == "H2O"


def test_normalize_fullwidth():
    assert normalize("ＡＢＣ１２３") == "ABC123"


def test_contains_accepts_unicode_variant():
    """回归：fact_002 曾因模型输出 H₂O（Unicode 下标）而误判失败。"""
    contains("水的化学式是 **H₂O**。", "H2O")
