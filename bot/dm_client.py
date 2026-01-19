import httpx
from settings import settings
import asyncio

import httpx
from settings import settings
import asyncio
import logging

logger = logging.getLogger(__name__)

class DailymotionClient:
    def __init__(self):
        self.api_url = "https://api.dailymotion.com"
        self.access_token = None
        self._client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        await self._client.aclose()

    async def get_access_token(self):
        for attempt in range(3):
            try:
                response = await self._client.post(
                    f"{self.api_url}/oauth/token",
                    data={
                        "grant_type": "password",
                        "client_id": settings.dm_client_id,
                        "client_secret": settings.dm_client_secret,
                        "username": settings.dm_username,
                        "password": settings.dm_password,
                        "scope": settings.dm_scope,
                    },
                )
                response.raise_for_status()
                self.access_token = response.json()["access_token"]
                return
            except httpx.HTTPStatusError as e:
                logger.error(f"Error getting token: {e.response.text}")
                if e.response.status_code >= 500 and attempt < 2:
                    await asyncio.sleep(10)
                else:
                    raise

    async def list_videos(self):
        if not self.access_token:
            await self.get_access_token()

        all_videos = []
        page = 1
        while True:
            try:
                logger.info(f"Fetching videos page {page}...")
                response = await self._client.get(
                    f"{self.api_url}/user/{settings.dm_username}/videos",
                    headers={"Authorization": f"Bearer {self.access_token}"},
                    params={"fields": "title,id,url,thumbnail_360_url", "limit": 100, "page": page, "sort": "old"},
                )
                response.raise_for_status()
                data = response.json()
                all_videos.extend(data["list"])
                if not data["has_more"]:
                    break
                page += 1
            except httpx.HTTPStatusError as e:
                logger.error(f"Error fetching videos page {page}: {e.response.text}")
                if e.response.status_code == 401:
                    logger.info("Token expired, refreshing...")
                    await self.get_access_token()
                    # Retry the request with the new token
                    continue
                else:
                    raise
        return all_videos

dm_client = DailymotionClient()


dm_client = DailymotionClient()
