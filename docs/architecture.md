# DataForge Architecture Documentation

## System Overview

DataForge is a distributed, asynchronous dataset quality analysis system designed for enterprise scalability. This document provides a detailed technical overview of the architecture, components, and data flows.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   CLIENT LAYER                              │
├─────────────────────────────────────────────────────────────┤
│  • React Web UI (localhost:5173)                            │
│  • Command-Line Interface (dataforge-cli)                  │
│  • External API Consumers                                  │
└─────────────────────────────────────────────────────────────┘
                            │
                  ┌─────────┴─────────┐
                  ▼                   ▼
        ┌─────────────────┐   ┌─────────────────┐
        │  FastAPI        │◀──▶│  WebSocket      │
        │  Backend        │   │  Real-time      │
        │  (8000)         │   │  Progress       │
        └─────────────────┘   └─────────────────┘
                  │
        ┌─────────┴─────────────────────────────┐
        │                                       │
        ▼                                       ▼
   ┌────────────────┐              ┌────────────────────┐
   │  Redis Queue   │              │ Analytics Engine   │
   │  (6379)        │              │ (dataforge_pkg)    │
   │  • Jobs        │              │ • Profile          │
   │  • Cache       │              │ • Detect Bias      │
   │  • Results     │              │ • AI Reports       │
   └────────────────┘              └────────────────────┘
        │
        ▼
   ┌────────────────┐
   │   Celery       │
   │   Worker Pool  │
   │   (async jobs) │
   └────────────────┘
        │
        ├─ ┌──────────────┐
        ├─ │ Integration  │
        ├─ │ Connectors:  │
        ├─ │ • Kaggle     │
        ├─ │ • Sheets     │
        ├─ │ • HF         │
        │  └──────────────┘
        │
        └─ ┌──────────────┐
           │ Claude API   │
           │ (AI Insights)│
           └──────────────┘
```

---

## Component Architecture

### 1. Frontend (React + Vite)

**Location**: `frontend/`

**Technologies**:

- React 18+ with functional components and hooks
- Vite for rapid development and optimized builds
- TypeScript for type-safe UI components
- Tailwind CSS for responsive styling
- Recharts or Chart.js for data visualization

**Key Features**:

- Upload interface for CSV files
- Real-time progress monitoring (WebSocket connected)
- Visual report display with quality metrics
- Dataset comparison view
- Integration with backend APIs via Axios

**Build Process**:

```bash
npm run dev      # Start dev server
npm run build    # Production build (creates dist/)
npm run preview  # Preview production build

# Vite outputs optimized assets under dist/
# These are served by Nginx in production
```

**Environment Variables**:

```javascript
VITE_API_URL=http://localhost:8000  // Development
VITE_API_URL=http://backend:8000    // Docker
```

---

### 2. Backend (FastAPI + Uvicorn)

**Location**: `backend/`

**Technologies**:

- FastAPI for high-performance async web framework
- Uvicorn ASGI server
- Pydantic for request/response validation
- SQLAlchemy for ORM (optional database)
- Celery for distributed task queue
- Redis for pub/sub and result backend

**Key Components**:

#### main.py (Entry Point)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
@app.post("/api/analyze")
async def start_analysis(file: UploadFile):
    """Queue analysis job and return job_id"""
    job = analyze_dataset.delay(file_path)
    return {"job_id": job.id}

@app.get("/api/report/{job_id}")
async def get_report(job_id: str):
    """Retrieve completed analysis report"""
    result = celery_app.AsyncResult(job_id)
    return result.result

@app.websocket("/ws/{job_id}")
async def websocket_endpoint(job_id: str, websocket: WebSocket):
    """WebSocket for real-time progress updates"""
    await ws_handler.connect(job_id, websocket)
    # WebSocket stays open, receives progress updates
```

#### routers/ (Modular Route Organization)

```
routers/
├── analysis.py     # /api/analyze endpoints
├── imports.py      # /api/import/* (Kaggle, Sheets, etc.)
├── reports.py      # /api/report/* endpoints
└── health.py       # /health endpoint
```

