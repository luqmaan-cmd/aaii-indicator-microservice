from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional, Literal


class AAIIIndicatorBase(BaseModel):
    date: date
    bullish: Optional[float] = None
    neutral: Optional[float] = None
    bearish: Optional[float] = None
    total: Optional[float] = None
    mov_avg_8wk: Optional[float] = Field(None, alias="mov_avg_8wk")
    bull_bear_spread: Optional[float] = None
    bullish_avg: Optional[float] = None
    avg_plus_stdev: Optional[float] = None
    avg_minus_stdev: Optional[float] = None
    sp500_high: Optional[float] = None
    sp500_low: Optional[float] = None
    sp500_close: Optional[float] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        populate_by_name = True


class AAIIIndicatorResponse(AAIIIndicatorBase):
    pass


class AAIIIndicatorListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    data: list[AAIIIndicatorResponse]


class AAIILatestResponse(BaseModel):
    date: date
    bullish: float
    neutral: float
    bearish: float
    bull_bear_spread: float
    mov_avg_8wk: float
    sp500_close: float


class AAIISummaryResponse(BaseModel):
    date: date
    bullish: float
    neutral: float
    bearish: float
    bull_bear_spread: float
    mov_avg_8wk: float
    bullish_avg: float
    avg_plus_stdev: float
    avg_minus_stdev: float
    z_score: Optional[float] = None
    sentiment_regime: Literal["bullish", "neutral", "bearish"]
    is_extreme_bullish: bool
    is_extreme_bearish: bool
    sp500_close: float


class AAIITrendResponse(BaseModel):
    date: date
    bullish: float
    bearish: float
    bull_bear_spread: float
    trend_direction: Literal["up", "down", "flat"]
    trend_strength: Literal["strong", "moderate", "weak"]
    weeks_analyzed: int
    spread_change: float


class AAIIExtremeResponse(BaseModel):
    date: date
    bullish: float
    bearish: float
    bull_bear_spread: float
    is_extreme_bullish: bool
    is_extreme_bearish: bool
    sentiment_regime: Literal["bullish", "neutral", "bearish"]
    last_extreme_bullish_date: Optional[date] = None
    last_extreme_bearish_date: Optional[date] = None
    days_since_extreme_bullish: Optional[int] = None
    days_since_extreme_bearish: Optional[int] = None
