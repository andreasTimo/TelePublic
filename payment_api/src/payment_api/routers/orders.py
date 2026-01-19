from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import httpx
from pydantic import BaseModel

from models import Payment
from db import get_db
from settings import settings

router = APIRouter()

class OrderCreate(BaseModel):
    telegram_id: int
    package: str

package_prices = {
    "one-time": "1.00",
    "1-day": "3.00",
    "1-week": "5.00",
    "2-weeks": "8.99",
    "1-month": "15.00",
    "6-months": "79.99",
    "1-year": "129.99",
}

@router.post("/orders")
async def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    price = package_prices.get(order.package)
    if not price:
        return {"error": "Invalid package"}

    transport = httpx.AsyncHTTPTransport(retries=3)
    async with httpx.AsyncClient(transport=transport, timeout=10.0) as client:
        # Get Access Token
        auth_response = await client.post(
            f"{settings.paypal_api_base_url}/v1/oauth2/token",
            headers={"Accept": "application/json", "Accept-Language": "en_US"},
            auth=(settings.paypal_client_id, settings.paypal_client_secret),
            data={"grant_type": "client_credentials"},
        )
        auth_response.raise_for_status()
        access_token = auth_response.json()["access_token"]

        # Create Order
        order_response = await client.post(
            f"{settings.paypal_api_base_url}/v2/checkout/orders",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}",
            },
            json={
                "intent": "CAPTURE",
                "purchase_units": [
                    {
                        "amount": {
                            "currency_code": "USD",
                            "value": price,
                        }
                    }
                ],
                "application_context": {
                    "return_url": "https://t.me/VertiDrama_bot",
                    "cancel_url": "https://t.me/VertiDrama_bot",
                },
            },
        )
        order_response.raise_for_status()
        order_data = order_response.json()

        # Save payment to db
        db_payment = Payment(
            telegram_id=order.telegram_id,
            paypal_order_id=order_data["id"],
            package=order.package,
        )
        db.add(db_payment)
        db.commit()

        return {"approve_url": [link["href"] for link in order_data["links"] if link["rel"] == "approve"][0]}
