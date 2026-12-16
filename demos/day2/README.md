# Day 2 trainer demos

Run from `agent-service/` with the virtual env active. All work in mock mode except the Node vLLM bridge (2b), which needs a running model; set `MODE=live` for real models.
The same demos run in Colab from `notebooks/day2_concepts.ipynb` (no repo or local setup needed).

| Demo | Command | Shows |
| --- | --- | --- |
| 1 Sampling and tokens | `python -m app.sampling "Summarise our travel policy"` | temperature, top-p, token count, context overflow |
| 1b Embeddings | `python ../demos/day2/demo6_embeddings.py` | similar meaning scores high with no shared words; search by meaning |
| 1b Same in Node | `cd ../api && npm run bridge:embeddings` | the same scores from JavaScript |
| 2 vLLM serving | `python ../demos/day2/demo2_vllm_load.py` | OpenAI-compatible server, 20 concurrent requests, throughput vs latency |
| 2b Same model from Node | `cd ../api && npm run bridge:vllm` | only `baseURL` changes |
| 3 SLM vs GPT-4o | `python -m app.compare` | quality, latency, cost per model |
| 4 Router | `python ../demos/day2/demo4_router.py` | SLM first, LLM fallback, reasons |
| 5 LCEL chain | `python ../demos/day2/demo5_chain.py` | classify -> retrieve -> answer, step trace |

Starting vLLM on the GPU VM (before class):
```bash
pip install vllm
vllm serve microsoft/Phi-3-mini-4k-instruct --port 8000 --api-key lab-key
```
Fallback without a GPU: `ollama pull phi3:mini` and set `SLM_BASE_URL=http://localhost:11434/v1`, `SLM_MODEL=phi3:mini`.
