import pytest


@pytest.mark.smoke
def test_has_reply(llm):
    result = llm.chat("你好，用一句话介绍你自己")
    assert result["text"], f"模型没有返回内容：{result}"

@pytest.mark.smoke
def test_reply_not_blank(llm):
    result = llm.chat("你好，用一句话介绍你自己")
    assert result["text"].strip(), f"回复全是空白：{result['text']!r}"


@pytest.mark.smoke
def test_latency_under_30s(llm):
    result = llm.chat("你好，用一句话介绍你自己")
    assert result["latency_ms"] < 30_000, f"耗时 {result['latency_ms']}ms，超过 30 秒"