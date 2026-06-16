# AAII Indicator API Documentation

## Table of Contents

1. Overview
2. Base URL
3. Authentication
4. Browser / HTTPS Access
5. HTTP Methods
6. Request Format
7. Response Format
8. Response Fields
9. HTTP Status Codes
10. Pagination
11. Filtering
12. Endpoints
13. Error Handling

---

## Overview

The AAII Indicator API provides access to American Association of Individual Investors (AAII) sentiment survey data. The API offers two layers of access:

| Layer | Base Path | Description |
|-------|-----------|-------------|
| **Raw Data Layer** | `/indicators` | Direct access to underlying data with flexible filtering and pagination |
| **Agent Layer** | `/aaii` | Opinionated, signal-driven endpoints optimized for AI/agent consumption |

### Key Features

- Read-only REST API
- API key authentication (header or query parameter)
- Flexible filtering and pagination
- Derived metrics (z-score, sentiment regime, trend analysis)
- Extreme sentiment detection

---

## Base URL

```
https://aaii-indicator-api-832081557693.europe-west2.run.app
```

For local development:
```
http://localhost:8000
```

When running via Docker (see below), the app listens on port 8080 internally and is mapped to `localhost:8001`.

---

## Authentication

All endpoints (except health check) require API key authentication.

### Authentication Methods

| Method | Format | Example |
|--------|--------|---------|
| **HTTP Header** | `X-API-Key: YOUR_API_KEY` | `curl -H "X-API-Key: abc123" ...` |
| **Query Parameter** | `?api_key=YOUR_API_KEY` | `curl "...?api_key=abc123"` |

### Example Requests

**Using Header:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/latest
```

**Using Query Parameter:**
```bash
curl "https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/latest?api_key=YOUR_API_KEY"
```

### Authentication Errors

| Status Code | Error Message |
|-------------|---------------|
| 401 | `{"detail": "API Key required. Provide 'api_key' query parameter or 'X-API-Key' header."}` |
| 403 | `{"detail": "Invalid API Key"}` |

---

## Browser / HTTPS Access

All endpoints are GET-only and accept the API key as a query parameter, so you can open them directly in a browser.

### Quick Access URLs

| Endpoint | URL |
|----------|-----|
| Health Check | `https://aaii-indicator-api-832081557693.europe-west2.run.app/` |
| Latest Indicator | `https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators/latest?api_key=YOUR_API_KEY` |
| Indicators List | `https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators?api_key=YOUR_API_KEY` |
| Indicator by Date | `https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators/{YYYY-MM-DD}?api_key=YOUR_API_KEY` |
| Date Range | `https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators/range?start_date={YYYY-MM-DD}&end_date={YYYY-MM-DD}&api_key=YOUR_API_KEY` |
| AAII Latest | `https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/latest?api_key=YOUR_API_KEY` |
| AAII Summary | `https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/summary?api_key=YOUR_API_KEY` |
| AAII Trend | `https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/trend?api_key=YOUR_API_KEY` |
| AAII Extreme | `https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/extreme?api_key=YOUR_API_KEY` |

Replace `YOUR_API_KEY` with your actual API key. All responses are JSON.

---

## HTTP Methods

This API supports **only GET requests**.

| Method | Supported | Description |
|--------|-----------|-------------|
| GET | ✅ | Retrieve data |
| POST | ❌ | Not supported |
| PUT | ❌ | Not supported |
| PATCH | ❌ | Not supported |
| DELETE | ❌ | Not supported |

---

## Request Format

### Headers

| Header | Required | Description |
|--------|----------|-------------|
| `X-API-Key` | Yes* | API key for authentication |
| `Accept` | No | Response format (default: `application/json`) |

*Required unless using `api_key` query parameter

### Query Parameters

Query parameters are used for:
- Authentication (`api_key`)
- Pagination (`skip`, `limit`)
- Filtering (`start_date`, `end_date`, numeric filters)
- Sorting (`sort_by`, `sort_order`)

### Path Parameters

Some endpoints accept path parameters:
- `/indicators/{date}` - Date in `YYYY-MM-DD` format

