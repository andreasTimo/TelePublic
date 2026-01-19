import sys
import datetime
from sqlalchemy.orm import Session as DBSession
from db import SessionLocal
from models import Session as UserSession

def extend_vip(telegram_id: int, days: int):
    db: DBSession = SessionLocal()
    try:
        user = db.query(UserSession).filter(UserSession.telegram_id == telegram_id).first()
        
        now = datetime.datetime.now(datetime.timezone.utc)
        
        if user:
            # If user exists
            if user.expires_at and user.expires_at > now:
                # Extend existing active subscription
                user.expires_at += datetime.timedelta(days=days)
                print(f"Extended existing VIP for User {telegram_id}. New expiry: {user.expires_at}")
            else:
                # Reactivate expired or non-existent subscription
                user.expires_at = now + datetime.timedelta(days=days)
                print(f"Reactivated VIP for User {telegram_id}. New expiry: {user.expires_at}")
        else:
            # Create new user
            user = UserSession(
                telegram_id=telegram_id,
                expires_at=now + datetime.timedelta(days=days),
                vip_one_time=0
            )
            db.add(user)
            print(f"Created new VIP User {telegram_id}. Expiry: {user.expires_at}")
        
        db.commit()
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 extend_vip.py <Telegram_ID> <Days>")
        sys.exit(1)
    
    try:
        t_id = int(sys.argv[1])
        d_count = int(sys.argv[2])
        extend_vip(t_id, d_count)
    except ValueError:
        print("Error: Telegram_ID and Days must be integers.")
        sys.exit(1)
