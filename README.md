# Sourcing Module — Google Maps

A sourcing module that finds companies matching an ICP (Ideal Customer Profile) via Google Maps
(through SerpApi), normalizes the results, de-dupes them, and stores them in Supabase.

## How it works

1. Takes an ICP config (market, segment, persona) and a `sourcing_config_id`.
2. Builds a search query from `segment.free_text_qualifier` (falling back to `market.market`) and
   runs one Google Maps search per geography in `segment.geos`.
3. Normalizes each result: extracts `company_name` and `standardised_domain`, maps the country to
   a 2-letter geography code, and stores rating/reviews/phone/address/category/hours/coordinates
   as `custom_fields`.
4. Skips duplicates — a result is a duplicate if its `standardised_domain` or
   `company_linkedin_tag` already exists for the same `sourcing_config_id`.
5. Inserts new rows into the Supabase `sourcing_companies` table.

See `sourcing_module/module_declaration.json` for the full design reasoning.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in SUPABASE_URL, SUPABASE_KEY, SERPAPI_KEY
```

## Running the app

Everything is driven through `main.py`:

```bash
python main.py
```

You'll get a menu:

```
Sourcing Module
  1) Start FastAPI server
  2) Show recent rows from the db
  3) Run tests
```

- **1) Start FastAPI server** — runs `uvicorn sourcing_module.api.main:app --reload` on
  `http://127.0.0.1:8000`. Interactive API docs are available at `http://127.0.0.1:8000/docs`.
- **2) Show recent rows from the db** — prints the most recent rows from the `sourcing_companies`
  Supabase table as a plain aligned table.
- **3) Run tests** — runs the `pytest` suite (note: this includes one test that hits your real
  Supabase table, so make sure `.env` is configured first).

## Testing the API with a POST request

Once the server is running (option 1), send a request to the `/run` endpoint:

```bash
curl -X POST http://127.0.0.1:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "default_inputs": {
      "sourcing_config_id": "11111111-1111-1111-1111-111111111111",
      "client_id": "client-abc",
      "icp_config": {
        "market": { "market": "coffee shops" },
        "segment": {
          "free_text_qualifier": "specialty coffee roasters",
          "geos": ["US", "GB"]
        },
        "persona": {}
      }
    },
    "module_inputs": {
      "max_results_per_query": 10
    }
  }'
```

Expected response:

```json
{
  "status": "success",
  "total_fetched": 20,
  "total_normalized": 20,
  "total_inserted": 14,
  "total_skipped_duplicate": 6,
  "total_failed": 0
}
```

You can also send this same request from the Swagger UI at `/docs`.
