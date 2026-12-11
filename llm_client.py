import time
from pathlib import Path
import os

from openai import OpenAI
from openai import (
    APITimeoutError,
    APIConnectionError,
    RateLimitError,
    InternalServerError,
)

RETRYABLE_ERRORS = (APITimeoutError, APIConnectionError, RateLimitError, InternalServerError)


def load_api_key() -> str:
    "返回API Key；优先环境变量，其次同目录，.env"
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if key:
        return key
    env_file = Path(__file__).with_name(".env")
    if not env_file.exists():
        raise SystemExit("找不到.env,也没有DEEPSEEK_API_KEY环境变量")

    for line in env_file.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _, value = line.partition("=")
        if name.strip() == "DEEPSEEK_API_KEY":
            return value.strip().strip('"').strip("'")
    raise SystemExit(".env里没有找到DEEPSEEK_API_KEY")


class LLMClient:
    def __init__(self, model: str = "deepseek-flash", timeout: float = 60, max_retries=2):
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = OpenAI(api_key=load_api_key(), base_url="https://api.deepseek.com", timeout=timeout,
                             max_retries=0)

    def chat(self, prompt: str = "", temperature: float = 0.0, messages: list | None = None) -> dict:
        if messages is None:
            msgs = [{"role": "user", "content": prompt}]
        else:
            msgs = [*messages]
        msgs = [{"role": "system", "content": "You are a helpful assistant"}, *msgs]

        for attempt in range(1, self.max_retries + 2):
            try:
                started = time.perf_counter()

                response = self.client.chat.completions.create(
                    temperature=temperature,
                    model=self.model,
                    messages=msgs
                )
                latency_ms = round((time.perf_counter() - started) * 1000)
                text = response.choices[0].message.content
                usage = response.usage

                print(f"[ok] {self.model} latency={latency_ms}ms tokens={usage.total_tokens} attempts={attempt}")
                return {
                    "text": text,
                    "latency_ms": latency_ms,
                    "tokens": {
                        "prompt": usage.prompt_tokens,
                        "completion": usage.completion_tokens,
                        "total": usage.total_tokens,
                    },
                    "attempts": attempt
                }
            except RETRYABLE_ERRORS as exc:
                if attempt > self.max_retries:
                    raise
                wait = 2 ** (attempt - 1)
                print(f"[retry]第{attempt}次失败{type(exc).__name__},{wait}s后重试")
                time.sleep(wait)