#### services/ (Business Logic)

```
services/
├── analysis_service.py  # Orchestrates analysis workflow
├── import_service.py    # Handles data imports
└── report_formatter.py  # Formats analysis results
```

---

### 3. Analytics Package (dataforge_analytics)

**Location**: `dataforge_analytics/`

**Purpose**: Core analysis logic (can be used standalone or via API)

**Modules**:

```python
# analyzer.py - Main orchestrator
class DataQualityAnalyzer:
    def analyze_dataset(self, file_path, target_col, sensitive_cols, bias_threshold):
        profile = self.profile()
        bias_report = self.detect_bias()
        ai_insights = self.generate_ai_report()
        return combine_reports()

# profiler.py - Statistical analysis
class DataProfiler:
    def profile(self, df):
        return {
            'column_stats': analyze_columns(),
            'correlations': compute_correlation_matrix(),
            'missing_data': detect_missing_patterns(),
            'duplicates': find_duplicate_rows(),
            'outliers': detect_outliers(),
        }

# bias_detector.py - Fairness analysis
class BiasDetector:
    def detect_bias(self, df, sensitive_cols, threshold):
        for col in sensitive_cols:
            distribution = df[col].value_counts()
            imbalance_ratio = max_class / min_class
            if imbalance_ratio > threshold:
                return Issue(severity='critical', ...)

# claude_reporter.py - AI insights
class ClaudeReporter:
    def generate_insights(self, profile, bias_report):
        prompt = build_prompt(profile, bias_report)
        response = client.messages.create(model="claude-3", ...)
        return parse_recommendations(response)
```

**Design Patterns**:

- **Composition**: Multiple analyzers compose into full report
- **Dependency Injection**: Inject services for flexibility
- **Caching**: Cache expensive computations (correlations, outliers)

---

### 4. Integration Connectors

**Location**: `backend/integrations/`

#### kaggle_connector.py

```python
class KaggleConnector:
    def authenticate(self):
        # Uses KAGGLE_USERNAME and KAGGLE_KEY env vars
        api = KaggleApi()
        api.authenticate()

    def download_dataset(self, dataset_id):
        # Downloads to temp directory
        return api.dataset_download_files(dataset_id, unzip=True)

    def get_first_csv(self):
        # Returns path to first CSV found
```

#### sheets_connector.py

```python
class GoogleSheetsConnector:
    def extract_sheet_id(self, url):
        # Extract sheet ID from various URL formats

    def build_export_url(self, sheet_id):
        # Builds Google Sheets CSV export URL
        return f"https://docs.google.com/.../export?format=csv"

    def download_csv(self, url):
        # Downloads CSV via requests library
```

#### hf_connector.py

```python
class HuggingFaceConnector:
    def load_dataset_to_csv(self, dataset_name, split):
        # Uses datasets library to load and convert
        dataset = load_dataset(dataset_name, split=split)
        df = dataset.to_pandas()
        df.to_csv(filepath)
```

#### websocket_handler.py

```python
class WebSocketHandler:
    async def send_progress(self, job_id, stage, progress, message):
        # Called during async job to send real-time updates
        # stage: "profiling" | "bias_detection" | "ai_report" | "complete"
        # progress: 0.0 to 1.0
```

---

### 5. Job Queue (Celery + Redis)

**Data Flow**:

```
1. Frontend uploads CSV file
   ▼
2. Backend receives, stores in /uploads
   ▼
3. Backend queues Celery task with task ID
   ▼
4. Return job_id to frontend immediately
   ▼
5. Frontend polls /api/report/{job_id} or subscribes via WebSocket
   ▼
6. Worker process picks up job from Redis queue
   ▼
7. Worker calls analysis pipeline (dataforge_analytics)
   ▼
8. Analysis sends progress updates via WebSocket handler
   ▼
9. Worker stores result in Redis with TTL
   ▼
10. Frontend receives report and displays results
```

