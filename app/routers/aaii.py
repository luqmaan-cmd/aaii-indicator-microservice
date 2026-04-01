from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date, timedelta
from typing import Optional

from app.database import get_db
from app.models import AAIIIndicator
from app.schemas import (
    AAIILatestResponse,
    AAIISummaryResponse,
    AAIITrendResponse,
    AAIIExtremeResponse
)
from app.auth import verify_api_key

router = APIRouter(prefix="/aaii", tags=["agent-layer"])


def calculate_z_score(value: float, mean: float, stdev: float) -> float:
    if stdev == 0:
        return 0.0
    return (value - mean) / stdev


def get_sentiment_regime(bullish: float, bearish: float) -> str:
    spread = bullish - bearish
    if spread > 10:
        return "bullish"
    elif spread < -10:
        return "bearish"
    return "neutral"


def get_trend_direction(spreads: list[float]) -> tuple[str, str]:
    if len(spreads) < 2:
        return "flat", "weak"
    
    change = spreads[-1] - spreads[0]
    avg_change = change / len(spreads)
    
    if abs(avg_change) < 1:
        direction = "flat"
    elif avg_change > 0:
        direction = "up"
    else:
        direction = "down"
    
    if abs(change) > 10:
        strength = "strong"
    elif abs(change) > 5:
        strength = "moderate"
    else:
        strength = "weak"
    
    return direction, strength


@router.get("/latest", response_model=AAIILatestResponse)
async def get_latest(
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    query = select(AAIIIndicator).order_by(AAIIIndicator.date.desc()).limit(1)
    result = await db.execute(query)
    indicator = result.scalar_one_or_none()
    
    if not indicator:
        raise HTTPException(status_code=404, detail="No indicators found")
    
    return AAIILatestResponse(
        date=indicator.date,
        bullish=indicator.bullish or 0.0,
        neutral=indicator.neutral or 0.0,
        bearish=indicator.bearish or 0.0,
        bull_bear_spread=indicator.bull_bear_spread or 0.0,
        mov_avg_8wk=indicator.mov_avg_8wk or 0.0,
        sp500_close=indicator.sp500_close or 0.0
    )


@router.get("/summary", response_model=AAIISummaryResponse)
async def get_summary(
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    query = select(AAIIIndicator).order_by(AAIIIndicator.date.desc()).limit(1)
    result = await db.execute(query)
    indicator = result.scalar_one_or_none()
    
    if not indicator:
        raise HTTPException(status_code=404, detail="No indicators found")
    
    bullish = indicator.bullish or 0.0
    bearish = indicator.bearish or 0.0
    bullish_avg = indicator.bullish_avg or 0.0
    avg_plus_stdev = indicator.avg_plus_stdev or 0.0
    avg_minus_stdev = indicator.avg_minus_stdev or 0.0
    
    stdev = (avg_plus_stdev - avg_minus_stdev) / 2 if avg_plus_stdev != avg_minus_stdev else 1.0
    z_score = calculate_z_score(bullish, bullish_avg, stdev)
    
    return AAIISummaryResponse(
        date=indicator.date,
        bullish=bullish,
        neutral=indicator.neutral or 0.0,
        bearish=bearish,
        bull_bear_spread=indicator.bull_bear_spread or 0.0,
        mov_avg_8wk=indicator.mov_avg_8wk or 0.0,
        bullish_avg=bullish_avg,
        avg_plus_stdev=avg_plus_stdev,
        avg_minus_stdev=avg_minus_stdev,
        z_score=round(z_score, 2),
        sentiment_regime=get_sentiment_regime(bullish, bearish),
        is_extreme_bullish=bullish >= avg_plus_stdev,
        is_extreme_bearish=bullish <= avg_minus_stdev,
        sp500_close=indicator.sp500_close or 0.0
    )


@router.get("/trend", response_model=AAIITrendResponse)
async def get_trend(
    weeks: int = 4,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    query = select(AAIIIndicator).order_by(AAIIIndicator.date.desc()).limit(weeks)
    result = await db.execute(query)
    indicators = result.scalars().all()
    
    if not indicators:
        raise HTTPException(status_code=404, detail="No indicators found")
    
    spreads = [ind.bull_bear_spread or 0.0 for ind in reversed(indicators)]
    direction, strength = get_trend_direction(spreads)
    
    spread_change = spreads[-1] - spreads[0] if len(spreads) > 1 else 0.0
    
    latest = indicators[0]
    return AAIITrendResponse(
        date=latest.date,
        bullish=latest.bullish or 0.0,
        bearish=latest.bearish or 0.0,
        bull_bear_spread=latest.bull_bear_spread or 0.0,
        trend_direction=direction,
        trend_strength=strength,
        weeks_analyzed=len(indicators),
        spread_change=round(spread_change, 2)
    )


@router.get("/extreme", response_model=AAIIExtremeResponse)
async def get_extreme(
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    latest_query = select(AAIIIndicator).order_by(AAIIIndicator.date.desc()).limit(1)
    result = await db.execute(latest_query)
    latest = result.scalar_one_or_none()
    
    if not latest:
        raise HTTPException(status_code=404, detail="No indicators found")
    
    bullish = latest.bullish or 0.0
    bearish = latest.bearish or 0.0
    avg_plus_stdev = latest.avg_plus_stdev or 0.0
    avg_minus_stdev = latest.avg_minus_stdev or 0.0
    
    is_extreme_bullish = bullish >= avg_plus_stdev
    is_extreme_bearish = bullish <= avg_minus_stdev
    
    last_bullish_query = select(AAIIIndicator).where(
        AAIIIndicator.bullish >= AAIIIndicator.avg_plus_stdev
    ).order_by(AAIIIndicator.date.desc()).limit(1)
    
    last_bearish_query = select(AAIIIndicator).where(
        AAIIIndicator.bullish <= AAIIIndicator.avg_minus_stdev
    ).order_by(AAIIIndicator.date.desc()).limit(1)
    
    last_bullish_result = await db.execute(last_bullish_query)
    last_bullish = last_bullish_result.scalar_one_or_none()
    
    last_bearish_result = await db.execute(last_bearish_query)
    last_bearish = last_bearish_result.scalar_one_or_none()
    
    last_extreme_bullish_date = last_bullish.date if last_bullish else None
    last_extreme_bearish_date = last_bearish.date if last_bearish else None
    
    days_since_extreme_bullish = None
    if last_extreme_bullish_date:
        days_since_extreme_bullish = (latest.date - last_extreme_bullish_date).days
    
    days_since_extreme_bearish = None
    if last_extreme_bearish_date:
        days_since_extreme_bearish = (latest.date - last_extreme_bearish_date).days
    
    return AAIIExtremeResponse(
        date=latest.date,
        bullish=bullish,
        bearish=bearish,
        bull_bear_spread=latest.bull_bear_spread or 0.0,
        is_extreme_bullish=is_extreme_bullish,
        is_extreme_bearish=is_extreme_bearish,
        sentiment_regime=get_sentiment_regime(bullish, bearish),
        last_extreme_bullish_date=last_extreme_bullish_date,
        last_extreme_bearish_date=last_extreme_bearish_date,
        days_since_extreme_bullish=days_since_extreme_bullish,
        days_since_extreme_bearish=days_since_extreme_bearish
    )
