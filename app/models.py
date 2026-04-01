from sqlalchemy import Column, Date, Double, DateTime
from app.database import Base


class AAIIIndicator(Base):
    __tablename__ = "aaii_indicator"

    date = Column(Date, primary_key=True, index=True)
    bullish = Column(Double, nullable=True)
    neutral = Column(Double, nullable=True)
    bearish = Column(Double, nullable=True)
    total = Column(Double, nullable=True)
    mov_avg_8wk = Column(Double, nullable=True)
    bull_bear_spread = Column(Double, nullable=True)
    bullish_avg = Column(Double, nullable=True)
    avg_plus_stdev = Column(Double, nullable=True)
    avg_minus_stdev = Column(Double, nullable=True)
    sp500_high = Column(Double, nullable=True)
    sp500_low = Column(Double, nullable=True)
    sp500_close = Column(Double, nullable=True)
    created_at = Column(DateTime, nullable=True)