**Redis Keys**:

```
celery-task:{job_id}          # Task metadata
celery-result:{job_id}        # Task result
analysis-progress:{job_id}    # Current progress state
websocket-channels:{job_id}   # Connected WebSocket clients
```

**Celery Configuration**:

```python
from celery import Celery

celery_app = Celery(
    'dataforge',
    broker='redis://redis:6379/0',
    backend='redis://redis:6379/1',
)

@celery_app.task
def analyze_dataset(file_path):
    # Long-running task
    # Sends progress updates via ws_handler
    # Returns complete report
```

---

### 6. CLI Tool (Click + Rich)

**Location**: `cli/dataforge_cli.py`

**Commands**:

**Example Command Structure**:

```bash
dataforge analyze data.csv \
  --target-col price \
  --sensitive-cols gender,age \
  --threshold 0.7 \
  --output json \
  --save report.json
```

**Execution Flow**:

1. Parse arguments with Click
2. Read CSV into pandas DataFrame
3. Import dataforge_analytics locally
4. Call DataQualityAnalyzer.analyze_dataset()
5. Format results with Rich (beautiful terminal output)
6. Save to file if --save specified

**Key Features**:

- No network dependency (works offline)
- Beautiful terminal tables and colors (Rich)
- Progress bars for long operations
- Multiple output formats (text, JSON, HTML)

---

## Data Flow: End-to-End Analysis

```
User uploads file
        │
        ▼
Frontend (React)
        │
        ├─ Validate file (size, type)
        ├─ Create FormData with file
        └─ POST /api/analyze
                    │
                    ▼
        Backend (FastAPI)
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
    Validate  Store file  Queue job
    request   in /uploads  in Redis
        │           │           │
        └───────────┼───────────┘
                    │
                    ├─ Assign job_id (UUID)
                    └─ RETURN {job_id}
                        │
                        ▼
                    Frontend gets job_id
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    Poll API    Connect WebSocket   Show spinner
        │           (optional)
        │               │
        └───────────────┼───────────────┘
                        │
            Worker picks up job from queue
            (Celery listening to Redis)
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    Profile  Detect Bias  Analyze ML
    data       in data      patterns
        │               │               │
        └───────────────┼───────────────┘
                        │
                    Generate AI
                    insights via
                    Claude API
                        │
                    Cache result
                    in Redis
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    POST to    Send via      Poll
    Redis      WebSocket    endpoint
        │           │           │
        └───────────┼───────────┘
                    │
        Frontend receives complete report
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
    Render    Display    Export
    charts    table      JSON/HTML
```

---

## Deployment Architecture

### Local Development (make dev)

```
Docker Host
├── Frontend Container (Vite dev server)
├── Backend Container (Uvicorn with reload)
├── Worker Container (Celery worker)
└── Redis Container (Alpine image)

All connected via docker-compose internal network (dataforge-net)
```

### Production Deployment

```
Load Balancer (Optional)
        │
        ├─ Frontend (Nginx, static files)
        │   └─ Reverse proxy to React app
        │
        ├─ Backend (FastAPI, multiple Uvicorn workers)
        │   └─ Load balanced across instances
        │
        ├─ Worker Pool (Multiple Celery workers)
        │   └─ Scales horizontally
        │
        ├─ Redis (Cluster or Sentinel mode)
        │   └─ High availability
        │
        └─ Database (PostgreSQL with replication)
            └─ Persistent storage
```

---

## Scalability Considerations

### Horizontal Scaling

**Add More Workers**:

```yaml
# docker-compose.yml
services:
  worker:
    deploy:
      replicas: 4 # Instead of 1, run 4
```

**Load Balance Backend**:

```yaml
backend:
  deploy:
    replicas: 2 # Multiple API servers
  # Behind load balancer
```

**Redis Cluster** (for production):

```bash
# Instead of single Redis instance
# Deploy Redis Cluster with 6+ nodes
# Enables automatic sharding and failover
```

