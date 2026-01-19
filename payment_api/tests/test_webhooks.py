import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi.testclient import TestClient
from payment_api.src.payment_api.main import app
from payment_api.src.payment_api.models import Payment, Session

client = TestClient(app)

@patch('httpx.AsyncClient')
@patch('payment_api.src.payment_api.db.get_db')
def test_paypal_webhook(mock_get_db, mock_client):
    mock_db = MagicMock()
    mock_get_db.return_value = iter([mock_db])

    mock_auth_response = AsyncMock()
    mock_auth_response.json.return_value = {"access_token": "test_token"}
    mock_verify_response = AsyncMock()
    mock_verify_response.json.return_value = {"verification_status": "SUCCESS"}
    mock_client.return_value.__aenter__.return_value.post.side_effect = [mock_auth_response, mock_verify_response]

    webhook_body = {
        "event_type": "CHECKOUT.ORDER.APPROVED",
        "resource": {"id": "test_order_id"}
    }

    payment = Payment(telegram_id=12345, paypal_order_id="test_order_id", package="1-day")
    mock_db.query.return_value.filter.return_value.first.return_value = payment

    response = client.post("/webhooks/paypal", json=webhook_body)

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert payment.paid is True
