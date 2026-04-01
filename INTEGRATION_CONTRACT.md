# DataForge Integration Contract

## 📋 Overview

This document defines the integration points between the three DataForge components (Frontend, Backend+AI, Analytics Package) and the DevOps layer (Docker, CI/CD, CLI).

**Last Updated**: April 1, 2026  
**Version**: 1.0.0

---

## 🏗️ Architecture

```
Frontend (React)          Backend (FastAPI)          Analytics (Python)
─────────────────         ─────────────────          ──────────────────
├─ UI Components   ∘────→ ├─ API Routers    ∘───────→ ├─ Profiler
├─ Pages           │      ├─ Services       │         ├─ Bias Detector
├─ Hooks           │      ├─ Integrations   │         └─ AI Reporter
└─ API Client      │      └─ WebSocket      │
                   │                        │
                   └────────────────────────┘
                           │
                           ▼
                   Redis + Celery Worker
                           │
                           ▼
                   Kaggle/Sheets/HF API
                   Claude API
```

---

## 🔌 Integration Points

### 1. Frontend ←→ Backend API

#### Base URL

```javascript
// Development
VITE_API_URL=http://localhost:8000

// Docker
VITE_API_URL=http://backend:8000

// Production
VITE_API_URL=https://api.dataforge.ai
```

#### Key Endpoints (Frontend calls these)

**Upload & Analyze**

```
POST /api/analyze
Content-Type: multipart/form-data

body: {
  file: <CSV File>,
  target_column: string (optional),
  sensitive_columns: string (optional, comma-separated),
  bias_threshold: number (optional, 0.0-1.0)
}

Returns: {
  job_id: string (UUID),
  status: "queued",
  message: string
}
```

**Get Report**

```
GET /api/report/{job_id}

Returns: {
  job_id: string,
  status: "completed" | "queued" | "failed",
  overall_score: number (0-100),
  metrics: {
    completeness: { score: number, description: string },
    uniqueness: { score: number, description: string },
    consistency: { score: number, description: string },
    validity: { score: number, description: string }
  },
  issues: [
    {
      severity: "critical" | "warning" | "info",
      column: string,
      description: string,
      recommendation: string
    }
  ],
  ai_insights: string (Claude-generated)
}
```

**WebSocket Progress**

```
WS /ws/{job_id}

Incoming messages (from server to frontend):
{
  "stage": "profiling" | "bias_detection" | "ai_report" | "complete" | "error",
  "progress": number (0.0-1.0),
  "message": string,
  "report": object (when stage="complete")
}
```

#### Frontend Responsibilities

✅ Validate file before upload (CSV format, size < 50MB)  
✅ Show upload progress indicator  
✅ Connect to WebSocket for real-time updates  
✅ Handle 3 UI states: Loading, Success, Error  
✅ Display quality score with visual indicators  
✅ Show issue list with severity badges

#### Backend Responsibilities

✅ Validate file (type, size, content)  
✅ Queue analysis job and return job_id immediately  
✅ Process files asynchronously (Celery worker)  
✅ Send progress updates via WebSocket  
✅ Store result in Redis with TTL  
✅ Serve results on GET /api/report/{job_id}

---

### 2. Backend ←→ Analytics Package

#### Import Path

```python
# In backend routes/services:
from dataforge_analytics import DataQualityAnalyzer

# Or direct module path:
sys.path.insert(0, '/path/to/dataforge_analytics')
from analyzer import DataQualityAnalyzer
```

#### Function Signature

