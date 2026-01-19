import pytest
from unittest.mock import AsyncMock, patch
from bot.dm_client import DailymotionClient

@pytest.mark.asyncio
async def test_get_access_token():
    with patch('httpx.AsyncClient') as mock_client:
        mock_response = AsyncMock()
        mock_response.json.return_value = {"access_token": "test_token"}
        mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

        dm_client = DailymotionClient()
        await dm_client.get_access_token()

        assert dm_client.access_token == "test_token"

@pytest.mark.asyncio
async def test_list_videos():
    with patch('httpx.AsyncClient') as mock_client:
        mock_response = AsyncMock()
        mock_response.json.return_value = {"list": [{"title": "test_video"}], "has_more": False}
        mock_client.return_value.__aenter__.return_value.get.return_value = mock_response

        dm_client = DailymotionClient()
        dm_client.access_token = "test_token"
        videos = await dm_client.list_videos()

        assert len(videos) == 1
        assert videos[0]["title"] == "test_video"

@pytest.mark.asyncio
async def test_search_videos():
    with patch('httpx.AsyncClient') as mock_client:
        mock_response = AsyncMock()
        mock_response.json.return_value = {"list": [{"title": "test_video"}]}
        mock_client.return_value.__aenter__.return_value.get.return_value = mock_response

        dm_client = DailymotionClient()
        dm_client.access_token = "test_token"
        videos = await dm_client.search_videos("test")

        assert len(videos) == 1
        assert videos[0]["title"] == "test_video"
