# loader.py
import os
import json
from datetime import datetime
from supabase import create_client
from dotenv import load_dotenv

# --------------------------
# Load environment variables
# --------------------------
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# --------------------------
# Load structured JSON
# --------------------------
structured_path = "data/nba_structured.json"
with open(structured_path, "r", encoding="utf-8") as f:
    parsed_json = json.load(f)

# --------------------------
# Flatten rankings into records
# --------------------------
records = []
for player in parsed_json["rankings"]:
    stats = player.get("stats", {})
    records.append({
        "ranking_id": parsed_json["id"],
        "rank": player["rank"],
        "player": player["player"],
        "summary": player["summary"],
        "points_per_game": stats.get("Points Per Game"),
        "rebounds_per_game": stats.get("Rebounds Per Game"),
        "assists_per_game": stats.get("Assists Per Game"),
        "win_shares": stats.get("Win Shares"),
        "player_efficiency_rating": stats.get("Player Efficiency Rating"),
        "inserted_at": datetime.now().isoformat()
    })

# --------------------------
# Insert or Upsert into Supabase
# --------------------------
try:
    result = supabase.table("nba_rankings").upsert(
        records, on_conflict="player"
    ).execute()
    print(f"✅ Upserted {len(records)} rows to Supabase")
except Exception as e:
    print(f"❌ Error upserting to Supabase: {e}")
