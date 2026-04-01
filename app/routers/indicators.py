from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date as date_type
from typing import Optional
import re

from app.database import get_db
from app.models import AAIIIndicator
from app.schemas import AAIIIndicatorResponse, AAIIIndicatorListResponse
from app.auth import verify_api_key

router = APIRouter(prefix="/indicators", tags=["indicators"])

NUMERIC_COLUMNS = [
    "bullish", "neutral", "bearish", "total", "mov_avg_8wk",
    "bull_bear_spread", "bullish_avg", "avg_plus_stdev", "avg_minus_stdev",
    "sp500_high", "sp500_low", "sp500_close"
]

SORTABLE_COLUMNS = NUMERIC_COLUMNS + ["date"]


def parse_between(value: Optional[str]) -> Optional[tuple[float, float]]:
    if not value:
        return None
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"Invalid between format: {value}. Expected 'min,max'")
    return float(parts[0]), float(parts[1])


@router.get("", response_model=AAIIIndicatorListResponse)
async def get_indicators(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=100, description="Number of records to return"),
    start_date: Optional[date_type] = Query(None, description="Start date (inclusive)"),
    end_date: Optional[date_type] = Query(None, description="End date (inclusive)"),
    sort_by: str = Query("date", description=f"Column to sort by: {SORTABLE_COLUMNS}"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$", description="Sort order: asc or desc"),
    bullish_min: Optional[float] = None,
    bullish_max: Optional[float] = None,
    bullish_between: Optional[str] = None,
    neutral_min: Optional[float] = None,
    neutral_max: Optional[float] = None,
    neutral_between: Optional[str] = None,
    bearish_min: Optional[float] = None,
    bearish_max: Optional[float] = None,
    bearish_between: Optional[str] = None,
    total_min: Optional[float] = None,
    total_max: Optional[float] = None,
    total_between: Optional[str] = None,
    mov_avg_8wk_min: Optional[float] = None,
    mov_avg_8wk_max: Optional[float] = None,
    mov_avg_8wk_between: Optional[str] = None,
    bull_bear_spread_min: Optional[float] = None,
    bull_bear_spread_max: Optional[float] = None,
    bull_bear_spread_between: Optional[str] = None,
    bullish_avg_min: Optional[float] = None,
    bullish_avg_max: Optional[float] = None,
    bullish_avg_between: Optional[str] = None,
    avg_plus_stdev_min: Optional[float] = None,
    avg_plus_stdev_max: Optional[float] = None,
    avg_plus_stdev_between: Optional[str] = None,
    avg_minus_stdev_min: Optional[float] = None,
    avg_minus_stdev_max: Optional[float] = None,
    avg_minus_stdev_between: Optional[str] = None,
    sp500_high_min: Optional[float] = None,
    sp500_high_max: Optional[float] = None,
    sp500_high_between: Optional[str] = None,
    sp500_low_min: Optional[float] = None,
    sp500_low_max: Optional[float] = None,
    sp500_low_between: Optional[str] = None,
    sp500_close_min: Optional[float] = None,
    sp500_close_max: Optional[float] = None,
    sp500_close_between: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    if sort_by not in SORTABLE_COLUMNS:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by column. Must be one of: {SORTABLE_COLUMNS}")

    query = select(AAIIIndicator)

    if start_date:
        query = query.where(AAIIIndicator.date >= start_date)
    if end_date:
        query = query.where(AAIIIndicator.date <= end_date)

    filter_params = {
        "bullish": (bullish_min, bullish_max, bullish_between),
        "neutral": (neutral_min, neutral_max, neutral_between),
        "bearish": (bearish_min, bearish_max, bearish_between),
        "total": (total_min, total_max, total_between),
        "mov_avg_8wk": (mov_avg_8wk_min, mov_avg_8wk_max, mov_avg_8wk_between),
        "bull_bear_spread": (bull_bear_spread_min, bull_bear_spread_max, bull_bear_spread_between),
        "bullish_avg": (bullish_avg_min, bullish_avg_max, bullish_avg_between),
        "avg_plus_stdev": (avg_plus_stdev_min, avg_plus_stdev_max, avg_plus_stdev_between),
        "avg_minus_stdev": (avg_minus_stdev_min, avg_minus_stdev_max, avg_minus_stdev_between),
        "sp500_high": (sp500_high_min, sp500_high_max, sp500_high_between),
        "sp500_low": (sp500_low_min, sp500_low_max, sp500_low_between),
        "sp500_close": (sp500_close_min, sp500_close_max, sp500_close_between),
    }

    for col_name, (min_val, max_val, between_val) in filter_params.items():
        column = getattr(AAIIIndicator, col_name)
        
        if between_val:
            try:
                low, high = parse_between(between_val)
                query = query.where(column.between(low, high))
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))
        else:
            if min_val is not None:
                query = query.where(column >= min_val)
            if max_val is not None:
                query = query.where(column <= max_val)

    sort_column = getattr(AAIIIndicator, sort_by)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(AAIIIndicator.date)
    count_query = count_query.where(query.whereclause) if query.whereclause is not None else count_query
    
    total_result = await db.execute(select(AAIIIndicator.date))
    all_records = total_result.fetchall()
    total = len(all_records)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    indicators = result.scalars().all()

    return AAIIIndicatorListResponse(
        total=total,
        skip=skip,
        limit=limit,
        data=[AAIIIndicatorResponse.model_validate(ind) for ind in indicators]
    )


@router.get("/latest", response_model=AAIIIndicatorResponse)
async def get_latest_indicator(
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    query = select(AAIIIndicator).order_by(AAIIIndicator.date.desc()).limit(1)
    result = await db.execute(query)
    indicator = result.scalar_one_or_none()
    
    if not indicator:
        raise HTTPException(status_code=404, detail="No indicators found")
    
    return AAIIIndicatorResponse.model_validate(indicator)


@router.get("/range", response_model=AAIIIndicatorListResponse)
async def get_indicators_by_range(
    start_date: date_type = Query(..., description="Start date (inclusive)"),
    end_date: date_type = Query(..., description="End date (inclusive)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    sort_by: str = Query("date"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    if sort_by not in SORTABLE_COLUMNS:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by column. Must be one of: {SORTABLE_COLUMNS}")

    query = select(AAIIIndicator).where(
        and_(
            AAIIIndicator.date >= start_date,
            AAIIIndicator.date <= end_date
        )
    )

    sort_column = getattr(AAIIIndicator, sort_by)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(AAIIIndicator).where(
        and_(
            AAIIIndicator.date >= start_date,
            AAIIIndicator.date <= end_date
        )
    )
    total_result = await db.execute(count_query)
    total = len(total_result.scalars().all())

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    indicators = result.scalars().all()

    return AAIIIndicatorListResponse(
        total=total,
        skip=skip,
        limit=limit,
        data=[AAIIIndicatorResponse.model_validate(ind) for ind in indicators]
    )


@router.get("/{date}", response_model=AAIIIndicatorResponse)
async def get_indicator_by_date(
    date: date_type,
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    query = select(AAIIIndicator).where(AAIIIndicator.date == date)
    result = await db.execute(query)
    indicator = result.scalar_one_or_none()
    
    if not indicator:
        raise HTTPException(status_code=404, detail=f"No indicator found for date {date}")
    
    return AAIIIndicatorResponse.model_validate(indicator)