---

## Response Format

All responses are returned in **JSON format** with `Content-Type: application/json`.

### Success Response Structure

**Single Object:**
```json
{
    "date": "2026-03-26",
    "bullish": 32.1,
    "bearish": 49.79,
    ...
}
```

**Paginated List:**
```json
{
    "total": 150,
    "skip": 0,
    "limit": 50,
    "data": [...]
}
```

### Error Response Structure

```json
{
    "detail": "Error message describing the issue"
}
```

---

## Response Fields

### Raw Data Layer Fields

| Field | Type | Description |
|-------|------|-------------|
| `date` | string (date) | Survey date in YYYY-MM-DD format (primary key) |
| `bullish` | float | Percentage of respondents bullish on market |
| `neutral` | float | Percentage of respondents neutral |
| `bearish` | float | Percentage of respondents bearish on market |
| `total` | float | Total percentage (should be ~100) |
| `mov_avg_8wk` | float | 8-week moving average of bullish sentiment |
| `bull_bear_spread` | float | Bullish minus bearish percentage |
| `bullish_avg` | float | Historical average bullish percentage |
| `avg_plus_stdev` | float | Historical average + 1 standard deviation |
| `avg_minus_stdev` | float | Historical average - 1 standard deviation |
| `sp500_high` | float | S&P 500 high for the week |
| `sp500_low` | float | S&P 500 low for the week |
| `sp500_close` | float | S&P 500 close for the week |
| `created_at` | string (datetime) | Record creation timestamp |

### Agent Layer Derived Fields

| Field | Type | Description |
|-------|------|-------------|
| `z_score` | float | Standard deviations from historical mean bullish sentiment |
| `sentiment_regime` | string | Current sentiment: `"bullish"`, `"bearish"`, or `"neutral"` |
| `is_extreme_bullish` | boolean | True if bullish >= avg + 1 std dev |
| `is_extreme_bearish` | boolean | True if bullish <= avg - 1 std dev |
| `trend_direction` | string | Trend over period: `"up"`, `"down"`, or `"flat"` |
| `trend_strength` | string | Trend strength: `"strong"`, `"moderate"`, or `"weak"` |
| `weeks_analyzed` | integer | Number of weeks used in trend calculation |
| `spread_change` | float | Change in bull-bear spread over analyzed period |
| `last_extreme_bullish_date` | string (date) | Most recent date when bullish was extreme |
| `last_extreme_bearish_date` | string (date) | Most recent date when bearish was extreme |
| `days_since_extreme_bullish` | integer | Days since last extreme bullish reading |
| `days_since_extreme_bearish` | integer | Days since last extreme bearish reading |

### Derived Metric Thresholds

**Sentiment Regime** (`sentiment_regime`):

| Regime | Condition |
|--------|-----------|
| `"bullish"` | Bull-bear spread > 10 |
| `"bearish"` | Bull-bear spread < -10 |
| `"neutral"` | Bull-bear spread between -10 and 10 |

**Trend Strength** (`trend_strength`):

| Strength | Condition |
|----------|-----------|
| `"strong"` | Absolute spread change > 10 |
| `"moderate"` | Absolute spread change > 5 and ≤ 10 |
| `"weak"` | Absolute spread change ≤ 5 |

**Trend Direction** (`trend_direction`):

| Direction | Condition |
|-----------|-----------|
| `"up"` | Average weekly spread change > 1 |
| `"down"` | Average weekly spread change < -1 |
| `"flat"` | Average weekly spread change between -1 and 1 |

---

## HTTP Status Codes

| Status Code | Meaning | Description |
|-------------|---------|-------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid query parameters or malformed request |
| 401 | Unauthorized | API key missing |
| 403 | Forbidden | Invalid API key |
| 404 | Not Found | Resource doesn't exist (e.g., no data for date) |
| 422 | Unprocessable Entity | Validation error in request parameters |
| 500 | Internal Server Error | Server-side error |

---

## Pagination

Endpoints that return lists support pagination via `skip` and `limit` parameters.

### Pagination Parameters

| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `skip` | integer | 0 | - | Number of records to skip (offset) |
| `limit` | integer | 50 | 100 | Number of records to return |

### Paginated Response Format

```json
{
    "total": 150,
    "skip": 0,
    "limit": 50,
    "data": [...]
}
```

| Field | Description |
|-------|-------------|
| `total` | Total number of records in the dataset (note: not affected by filters on `/indicators`) |
| `skip` | Number of records skipped |
| `limit` | Maximum records returned |
| `data` | Array of records |

### Example: Paginating Through Results

```bash
# First page
curl "https://.../indicators?skip=0&limit=50"

# Second page
curl "https://.../indicators?skip=50&limit=50"

# Third page
curl "https://.../indicators?skip=100&limit=50"
```

---

## Filtering

### Date Filtering

| Parameter | Type | Format | Description |
|-----------|------|--------|-------------|
| `start_date` | date | YYYY-MM-DD | Filter records from this date (inclusive) |
| `end_date` | date | YYYY-MM-DD | Filter records until this date (inclusive) |

**Example:**
```bash
curl "https://.../indicators?start_date=2026-01-01&end_date=2026-03-31"
```

### Numeric Filtering

Each numeric column supports three filter types:

| Filter Type | Format | Example |
|-------------|--------|---------|
| Minimum | `{column}_min=value` | `bullish_min=30` |
| Maximum | `{column}_max=value` | `bullish_max=50` |
| Range | `{column}_between=min,max` | `bullish_between=30,50` |

### Available Numeric Columns

- `bullish`, `neutral`, `bearish`, `total`
- `mov_avg_8wk`, `bull_bear_spread`
- `bullish_avg`, `avg_plus_stdev`, `avg_minus_stdev`
- `sp500_high`, `sp500_low`, `sp500_close`

### Sorting

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sort_by` | string | `date` | Column to sort by |
| `sort_order` | string | `desc` | Sort order: `"asc"` or `"desc"` |

**Example:**
```bash
curl "https://.../indicators?sort_by=bullish&sort_order=desc"
```

---

## Endpoints

### Health Check

```
GET /
```

Returns service health status. **No authentication required.**

**Response:**
```json
{
    "status": "healthy",
    "service": "aaii-indicator-api",
    "version": "1.0.0"
}
```

---

### Raw Data Layer Endpoints

#### GET /indicators

Paginated list of all AAII indicator records with filtering options.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `skip` | int | 0 | Records to skip |
| `limit` | int | 50 | Records to return (max: 100) |
| `start_date` | date | - | Start date filter |
| `end_date` | date | - | End date filter |
| `sort_by` | string | `date` | Sort column |
| `sort_order` | string | `desc` | Sort order |

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  "https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators?start_date=2026-01-01&end_date=2026-03-31&bullish_min=30"
```

---

#### GET /indicators/latest

Returns the most recent AAII indicator record.

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators/latest
```

---

#### GET /indicators/range

Returns records within a specified date range.

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `start_date` | date | Yes | - | Start date (inclusive) |
| `end_date` | date | Yes | - | End date (inclusive) |
| `skip` | int | No | 0 | Records to skip |
| `limit` | int | No | 50 | Records to return (max: 100) |
| `sort_by` | string | No | `date` | Sort column (same options as `/indicators`) |
| `sort_order` | string | No | `desc` | Sort order: `"asc"` or `"desc"` |

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  "https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators/range?start_date=2026-01-01&end_date=2026-03-31"
```

---

#### GET /indicators/{date}

Returns the indicator record for a specific date.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `date` | date | Date in YYYY-MM-DD format |

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  https://aaii-indicator-api-832081557693.europe-west2.run.app/indicators/2026-03-26
```

---

### Agent Layer Endpoints

#### GET /aaii/latest

Returns current sentiment values without derived metrics.

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/latest
```

**Response:**
```json
{
    "date": "2026-03-26",
    "bullish": 32.1,
    "neutral": 18.11,
    "bearish": 49.79,
    "bull_bear_spread": -17.7,
    "mov_avg_8wk": 34.18,
    "sp500_close": 6591.9
}
```

---

