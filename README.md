# Bolt6 Tennis API – Take-Home (FastAPI)

A small, clean FastAPI service that loads **flat tennis point events** from JSON, performs a **non-fatal JSON Schema validation**, and exposes endpoints for **match summaries**, **players**, and **points-won stats**. Includes a compact pytest suite.

---

## Project Structure

```
bolt6-tennis-api/
├─ app/
│  └─ main.py
├─ tests/
│  └─ test_api.py
└─ data/
   ├─ match-data.json       # provided sample data (array of point rows)
   └─ match-schema.json     # provided JSON Schema for rows
```

The app expects the files to be named exactly as above.

---

## Quickstart

```bash
# Python 3.8+
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

# run the API
uvicorn app.main:app --reload

# interactive docs
# http://127.0.0.1:8000/docs
```

On startup, the app:
1) Loads `data/match-data.json`  
2) Validates it against `data/match-schema.json` (Draft 2020-12) using `iter_errors` (collects all issues; validation is **non-fatal**)  
3) Groups rows by `match_code` in memory for quick lookup

---

## Endpoints

### `GET /`
Health + validation summary.

**Example:**
```json
{
  "status": "ok",
  "matches_loaded": 1,
  "schema_errors": []
}
```

---

### `GET /matches`
List all matches as lightweight summaries (includes players).

**Response shape (example):**
```json
[
  {
    "match_code": "EXO-1001",
    "date": "2025-01-15",
    "tournament": "Exhibition Open",
    "players": [
      {"id":"WTA-100001","name":"Serena Williams","handedness":"R","country":"USA"},
      {"id":"WTA-100002","name":"Naomi Osaka","handedness":"R","country":"JPN"}
    ]
  }
]
```

---

### `GET /matches/{match_code}`
Single match summary.

---

### `GET /matches/{match_code}/players`
Two players for the match. Each object includes:
- `id` (WTA id)  
- `name`  
- `handedness` (`"R"` or `"L"`)  
- `country` (3-letter code)

---

### `GET /matches/{match_code}/stats`
Total **points won** per player for the match.

**Example:**
```json
{
  "points_won": {
    "WTA-100001": 8,
    "WTA-100002": 6
  }
}
```

Notes:
- Both players always appear, even if one has 0 points.

---

## Tests

Run all tests:

```bash
pytest -q
```

### What the tests cover

- **Health:** service up, `matches_loaded` equals in-memory state, `schema_errors` key present  
- **List & Detail:** `/matches` returns a list; a known match (e.g. `EXO-1001`) is present; `/matches/{code}` returns exactly two players  
- **404:** non-existent match returns `{"detail":"Match not found"}`  
- **Stats invariant:** sum of `points_won` equals the number of point rows for that match  
- **Players schema:** `handedness` in `("R","L")`, non-empty `id`/`name`, and 3-letter `country`

> The tests assume the sample dataset includes a match with code `EXO-1001`.

---

## Requirements

`requirements.txt`:

```txt
# Runtime
fastapi>=0.111.0
uvicorn>=0.30.0
pydantic>=2.7.0
jsonschema>=4.22.0

# Testing
pytest>=8.0.0
httpx>=0.27.0
```

---
