import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from bot.main import app as bot_app
from payment_api.src.payment_api.main import app as payment_api_app
from bot.models import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

bot_app.dependency_overrides[get_db] = override_get_db
payment_api_app.dependency_overrides[get_db] = override_get_db

bot_client = TestClient(bot_app)
payment_api_client = TestClient(payment_api_app)

def test_end_to_end():
    # 1. User starts the bot and gets ID
    response = bot_client.post("/telegram/webhook", json={"update_id": 1, "message": {"message_id": 1, "date": 1, "chat": {"id": 12345, "type": "private"}, "text": "/id"}})
    assert response.status_code == 200

    # 2. User buys VIP
    response = bot_client.post("/telegram/webhook", json={"update_id": 2, "message": {"message_id": 2, "date": 2, "chat": {"id": 12345, "type": "private"}, "text": "/vip"}})
    assert response.status_code == 200

    # 3. User clicks button
    # This part is hard to test in an integration test, as it requires user interaction.
    # We will simulate the callback from telegram and the call to the payment api.

    # 4. Payment API creates order
    response = payment_api_client.post("/orders", params={"telegram_id": 12345, "package": "1-day"})
    assert response.status_code == 200
    approve_url = response.json()["approve_url"]

    # 5. PayPal webhook
    webhook_body = {
        "event_type": "CHECKOUT.ORDER.APPROVED",
        "resource": {"id": "test_order_id"}
    }
    response = payment_api_client.post("/webhooks/paypal", json=webhook_body)
    assert response.status_code == 200

    # 6. User checks status
    response = bot_client.post("/telegram/webhook", json={"update_id": 3, "message": {"message_id": 3, "date": 3, "chat": {"id": 12345, "type": "private"}, "text": "/status"}})
    assert response.status_code == 200
