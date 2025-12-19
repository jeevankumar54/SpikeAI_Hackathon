# Multi-Agent Analytics & SEO System

**Hackathon Submission - MCP-Compliant Multi-Agent Architecture**

A production-ready FastAPI application that orchestrates multiple specialized agents to answer complex queries across Google Analytics 4 (GA4) and SEO data sources.

---

## Architecture Overview

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                       FastAPI API Layer                      │
│                    (POST /query on :8080)                    │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      Orchestrator                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Intent     │→ │  Tool        │→ │  Result      │      │
│  │  Detection   │  │  Planning    │  │ Aggregation  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  LLM Client (LiteLLM/Gemini)                 │
│              Intent • Planning • Explanation                 │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              MCP Layer (Model Context Protocol)              │
│  ┌─────────────────────┐  ┌─────────────────────┐          │
│  │   Tool Registry     │  │   MCP Dispatcher    │          │
│  │  • GA4_RUN_REPORT   │  │  • Validation       │          │
│  │  • SEO_FILTER_URLS  │  │  • Execution        │          │
│  └─────────────────────┘  └─────────────────────┘          │
└───────────────────────────┬─────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│   Analytics Agent        │  │      SEO Agent           │
│  ┌────────────────────┐  │  │  ┌────────────────────┐  │
│  │  GA4 Validator     │  │  │  │  Sheets Reader     │  │
│  │  • Metrics         │  │  │  │  • gspread         │  │
│  │  • Dimensions      │  │  │  │  • pandas          │  │
│  │  • Date ranges     │  │  │  │  • Filtering       │  │
│  └────────────────────┘  │  │  └────────────────────┘  │
│  ┌────────────────────┐  │  │                          │
│  │  GA4 Client        │  │  │                          │
│  │  • Service account │  │  │                          │
│  │  • RunReport API   │  │  │                          │
│  │  • Data parsing    │  │  │                          │
│  └────────────────────┘  │  │                          │
└──────────────────────────┘  └──────────────────────────┘
              │                           │
              ▼                           ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│   GA4 Data API (Live)    │  │  Google Sheets (Live)    │
│   • Real-time analytics  │  │  • SEO metadata          │
│   • Service account auth │  │  • URL inventory         │
└──────────────────────────┘  └──────────────────────────┘
```

### Request Flow

1. **Client** sends `POST /query` with `query` and optional `propertyId`
2. **Orchestrator** detects intent (analytics/seo/both) via LLM
3. **LLM** plans tool execution based on intent and query context
4. **MCP Dispatcher** validates and routes to appropriate agents
5. **Agents** execute against live data sources (GA4 API or Google Sheets)
6. **Orchestrator** aggregates results and generates explanation via LLM
7. **API** returns structured JSON response

---

## Agent Responsibilities

### Analytics Agent (`GA4_RUN_REPORT`)
**Purpose:** Executes Google Analytics 4 queries for traffic, behavior, and conversion data

**Capabilities:**
- Fetch metrics: `sessions`, `users`, `bounceRate`, `screenPageViews`, `conversions`, etc.
- Dimensions: `date`, `country`, `city`, `pagePath`, `deviceCategory`, `source`, etc.
- Date ranges: `last7Days`, `last30Days`, `last90Days`, or custom `YYYY-MM-DD` ranges
- Returns: Structured pandas DataFrame with parsed numeric metrics

**Input Schema:**
```json
{
  "metrics": ["sessions", "users"],
  "dimensions": ["date", "deviceCategory"],
  "dateRange": "last7Days",
  "propertyId": "properties/123456789",
  "filters": null
}
```

**Validation:**
- Allowlist of 25+ valid metrics and 40+ dimensions
- Maximum 10 metrics and 10 dimensions per query
- Incompatibility checks (e.g., event metrics with session dimensions)
- Date range validation

**Error Handling:**
- Missing credentials → `FileNotFoundError`
- Invalid metrics/dimensions → `GA4ValidationError` (400)
- API failures → Structured error response

---

### SEO Agent (`SEO_FILTER_URLS`)
**Purpose:** Queries Google Sheets for SEO metadata, URL inventory, and page-level attributes

**Capabilities:**
- Fetch columns: `url`, `title`, `meta_description`, `status_code`, `canonical`, etc.
- Filter by any column (exact match or list of values for OR condition)
- Limit results (default 100, max 1000)
- Returns: Structured pandas DataFrame with normalized column names

**Input Schema:**
```json
{
  "filters": {"status_code": "200"},
  "columns": ["url", "title", "meta_description"],
  "limit": 50
}
```

**Data Processing:**
- Normalizes column names (lowercase, replace spaces with `_`)
- Handles empty sheets gracefully
- Schema-safe access to columns

**Error Handling:**
- Missing credentials → `FileNotFoundError`
- Missing sheet URL → Fallback to environment variable
- API failures → Structured error response

---

## Data Sources

### Google Analytics 4 (GA4)
- **API:** Google Analytics Data API v1 (`BetaAnalyticsDataClient`)
- **Authentication:** Service account JSON (`credentials.json`)
- **Required Scopes:** `https://www.googleapis.com/auth/analytics.readonly`
- **Input:** Property ID (format: `properties/123456789`)
- **Output:** Metrics and dimensions for specified date ranges

