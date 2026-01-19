from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from routers import orders, paypal

app = FastAPI()

app.include_router(orders.router)
app.include_router(paypal.router)

@app.get("/healthz")
async def health():
    return {"status": "ok"}

@app.get("/payment/success", response_class=HTMLResponse)
async def payment_success():
    return """
    <html>
        <head><title>Payment Successful</title></head>
        <body>
            <h1>Payment Successful</h1>
            <p>Thank you for your purchase. You can now return to Telegram.</p>
        </body>
    </html>
    """

@app.get("/payment/cancel", response_class=HTMLResponse)
async def payment_cancel():
    return """
    <html>
        <head><title>Payment Cancelled</title></head>
        <body>
            <h1>Payment Cancelled</h1>
            <p>Your payment was cancelled. You can return to Telegram.</p>
        </body>
    </html>
    """
