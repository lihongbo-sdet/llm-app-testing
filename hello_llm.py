from llm_client import LLMClient

client = LLMClient()

for i in range(1, 4):
    result = client.chat("你好，用一句话介绍你自己")
    print(f"[第 {i} 次] text={result['text']}")
    print(f"          latency_ms={result['latency_ms']} tokens={result['tokens']}")
    print()
