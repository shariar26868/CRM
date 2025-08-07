from fastapi import Query, HTTPException
from app.config.settings import settings

async def get_website(website: str = Query(default="canada777", description="Select website (e.g., canada777, america777)")):
    if website not in settings.WEBSITES:
        raise HTTPException(status_code=400, detail=f"Website {website} not configured")
    return website