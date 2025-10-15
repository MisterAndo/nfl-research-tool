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
async def search_player(name: str, season: int = 2024):
    """
    Searches for players matching a given name (case-insensitive).
    """
    try:
        # get_player_ids returns a mapping of names to IDs
        players = espn.get_player_ids()
        name_lower = name.lower()

        # Filter by name
        results = [
            {
                "id": a.get("id"),
                "name": a.get("displayName"),
                "team": a.get("team", {}).get("displayName") if a.get("team") else None,
                "position": a.get("position", {}).get("abbreviation") if a.get("position") else None,
            }
            for a in all_athletes
            if name.lower() in a.get("displayName", "").lower()
        ]

        if not results:
            raise HTTPException(status_code=404, detail=f"No players found matching '{name}'")

        return {"results": results}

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
