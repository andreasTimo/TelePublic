import pytest
from unittest.mock import MagicMock
from bot.models import Session
from datetime import datetime, timedelta

def test_vip_status_logic():
    # Test case 1: User with timed VIP
    session1 = Session(telegram_id=1, expires_at=datetime.utcnow() + timedelta(days=1))
    assert session1.expires_at > datetime.utcnow()

    # Test case 2: User with one-time VIP
    session2 = Session(telegram_id=2, vip_one_time=True)
    assert session2.vip_one_time is True

    # Test case 3: User with both timed and one-time VIP
    session3 = Session(telegram_id=3, expires_at=datetime.utcnow() + timedelta(days=1), vip_one_time=True)
    assert session3.expires_at > datetime.utcnow()
    assert session3.vip_one_time is True

    # Test case 4: User with expired timed VIP
    session4 = Session(telegram_id=4, expires_at=datetime.utcnow() - timedelta(days=1))
    assert session4.expires_at < datetime.utcnow()