**Environment Variables:**
- `GOOGLE_APPLICATION_CREDENTIALS` (optional, falls back to project root)

### Google Sheets
- **API:** Google Sheets API v4 via `gspread`
- **Authentication:** Service account JSON (`credentials.json`)
- **Required Scopes:** `https://www.googleapis.com/auth/spreadsheets.readonly`
- **Input:** Sheet URL from `SEO_SHEET_URL` environment variable
- **Output:** Tabular SEO metadata (URL, title, meta description, status, etc.)

**Environment Variables:**
- `SEO_SHEET_URL` (required for SEO queries)
- `GOOGLE_APPLICATION_CREDENTIALS` (optional)

### LLM (Gemini via LiteLLM)
- **Model:** `gemini-2.5-flash` (via LiteLLM proxy)
- **Usage:** Intent detection, tool planning, explanation generation (read-only)
- **Timeout:** 40 seconds
- **Retry Logic:** 3 attempts on HTTP 429 (rate limit) only

---

## Assumptions

### Credentials
1. **Service Account JSON** (`credentials.json`) is available in:
   - Project root directory (default), OR
   - Path specified in `GOOGLE_APPLICATION_CREDENTIALS` env var
2. Service account has:
   - Viewer access to target GA4 property
   - Read access to target Google Sheet

### Environment Variables
1. `SEO_SHEET_URL` is set for SEO queries (format: `https://docs.google.com/spreadsheets/d/...`)
2. `LITELLM_BASE_URL` defaults to `http://3.110.18.218` (LiteLLM proxy endpoint)
3. `LITELLM_API_KEY` - Provided hackathon API key: `sk-9yHVJYve_A0-CN67G1Fztg`

### Data Format
1. **GA4 Property ID** format: `properties/{numeric_id}`
2. **Google Sheets** structure:
   - First row contains column headers
   - Columns include: `url`, `title`, `meta_description`, `status_code`, etc.
   - Column names are flexible (auto-normalized)

### Query Patterns
1. Users provide natural language queries
2. `propertyId` is **required** for analytics or cross-agent queries
3. Queries are in English (Gemini handles intent in English)

---

## Limitations

### GA4 Agent
- **No filter support:** Filters parameter raises `NotImplementedError`
- **Metric limits:** Maximum 10 metrics and 10 dimensions per query
- **Date ranges:** Predefined ranges only (`last7Days`, `last30Days`, `last90Days`) or custom `YYYY-MM-DD`
- **No real-time data:** Uses standard GA4 reporting (24-48 hour data latency)
- **Incompatibility checks:** Limited to known incompatible combinations

### SEO Agent
- **Basic filtering only:** Exact match or list-based OR filtering (no regex, no comparisons)
- **No sorting:** Results returned in sheet order
- **No aggregation:** No SUM, COUNT, or GROUP BY operations
- **Schema dependency:** Column names must exist in sheet

### Cross-Agent Queries
- **No joins:** Agents execute independently; orchestrator aggregates responses
- **LLM-dependent correlation:** LLM generates explanation but doesn't programmatically merge data
- **Best-effort results:** If one agent fails, the other's results are still returned

### LLM
- **Read-only usage:** LLM does NOT execute tools or access data directly
- **Planning quality:** Tool plans depend on Gemini model accuracy
- **No fallback models:** Single model (`gemini-2.5-flash`) only
- **Rate limits:** 3 retries on HTTP 429, then fails

### General
- **Single property per query:** Cannot query multiple GA4 properties simultaneously
- **No caching:** Every query hits live APIs (no result caching)
- **No user authentication:** Single service account for all requests
- **Synchronous agent execution:** Agents execute sequentially, not in parallel

---

## How to Run

### Prerequisites
1. **Python 3.9+** installed
2. **Service account credentials** (`credentials.json`) in project root
3. **Environment variables** set:
   ```bash
   export SEO_SHEET_URL="https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit"
   export LITELLM_PROXY_URL="http://localhost:4000"  # Optional, defaults to this
   ```
4. **LiteLLM proxy** running (for Gemini access):
   ```bash
   litellm --model gemini-2.5-flash
   ```

### Deployment

**Single command deployment:**
```bash
bash deploy.sh
```

This script:
- Installs all dependencies (`requirements.txt`)
- Starts FastAPI server on `0.0.0.0:8080`
- No prompts, no delays
- Completes in < 7 minutes

### Testing

**Health check:**
```bash
curl http://localhost:8080/health
```

**Sample GA4 query:**
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me sessions and users for last 7 days",
    "propertyId": "properties/YOUR_PROPERTY_ID"
  }'