#### GET /aaii/summary

Returns comprehensive sentiment analysis with derived metrics.

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/summary
```

**Response:**
```json
{
    "date": "2026-03-26",
    "bullish": 32.1,
    "neutral": 18.11,
    "bearish": 49.79,
    "bull_bear_spread": -17.7,
    "mov_avg_8wk": 34.18,
    "bullish_avg": 37.62,
    "avg_plus_stdev": 47.65,
    "avg_minus_stdev": 27.6,
    "z_score": -0.55,
    "sentiment_regime": "bearish",
    "is_extreme_bullish": false,
    "is_extreme_bearish": false,
    "sp500_close": 6591.9
}
```

---

#### GET /aaii/trend

Analyzes sentiment trend direction and strength.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `weeks` | int | 4 | Number of weeks to analyze |

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  "https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/trend?weeks=4"
```

**Response:**
```json
{
    "date": "2026-03-26",
    "bullish": 32.1,
    "bearish": 49.79,
    "bull_bear_spread": -17.7,
    "trend_direction": "down",
    "trend_strength": "strong",
    "weeks_analyzed": 4,
    "spread_change": -15.22
}
```

---

#### GET /aaii/extreme

Detects extreme sentiment conditions with historical context.

**Example:**
```bash
curl -H "X-API-Key: YOUR_API_KEY" \
  https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/extreme
```

**Response:**
```json
{
    "date": "2026-03-26",
    "bullish": 32.1,
    "bearish": 49.79,
    "bull_bear_spread": -17.7,
    "is_extreme_bullish": false,
    "is_extreme_bearish": false,
    "sentiment_regime": "bearish",
    "last_extreme_bullish_date": "2026-01-15",
    "last_extreme_bearish_date": "2025-05-01",
    "days_since_extreme_bullish": 70,
    "days_since_extreme_bearish": 329
}
```

---

## Error Handling

### Error Response Format

All errors return a JSON object with a `detail` field:

```json
{
    "detail": "Error message describing the issue"
}
```

### Common Errors

| Status Code | Error | Example |
|-------------|-------|---------|
| 400 | Invalid parameter | `{"detail": "Invalid date format"}` |
| 401 | Missing API key | `{"detail": "API Key required..."}` |
| 403 | Invalid API key | `{"detail": "Invalid API Key"}` |
| 404 | Resource not found | `{"detail": "No indicator found for date 2026-03-26"}` |
| 422 | Validation error | `{"detail": [{"loc": ["query", "limit"], "msg": "ensure this value is less than or equal to 100"}]}` |
| 500 | Server error | `{"detail": "Internal server error"}` |

### Handling Errors

```python
import requests

response = requests.get(
    "https://aaii-indicator-api-832081557693.europe-west2.run.app/aaii/latest",
    headers={"X-API-Key": "YOUR_API_KEY"}
)

if response.status_code == 200:
    data = response.json()
elif response.status_code == 401:
    print("Authentication required")
elif response.status_code == 403:
    print("Invalid API key")
elif response.status_code == 404:
    print("Resource not found")
else:
    print(f"Error: {response.json().get('detail')}")
```

---

## CORS

The API allows cross-origin requests from any origin (`*`). Only `GET` methods are permitted.

---

## Rate Limiting

Currently, no rate limiting is implemented. For production deployments, consider adding rate limiting middleware.

---

## Running with Docker

### Build

```bash
docker build --platform linux/amd64 -t aaii-indicator-api .
```

### Run Locally

```bash
docker run -d -p 8001:8080 \
  -e DATABASE_URL="postgresql+psycopg://user:password@host:port/database" \
  -e API_KEY="your-api-key" \
  -e ENVIRONMENT="production" \
  aaii-indicator-api
```

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | PostgreSQL connection string with psycopg driver |
| `API_KEY` | Yes | API key for authentication |
| `GOOGLE_APPLICATION_CREDENTIALS` | Yes | Path to Google Cloud service account JSON key file |
| `ENVIRONMENT` | No | Environment name (default: "development") |
| `PORT` | No | Server port (default: 8080, set by Cloud Run) |
