from __future__ import annotations
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Literal
from jsonschema import Draft202012Validator
import json

# --- Setup ---
APP_ROOT = Path(__file__).resolve().parent
DATA_PATH = APP_ROOT.parent / "data" / "match-data.json"
SCHEMA_PATH = APP_ROOT.parent / "data" / "match-schema.json"

app = FastAPI(title="Bolt6 Tennis API", version="0.1.0")

with open(DATA_PATH, "r") as f:
    RAW_ROWS = json.load(f)

with open(SCHEMA_PATH, "r") as sf:
    schema = json.load(sf)

validator = Draft202012Validator(schema)
VALIDATION_ERRORS = [
    f"{list(err.path)}: {err.message}" for err in validator.iter_errors(RAW_ROWS)
]


# Group rows by match_code
MATCHES: Dict[str, List[dict]] = defaultdict(list)
for r in RAW_ROWS:
    MATCHES[r["match_code"]].append(r)

# --- Models ---
class Player(BaseModel):
    id: str
    name: str
    handedness: Literal["R","L"]
    country: str

class MatchSummary(BaseModel):
    match_code: str
    date: str
    tournament: str
    players: List[Player]

class MatchStats(BaseModel):
    points_won: Dict[str, int]

# --- Helpers ---
def _players_from_rows(rows: List[dict]) -> List[Player]:
    r0 = rows[0]
    return [ 
    Player(id=r0["player1_wta_id"], name=r0["player1_name"], handedness=r0["player1_handedness"], country=r0["player1_country"]), 
    Player(id=r0["player2_wta_id"], name=r0["player2_name"], handedness=r0["player2_handedness"], country=r0["player2_country"]), 
    ] 

def _match_summary(rows: List[dict]) -> MatchSummary:
    r0 = rows[0]
    return MatchSummary(
        match_code=r0["match_code"],
        date=r0["date"],
        tournament=r0["tournament"],
        players=_players_from_rows(rows),
    )

def _compute_stats(rows: List[dict]) -> MatchStats:

    # both players with 0 so they always appear
    r0 = rows[0]
    p1, p2 = r0["player1_wta_id"], r0["player2_wta_id"]

    counts: Dict[str, int] = defaultdict(int)
    counts[p1] += 0
    counts[p2] += 0

    for row in rows:
        counts[row["winner_wta_id"]] += 1

    return MatchStats(points_won=dict(counts))

# --- Endpoints ---
@app.get("/")
def health():
    return {"status": "ok", "matches_loaded": len(MATCHES), "schema_errors": VALIDATION_ERRORS}

@app.get("/matches", response_model=List[MatchSummary])
def list_matches() -> List[MatchSummary]:
    summaries: List[MatchSummary] = []
    for match_rows in MATCHES.values():         
        summary = _match_summary(match_rows)    
        summaries.append(summary)               
    return summaries

@app.get("/matches/{match_code}", response_model=MatchSummary)
def get_match(match_code: str):
    if match_code not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    return _match_summary(MATCHES[match_code])

@app.get("/matches/{match_code}/players", response_model=List[Player])
def get_players(match_code: str) -> List[Player]:
    if match_code not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    return _players_from_rows(MATCHES[match_code])

@app.get("/matches/{match_code}/stats", response_model=MatchStats)
def get_stats(match_code: str):
    if match_code not in MATCHES:
        raise HTTPException(status_code=404, detail="Match not found")
    return _compute_stats(MATCHES[match_code])
