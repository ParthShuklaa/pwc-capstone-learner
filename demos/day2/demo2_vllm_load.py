"""Demo 2: vLLM serving. Sends N requests one by one, then all at once, and compares.

With vLLM, continuous batching serves concurrent requests together, so total time grows much less than N x.
Run from agent-service/:  python ../demos/day2/demo2_vllm_load.py
"""
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent-service"))
from app import config  # noqa: E402

N = 20                      # CHANGE: number of requests
PROMPT = "In one sentence, what does an invoice compliance check do?"


async def one(client):
    t = time.perf_counter()
    r = await client.chat.completions.create(model=config.SLM_MODEL, max_tokens=60,
                                             messages=[{"role": "user", "content": PROMPT}])
    return time.perf_counter() - t, r.usage.completion_tokens if r.usage else 0


async def live():
    from openai import AsyncOpenAI
    client = AsyncOpenAI(base_url=config.SLM_BASE_URL, api_key=config.SLM_API_KEY)
    t = time.perf_counter()
    seq = [await one(client) for _ in range(5)]
    seq_time = (time.perf_counter() - t) / 5 * N
    t = time.perf_counter()
    par = await asyncio.gather(*[one(client) for _ in range(N)])
    par_time = time.perf_counter() - t
    tokens = sum(p[1] for p in par)
    print(f"Sequential (estimated from 5): {seq_time:.1f} s for {N} requests")
    print(f"Concurrent: {par_time:.1f} s for {N} requests, {tokens / par_time:.0f} tokens/s, "
          f"p50 latency {sorted(p[0] for p in par)[N // 2]:.2f} s")


def mock():
    per_request = 0.6
    print("MOCK MODE: simulated numbers to explain the idea. Set MODE=live with vLLM running for real ones.")
    print(f"Sequential: {per_request * N:.1f} s for {N} requests (each waits for the one before)")
    print(f"Concurrent with continuous batching: about {per_request * 2.5:.1f} s for {N} requests; "
          "each request is a little slower, total throughput is much higher")


if __name__ == "__main__":
    asyncio.run(live()) if config.MODE == "live" else mock()
