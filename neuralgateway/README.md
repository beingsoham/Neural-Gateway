# NeuralGateway

A self-learning API gateway: semantically deduplicates requests, routes by
intent via an LLM, self-heals failing backend calls, predicts and prefetches
likely next calls, and (as a background job) proposes composite endpoints —
all in front of your existing backend APIs, unchanged.

## Project structure

```
neuralgateway/
├── gateway/            # the actual gateway server
│   ├── main.py          # FastAPI app - request lifecycle lives here
│   ├── config.py         # API catalog, thresholds, fallback map
│   ├── embeddings.py       # text -> vector
│   ├── cache.py             # FAISS semantic cache
│   ├── router.py             # LLM-based intent routing
│   ├── backends.py             # real HTTP calls to backend APIs
│   ├── healing.py               # retry/fallback/stale-cache recovery
│   ├── prediction.py             # next-call prediction + prefetch
│   ├── composite.py               # background composite-endpoint discovery
│   ├── anomaly.py                  # rolling z-score anomaly flags
│   ├── llm_client.py                # single LLM wrapper (swap providers here)
│   ├── models.py                     # shared Pydantic models
│   └── db.py                          # SQLite request logging
├── dashboard/           # React + Recharts live dashboard
├── scripts/
│   ├── seed_demo_data.py   # pre-load cache/prediction state (in-process)
│   └── simulate_traffic.py  # replay realistic traffic over real HTTP
└── tests/
    └── test_gateway.py
```

## Setup

### Backend

```bash
cd neuralgateway
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and add your ANTHROPIC_API_KEY

uvicorn gateway.main:app --reload --port 8000
```

First run will download the `all-MiniLM-L6-v2` embedding model (~90MB) —
do this before your demo, not during it.

### Dashboard

```bash
cd dashboard
npm install
npm run dev
# open http://localhost:5173
```

## Try it

```bash
curl -X POST http://localhost:8000/gateway/request \
  -H "Content-Type: application/json" \
  -d '{"client_id": "demo-client-1", "text": "what is the weather in Tokyo"}'
```

Run it again with slightly different wording ("get weather for Tokyo") and
you should see `"source": "cache"` on the second call — that's the semantic
dedup working.

## Before your demo

1. Run `python -m scripts.simulate_traffic` against the **running** server
   to build up realistic cache and prediction history (safer than
   `seed_demo_data.py`, which only affects a separate process's memory).
2. Hit `POST /admin/detect-composites` once traffic has been simulated, to
   have a composite proposal ready to show.
3. Have a rehearsed way to trigger self-healing live — e.g. temporarily
   point `config.API_CATALOG`'s `base_url` for one API at a bad address to
   force a failure, then show it recover via the fallback/stale-cache path.
4. Keep `.env` and API keys OUT of git — `.env` is gitignored by default,
   only `.env.example` should be committed.

## Known simplifications (be upfront about these to judges if asked)

- Vector cache uses brute-force search (`IndexFlatL2`) — fine at demo scale,
  would need an approximate-nearest-neighbor index (e.g. HNSW) at real scale.
- Prediction is a first-order Markov chain (counts, not a trained model) —
  intentionally simple and explainable; a real product would look further
  back in the sequence and decay old data over time.
- Composite endpoint proposals are suggestions the LLM generates from logs —
  they aren't automatically deployed as live endpoints in this scaffold.