### Performance Optimization

1. **Caching Strategy**:
   - Cache frequently accessed profiles
   - Cache Claude API responses
   - Use Redis for distributed cache

2. **Database Indexing**:
   - Index on job_id, timestamp, user_id
   - Composite indexes on common filter combinations

3. **Async Processing**:
   - All long operations go through Celery
   - Frontend gets immediate response with job_id
   - Results pushed to client via WebSocket

4. **File Handling**:
   - Stream large files instead of loading into memory
   - Delete analyzed files after TTL (24 hours)
   - Compress old results

---

## Security Architecture

### Data Flow Security

1. **File Upload**:

   ```python
   # Validate file type
   if not content_type == 'text/csv':
       raise ValueError("Only CSV files allowed")

   # Validate file size
   if file_size > MAX_FILE_SIZE_MB * 1024 * 1024:
       raise ValueError("File too large")

   # Scan for malware (optional)
   scan_file_with_clamav(file_path)
   ```

2. **API Authentication** (production):

   ```python
   @app.post("/api/analyze")
   @require_api_key  # Decorator checks JWT
   async def analyze(file):
       # Only authenticated users can use API
   ```

3. **CORS** (cross-origin requests):

   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=CORS_ORIGINS.split(","),
       # Only allow specified origins
   )
   ```

4. **Redis**:
   - Set password in production
   - Use persistent volume for data durability
   - Enable AOF (Append Only File) for crash recovery

---

## Monitoring & Observability

### Health Checks

```python
@app.get("/health")
def health_check():
    redis_ok = check_redis_connection()
    db_ok = check_database_connection()
    return {
        "status": "ok" if all([redis_ok, db_ok]) else "degraded",
        "redis": redis_ok,
        "database": db_ok,
        "timestamp": datetime.now().isoformat(),
    }
```

### Logging

```python
# Use logging module for structured logs
import logging

logger = logging.getLogger(__name__)

logger.info(f"Analysis started: {job_id}")
logger.error(f"Analysis failed: {error}")
logger.debug(f"Progress: {progress}%")

# In production, ship logs to:
# - CloudWatch
# - ELK Stack
# - Datadog
# - New Relic
```

### Metrics

Track:

- Analysis duration (histogram)
- Queue depth (gauge)
- Errors per hour (counter)
- WebSocket connections (gauge)
- API response times (histogram)

---

## Database Schema (Optional)

If using PostgreSQL for audit trail:

```sql
CREATE TABLE analyses (
    id UUID PRIMARY KEY,
    file_name VARCHAR(255),
    file_size BIGINT,
    status VARCHAR(50),
    overall_score INT,
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,
    user_id UUID,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE analysis_issues (
    id UUID PRIMARY KEY,
    analysis_id UUID,
    severity VARCHAR(20),
    column_name VARCHAR(255),
    description TEXT,
    recommendation TEXT,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id)
);

CREATE INDEX idx_analysis_user ON analyses(user_id);
CREATE INDEX idx_analysis_created ON analyses(created_at DESC);
```

---

## Integration Testing Strategy

```python
# tests/test_api.py
class TestAnalysisAPI:
    async def test_upload_and_analyze(self):
        # 1. Create test CSV
        # 2. POST to /api/analyze
        # 3. Get job_id
        # 4. Wait for completion
        # 5. Assert report structure

    async def test_websocket_progress(self):
        # 1. Connect WebSocket
        # 2. Start analysis
        # 3. Verify progress messages
        # 4. Check completion message
```

---

## Summary

DataForge's architecture provides:

✅ **Horizontal Scalability** - Add workers and Redis replicas as load increases  
✅ **Real-Time UX** - WebSocket updates for instant feedback  
✅ **Reliability** - Celery ensures no jobs are lost, Redis persists results  
✅ **Extensibility** - Modular connectors for new data sources  
✅ **Production-Ready** - Health checks, logging, monitoring built-in

See individual module documentation for deeper technical details.