```

**Sample SEO query:**
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show me all URLs with their titles"}'
```

**Automated test suite:**
```bash
pip install httpx
python test_queries.py
```
(Update `PROPERTY_ID` in `test_queries.py` before running)

### Response Format

**Success:**
```json
{
  "answer": "Here are the sessions and users for the last 7 days...",
  "metadata": {
    "intent": "analytics",
    "tools_used": ["GA4_RUN_REPORT"],
    "results": {
      "GA4_RUN_REPORT": {
        "rows": [...],
        "columns": ["date", "sessions", "users"]
      }
    }
  }
}
```

**Error (400 - Client Error):**
```json
{
  "detail": "Missing propertyId for analytics query"
}
```

**Error (500 - Internal Error):**
```json
{
  "answer": "An error occurred while processing your request.",
  "metadata": {
    "intent": "analytics",
    "error": "Credentials not found: credentials.json"
  }
}
```

---

## Project Structure

```
SpikeAI_Hackathon/
├── app/
│   ├── main.py                    # FastAPI app, /query endpoint
│   ├── orchestrator.py            # Core control flow
│   ├── llm/
│   │   └── client.py              # LiteLLM client (Gemini)
│   ├── mcp/
│   │   ├── tools.py               # Tool registry (GA4, SEO)
│   │   └── dispatcher.py          # Validation & execution router
│   ├── agents/
│   │   ├── __init__.py            # Auto-registration of agents
│   │   ├── analytics_agent.py     # GA4 agent executor
│   │   └── seo_agent.py           # SEO agent executor
│   ├── ga4/
│   │   ├── client.py              # GA4 API client
│   │   └── validator.py           # GA4 allowlist & validation
│   └── seo/
│       └── sheets_reader.py       # Google Sheets reader
├── requirements.txt               # Python dependencies
├── deploy.sh                      # Deployment script
├── test_queries.py                # Automated test suite
├── test_manual.md                 # Manual testing guide
├── credentials.json               # Service account (not in repo)
└── README.md                      # This file
```

---

## Dependencies

- **FastAPI** + **uvicorn**: API server
- **httpx**: HTTP client (LLM requests)
- **tenacity**: Retry logic (LLM rate limits)
- **openai**: LiteLLM compatibility layer
- **google-analytics-data**: GA4 API client
- **gspread**: Google Sheets API client
- **google-auth**: Service account authentication
- **pandas**: Data processing
- **pydantic**: Request/response validation

See `requirements.txt` for complete list with versions.

---

## Error Handling

### Client Errors (400)
- Missing `propertyId` for analytics queries
- Invalid metrics/dimensions (allowlist validation)
- Too many metrics/dimensions (> 10)
- Invalid date ranges

### Internal Errors (500)
- Missing credentials file
- GA4 API failures
- Google Sheets API failures
- LLM timeouts or rate limits exceeded

All errors return structured JSON with:
- `detail` (for 400 errors) or
- `answer` + `metadata.error` (for 500 errors)

---

## Security & Compliance

### Credentials Handling
- Service account JSON is **never** hardcoded
- Auto-detected from project root or `GOOGLE_APPLICATION_CREDENTIALS`
- Not exposed in API responses or logs
- Read-only scopes for GA4 and Sheets

### MCP Protocol
- Tool registry enforces allowlist of 2 tools only
- Executor validation prevents unregistered tool execution
- Input schema validation on all parameters
- No arbitrary code execution

### API Security
- Input validation on all endpoints
- Error messages don't leak sensitive data
- Health check endpoint has no auth (intentional for evaluators)

---

## Evaluation Notes

### For Hackathon Evaluators

1. **Credentials Setup:**
   - Place `credentials.json` in project root
   - Ensure service account has GA4 viewer + Sheets reader access
   - Set `SEO_SHEET_URL` environment variable

2. **Quick Start:**
   ```bash
   export SEO_SHEET_URL="YOUR_SHEET_URL"
   bash deploy.sh
   ```

3. **Test Property ID:**
   - Replace `properties/123456789` in test queries with your actual GA4 property ID

4. **Expected Behavior:**
   - Server starts in < 7 minutes
   - `/health` returns `200 OK`
   - GA4 queries require `propertyId` (400 if missing)
   - SEO queries work without `propertyId`
   - Cross-agent queries combine both data sources

5. **Logs:**
   - Server logs to `stdout` (debug-level logs for validation)
   - Request/response details logged for debugging

---

## Contact & Support

**Hackathon Submission:** SpikeAI Multi-Agent System  
**Architecture:** MCP-compliant, multi-agent orchestration  
**Built with:** FastAPI, Gemini (LiteLLM), GA4 API, Google Sheets API

For questions or issues during evaluation, refer to:
- `test_manual.md` for manual testing steps
- `test_queries.py` for automated test examples
- Server logs for debugging details
