import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from payment_api.src.payment_api.main import app

client = TestClient(app)

@patch('httpx.AsyncClient')
def test_create_order(mock_client):
    mock_auth_response = AsyncMock()
    mock_auth_response.json.return_value = {"access_token": "test_token"}
    mock_order_response = AsyncMock()
    mock_order_response.json.return_value = {"id": "test_order_id", "links": [{"rel": "approve", "href": "test_approve_url"}]}
    mock_client.return_value.__aenter__.return_value.post.side_effect = [mock_auth_response, mock_order_response]

    response = client.post("/orders", params={"telegram_id": 12345, "package": "1-day"})

    assert response.status_code == 200
    assert response.json() == {"approve_url": "test_approve_url"}
