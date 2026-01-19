from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, BigInteger, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

engine = create_engine("postgresql://user:password@db:5432/vipdb")
Base = declarative_base()

class Session(Base):
    __tablename__ = 'session'

    telegram_id = Column(BigInteger, primary_key=True)
    expires_at = Column(DateTime(timezone=True))
    vip_one_time = Column(Boolean, nullable=False, default=False)

class Payment(Base):
    __tablename__ = 'payment'

    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, nullable=False)
    paypal_order_id = Column(Text, unique=True)
    package = Column(String, nullable=False)
    paid = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

Base.metadata.create_all(bind=engine)