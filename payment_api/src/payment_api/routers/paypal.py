from fastapi import APIRouter, Depends, Request, Header
from sqlalchemy.orm import Session
import httpx
from datetime import datetime, timedelta

from models import Payment, Session as DBSession
from db import get_db
from settings import settings

router = APIRouter()

package_durations = {
    "1-day": timedelta(days=1),
    "1-week": timedelta(weeks=1),
    "2-weeks": timedelta(weeks=2),
    "1-month": timedelta(days=30),
    "1-year": timedelta(days=365),
}

@router.post("/webhooks/paypal")
async def paypal_webhook(
    request: Request,
    paypal_auth_algo: str = Header(None),
    paypal_cert_url: str = Header(None),
    paypal_transmission_id: str = Header(None),
    paypal_transmission_sig: str = Header(None),
    paypal_transmission_time: str = Header(None),
    db: Session = Depends(get_db),
):
    body = await request.json()

    async with httpx.AsyncClient() as client:
        try:
            auth_response = await client.post(
                f"{settings.paypal_api_base_url}/v1/oauth2/token",
                headers={"Accept": "application/json", "Accept-Language": "en_US"},
                auth=(settings.paypal_client_id, settings.paypal_client_secret),
                data={"grant_type": "client_credentials"},
            )
            auth_response.raise_for_status()
            access_token = auth_response.json()["access_token"]

            verify_response = await client.post(
                f"{settings.paypal_api_base_url}/v1/notifications/verify-webhook-signature",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {access_token}",
                },
                json={
                    "auth_algo": paypal_auth_algo,
                    "cert_url": paypal_cert_url,
                    "transmission_id": paypal_transmission_id,
                    "transmission_sig": paypal_transmission_sig,
                    "transmission_time": paypal_transmission_time,
                    "webhook_id": settings.paypal_webhook_id,
                    "webhook_event": body,
                },
            )
            verify_response.raise_for_status()
            if verify_response.json()["verification_status"] != "SUCCESS":
                print("Webhook verification failed: status is not SUCCESS")
                return {"status": "verification failed"}
        except httpx.HTTPStatusError as e:
            print(f"Webhook verification failed: {e}")
            return {"status": "verification failed"}

        # Process event
        if body["event_type"] == "CHECKOUT.ORDER.APPROVED":
            order_id = body["resource"]["id"]

            # Capture Order
            try:
                capture_response = await client.post(
                    f"{settings.paypal_api_base_url}/v2/checkout/orders/{order_id}/capture",
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {access_token}",
                    },
                )
                capture_response.raise_for_status()
            except httpx.HTTPStatusError as e:
                print(f"Capture failed: {e}")
                return {"status": "capture failed"}

            payment = db.query(Payment).filter(Payment.paypal_order_id == order_id).first()
            if payment:
                payment.paid = True

                session = db.query(DBSession).filter(DBSession.telegram_id == payment.telegram_id).first()
                if not session:
                    session = DBSession(telegram_id=payment.telegram_id)
                    db.add(session)

                if payment.package == "one-time":
                    session.vip_one_time += 1
                else:
                    duration = package_durations.get(payment.package)
                    if session.expires_at:
                        session.expires_at += duration
                    else:
                        session.expires_at = datetime.utcnow() + duration

                db.commit()

    return {"status": "ok"}
