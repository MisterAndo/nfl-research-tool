from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pyespn import PYESPN
import httpx

app = FastAPI()

# Allow CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

espn = PYESPN()

@app.get("/api/search_player")
async def search_player(name: str):
    """
    Searches for players matching a given name using ESPN's internal player ID mapping.
    """
    try:
        # Returns a dict: { "Patrick Mahomes": 3139477, ... }
        players = espn.get_player_ids()
        name_lower = name.lower()

        # Filter by name
        matches = [
            {"name": pname, "id": pid}
            for pname, pid in players.items()
            if name_lower in pname.lower()
        ]

        if not matches:
            raise HTTPException(status_code=404, detail=f"No players found matching '{name}'")

        # Add basic info for the first few matches
        enriched = []
        for player in matches[:5]:
            try:
                info = espn.get_player_info(player["id"])
                enriched.append({
                    "id": player["id"],
                    "name": player["name"],
                    "team": info.get("team", {}).get("displayName") if info.get("team") else None,
                    "position": info.get("position", {}).get("abbreviation") if info.get("position") else None,
                })
            except Exception:
                enriched.append(player)

        return {"results": enriched}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/player_stats")
async def player_stats(player_id: int, season: int = 2024):
    """
    Returns stats for a specific player and season.
    """
    try:
        stats = espn.get_players_historical_stats(player_id, season)
        return {"player_id": player_id, "season": season, "stats": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/player_news")
async def player_news(name: str):
    """
    Returns the 10 most recent news articles about a player.
    """
    try:
        # Replace "demo" with your own API key if you have one from newsapi.org
        url = f"https://newsapi.org/v2/everything?q={name}&apiKey=demo"
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            data = response.json()
        return {"articles": data.get("articles", [])[:10]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    """
    Health check endpoint.
    """
    return {"message": "NFL Research Tool Backend Running"}