````python
class DataQualityAnalyzer:
    def analyze_dataset(
        self,
        file_path: str,
        target_column: Optional[str] = None,
        sensitive_columns: Optional[List[str]] = None,
        bias_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Analyze dataset quality.

        Returns: {
            'overall_score': int (0-100),
            'metrics': {
                'completeness': {...},
                'uniqueness': {...},
                'consistency': {...},
                'validity': {...}
            },
            'issues': [
                {
                    'severity': 'critical|warning|info',
                    'column': str,
                    'description': str,
                    'recommendation': str
                }
            ],
            'timestamp': datetime,
            'processing_time_seconds': float
        }
        ```

#### Analytics Responsibilities
✅ Load CSV into pandas DataFrame
✅ Compute statistical profiles (columns, types, distributions)
✅ Detect missing values, duplicates, outliers
✅ Detect bias in sensitive columns (if provided)
✅ Generate Claude API prompts and call API
✅ Format results as structured dictionary
✅ Handle errors gracefully (return empty report)

#### Backend Responsibilities
✅ Pass file path from uploads directory
✅ Wrap analytics calls in Celery task
✅ Handle timeout (default 300 seconds)
✅ Send progress updates during analysis
✅ Format analytics output for API response
✅ Store result in Redis cache

---

### 3. Backend → Integration Connectors

#### Kaggle Connector
```python
from backend.integrations import KaggleConnector

connector = KaggleConnector()  # Reads KAGGLE_USERNAME, KAGGLE_KEY from env
csv_path = connector.import_dataset("titanic")
````

**Requirements:**

- Environment: `KAGGLE_USERNAME`, `KAGGLE_KEY`
- Returns: Path to first CSV in dataset
- Error Handling: Raise meaningful exceptions

#### Google Sheets Connector

```python
from backend.integrations import GoogleSheetsConnector

connector = GoogleSheetsConnector()
csv_path = connector.import_data(
    "https://docs.google.com/spreadsheets/d/SHEET_ID/edit"
)
```

**Requirements:**

- No auth needed (public sheets only)
- Extracts sheet ID from various URL formats
- Returns: Path to downloaded CSV

#### HuggingFace Connector

```python
from backend.integrations import HuggingFaceConnector

connector = HuggingFaceConnector()
csv_path = connector.import_dataset(
    "imdb",
    split="train",
    max_rows=10000
)
```

**Requirements:**

- Uses `datasets` library
- Returns: Path to CSV file

#### WebSocket Handler

```python
from backend.integrations import WebSocketHandler

ws_handler = WebSocketHandler()
await ws_handler.connect(job_id, websocket)
await ws_handler.send_progress(
    job_id,
    stage="profiling",
    progress=0.25,
    message="Analyzing columns..."
)
```

---

### 4. Backend ←→ Redis/Celery

#### Task Definition

```python
from celery import Celery

celery_app = Celery(
    'dataforge',
    broker='redis://redis:6379/0',
    backend='redis://redis:6379/1'
)

@celery_app.task
def analyze_dataset(file_path, target_col=None, ...):
    # Long-running task
    # Can emit progress via ws_handler
    # Returns analysis result
    return result
```

#### Key URLs

```
REDIS_URL=redis://redis:6379  # Main Redis
Celery Broker: redis://redis:6379/0
Celery Backend: redis://redis:6379/1
```

---

### 5. CLI ←→ Backend/Analytics

#### Two Modes of Operation

**Mode 1: Direct (Local)**

```bash
# Uses analytics package directly (no API needed)
dataforge analyze local_file.csv

# Fast, works offline, no network required
```

**Mode 2: API Client (Future)**

```bash
# Submits to API backend
dataforge analyze --api-url http://localhost:8000 file.csv

# Can track progress in real-time
```

#### CLI Integration Points

- Import from `backend.integrations` for connectors
- Import from `dataforge_analytics` for analysis
- Use Click for argument parsing
- Use Rich for terminal output

---

## 🔐 Environment Variables

### Backend (docker-compose)

```bash
# Anthropic AI
ANTHROPIC_API_KEY=sk-ant-...

# External APIs (optional but recommended)
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_key

# Redis
REDIS_URL=redis://redis:6379

# File Upload
MAX_FILE_SIZE_MB=50

# CORS (frontend URLs)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Timeout
ANALYSIS_TIMEOUT_SECONDS=300
```

### Frontend (Vite)

```bash
VITE_API_URL=http://backend:8000
```

---

## 🧪 Testing Strategy

### Unit Tests (Per Component)

```bash
# Backend
pytest backend/tests/

# Frontend
npm run test:unit

# Analytics
pytest dataforge_analytics/tests/
```

### Integration Tests

```bash
# Backend + Analytics
pytest tests/test_api.py

# End-to-end
pytest tests/test_e2e.py
```

### CI/CD Pipeline

- Triggered on: `push` to main/develop, `pull_request`
- Jobs: Backend tests, Frontend tests, Docker build
- Artifacts: Coverage reports, build logs

---

## 📦 Deployment

### Quick Start (Docker)

```bash
make install
docker-compose up --build
```

### Services Running

```
Frontend:  http://localhost:5173
Backend:   http://localhost:8000
Redis:     localhost:6379
```

### Scaling

```yaml
# Add more workers
worker:
  deploy:
    replicas: 4
```

---

## ❌ Error Handling

### Common Error Scenarios

**File Too Large**

```json
{
  "error": "File too large",
  "max_size_mb": 50,
  "received_mb": 125,
  "status": 413
}
```

**Invalid CSV**

```json
{
  "error": "File is not valid CSV",
  "details": "No columns found",
  "status": 400
}
```

**Service Unavailable**

```json
{
  "error": "Redis connection failed",
  "status": 503
}
```

### Recovery

- **Redis Down**: Queue jobs will retry, show user message
- **Timeout**: Return partial results or timeout message
- **Claude API Down**: Use fallback generic recommendations

---

## 📊 Monitoring

### Health Checks

```
GET /health

{
  "status": "ok",
  "redis": true,
  "database": true,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Logs to Monitor

- Backend startup: `fastapi_startup.log`
- Worker processing: `celery_worker.log`
- Analysis errors: `analysis_errors.log`
- WebSocket connections: `websocket.log`

---

## 🚀 Release Checklist

Before deploying to production:

- [ ] All tests passing (backend, frontend, integration)
- [ ] Coverage > 70%
- [ ] README and docs updated
- [ ] Environment variables documented
- [ ] Docker builds successfully
- [ ] Security scan passed (Trivy)
- [ ] Performance tested (response time < 100ms for API)
- [ ] Load tested (handle 10+ concurrent users)
- [ ] UI/UX reviewed by team
- [ ] Database migrations run
- [ ] Artifacts tagged with version

---

## 👥 Team Contact Points

### Member 1: Frontend

- Owns: React UI, web dashboard interactions
- API Contract: Consumes `/api/analyze`, `/api/report/{job_id}`, `/ws/{job_id}`
- Dependency: Backend API running on correct URL

### Member 2: Backend + AI/NLP Integration

- Owns: FastAPI server, Celery worker, Claude integration
- API Contract: Provides `/api/*` endpoints, WebSocket `/ws/`
- Dependency: Analytics package, Redis, External APIs

### Member 3: Analytics & CLI

- Owns: Analysis algorithms, bias detection, CLI tool
- API Contract: Provides Python classes for analysis
- Dependency: pandas, scikit-learn, Anthropic

### DevOps: Integration Layer (You)

- Owns: Docker orchestration, CI/CD, deployment, connectors
- Ensures: All pieces work together seamlessly
- Maintains: .env configuration, Makefile, documentation contract

---

## 🤝 Collaboration Workflow

```
Week 1:
├─ Frontend: Setup React + API client
├─ Backend: Scaffold FastAPI server
├─ Analytics: Implement core analyzers
└─ DevOps: Implement integration layer & testing

Week 2:
├─ Integration: Connect pieces together
├─ Testing: Write integration tests
├─ Documentation: Update README, architecture
└─ Demo: Prepare demo script

Week 3:
├─ Refinements: Bug fixes, performance tuning
├─ Security: Code review, dependency audit
├─ Deployment: Docker production setup
└─ Submission: GitHub Classroom submission ready
```

---

## ✅ Deliverables Summary

### DevOps Deliverables (This Document)

✅ Docker compose orchestrating all services  
✅ Dockerfiles for frontend and backend  
✅ Environment configuration files  
✅ Makefile with development commands  
✅ GitHub Actions CI/CD pipeline  
✅ Integration connectors (Kaggle, Sheets, HF, WebSocket)  
✅ CLI tool with Click framework  
✅ Comprehensive README  
✅ Architecture documentation  
✅ Demo script  
✅ This integration contract

### Team Integration Points

**From Frontend Member:**

- React components consuming `/api/analyze`, `/api/report/{job_id}`
- WebSocket client connecting to `/ws/{job_id}`
- Environment variable `VITE_API_URL` properly set

**From Backend Member:**

- FastAPI server listening on `0.0.0.0:8000`
- Health check endpoint working
- Celery task queue processing jobs
- WebSocket endpoint broadcasting progress

**From Analytics Member:**

- `DataQualityAnalyzer` class callable with proper signature
- Returns structured report dictionary
- Handles errors gracefully
- Package installable via `pip`

---

## 📞 Support & Questions

- **Slack Channel**: #dataforge-dev
- **Daily Standup**: 9:00 AM
- **Integration Review**: Fridays 2:00 PM
- **Contact DevOps**: [Your contact info]

---

## 🎯 Success Criteria

✅ All three components run without errors  
✅ Frontend can upload CSV and get analysis report  
✅ WebSocket shows real-time progress  
✅ External integrations (Kaggle/Sheets) work  
✅ CLI tool functions standalone  
✅ Docker compose up brings full stack online  
✅ Tests pass (backend, frontend, integration)  
✅ Documentation up-to-date and clear  
✅ Demo runs reproducibly  
✅ Project ready for GitHub Classroom submission

---

**Document Version**: 1.0.0  
**Last Updated**: April 1, 2026  
**Status**: ACTIVE
