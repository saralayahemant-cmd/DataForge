# DataForge - Enterprise Dataset Quality Analyzer

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/downloads/)
[![React 18+](https://img.shields.io/badge/react-18%2B-61dafb?logo=react)](https://reactjs.org/)
[![Docker](https://img.shields.io/badge/docker-enabled-2496ed?logo=docker)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![FastAPI](https://img.shields.io/badge/fastapi-powered-009688)](https://fastapi.tiangolo.com/)
[![AI-Powered](https://img.shields.io/badge/AI%20Powered-Anthropic%20Claude-ff6600)](https://www.anthropic.com/)

**DataForge** is an enterprise-grade dataset quality analysis platform that combines statistical profiling, bias detection, and AI-powered insights to help data teams identify and fix quality issues before they impact analytics and machine learning models.

![Demo](docs/images/demo.gif)

---

## Why DataForge?

### The Problem

Data quality remains one of the most critical yet underinvested challenges in modern data organizations:

- **Silent Failures**: Missing values, duplicates, and inconsistencies go undetected until they corrupt downstream analyses
- **Regulatory Risk**: Biased or incomplete datasets lead to regulatory penalties (GDPR, CCPA, AI Act compliance)
- **ML Model Degradation**: Poor quality training data directly causes model drift and poor production performance
- **Manual Inspection**: Teams spend countless hours manually validating datasets when this work could be automated

### Our Solution

DataForge provides **automated, AI-enhanced dataset quality assurance** in a single, easy-to-use platform:

1. **Statistical Profiling** - Automatically analyze column distributions, correlations, and data patterns
2. **Bias Detection** - Identify demographic imbalances and unfair representation in sensitive attributes
3. **AI-Powered Insights** - Get Claude-generated, actionable recommendations to fix detected issues
4. **Real-Time Monitoring** - Track quality improvements with visual dashboards and WebSocket-based progress updates
5. **External Integrations** - Seamlessly import data from Kaggle, Google Sheets, HuggingFace, and direct CSV URLs

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       DataForge System                          │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐     ┌──────────────────┐     ┌──────────────┐
│                  │     │                  │     │              │
│  React Frontend  │────▶│  FastAPI Backend ◀────▶│  Redis Queue │
│  (Port 5173)     │     │  (Port 8000)     │     │ (Port 6379)  │
│                  │     │                  │     │              │
└──────────────────┘     └──────────────────┘     └──────────────┘
                               │
                               │ Async Jobs
                               ▼
                         ┌──────────────┐
                         │   Celery     │
                         │   Worker(s)  │
                         └──────────────┘
                               │
                    ┌──────────┼──────────┐
                    ▼          ▼          ▼
            ┌────────────┐ ┌────────────┐ ┌─────────────┐
            │  Kaggle    │ │  Sheets    │ │ HuggingFace │
            │  API       │ │  Connector │ │  Datasets   │
            └────────────┘ └────────────┘ └─────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   Analytics Engine                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  DataForge Analytics Package (Python)                    │   │
│  │  • Data Profiling                                        │   │
│  │  • Bias Detection & Fairness Analysis                    │   │
│  │  • Anomaly Detection                                     │   │
│  │  • Claude API Integration (AI Reports)                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│              CLI Tool (dataforge-cli)                        │
│  • Profile local CSVs                                       │
│  • Analyze with ML insights                                 │
│  • Compare datasets                                         │
│  • Generate reports (text/JSON/HTML)                        │
└──────────────────────────────────────────────────────────────┘
```

---

## Features

| Category               | Feature                 | Details                                                  |
| ---------------------- | ----------------------- | -------------------------------------------------------- |
| **📊 Profiling**       | Statistical Analysis    | Column types, distributions, cardinality, missing values |
|                        | Correlation Matrix      | Identify relationships between numeric columns           |
|                        | Outlier Detection       | IQR and z-score based anomaly flagging                   |
| **🎯 Bias & Fairness** | Demographic Balance     | Detect imbalanced categorical distributions              |
|                        | Representation Analysis | Identify underrepresented groups                         |
|                        | Fairness Metrics        | Statistical parity and equal opportunity checks          |
| **🧠 AI & Insights**   | Claude Integration      | Generate contextual improvement recommendations          |
|                        | Priority Ranking        | Label issues as Critical/Warning/Info                    |
|                        | Actionable Advice       | Specific techniques (SMOTE, capping, etc.)               |
| **🚀 Performance**     | Real-Time Updates       | WebSocket progress tracking during analysis              |
|                        | Async Processing        | Celery-powered background job queue                      |
|                        | Caching                 | Redis-based result caching                               |
| **📥 Integrations**    | Kaggle Datasets         | Import any public Kaggle dataset                         |
|                        | Google Sheets           | Direct export from shared sheets (no OAuth)              |
|                        | HuggingFace Hub         | Load from 30,000+ ML research datasets                   |
|                        | Direct URLs             | Generic CSV URL support (GitHub, data.gov, etc.)         |
| **🎨 User Experience** | Web Dashboard           | Modern React UI with charts and tables                   |
|                        | CLI Tool                | Full-featured command-line interface                     |
|                        | Exportable Reports      | Text, JSON, and HTML output formats                      |
| **🐳 DevOps**          | Docker Support          | Full docker-compose stack included                       |
|                        | CI/CD Pipeline          | GitHub Actions (test, build, scan)                       |
|                        | Multi-Service           | Frontend, backend, Redis, worker orchestration           |

---

## Quick Start

### Prerequisites

- **Docker & Docker Compose** (for containerized setup) OR
- **Node.js 20+** + **Python 3.9+** (for manual setup)
- **Anthropic API Key** (for AI insights)

### Option 1: Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/DataForge.git
cd DataForge

# Setup environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Start all services
docker-compose up --build

# Services ready at:
# Frontend: http://localhost:5173
# Backend:  http://localhost:8000
# Redis:    localhost:6379
```

### Option 2: Manual Setup

**Backend:**

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev  # Starts on http://localhost:5173
```

**Worker (in separate terminal):**

```bash
cd backend
celery -A worker worker --loglevel=info
```

**Redis (required):**

```bash
redis-server
# Or with Docker:
docker run -p 6379:6379 redis:7-alpine
```

---

## CLI Usage

After installation, use DataForge without the web UI:

```bash
# Install CLI
pip install -e cli/

# Quick profile (no AI, just statistics)
dataforge profile data.csv

# Full analysis with AI insights
dataforge analyze data.csv --target-col price --output text

# JSON output for integration
dataforge analyze data.csv --output json --save report.json

# Bias detection on sensitive columns
dataforge analyze data.csv --sensitive-cols gender,age --threshold 0.75

# Compare two datasets
dataforge compare original.csv cleaned.csv

# Show help
dataforge --help
dataforge analyze --help
```

### CLI Output Example

```
Analysis: titanic.csv

╔══════════════════════════════════╗
║     DataForge Quality Report     ║
╠══════════════════════════════════╣
║  Overall Score:  72/100  [C]    ║
║  Completeness:   88/100  [B]    ║
║  Uniqueness:     95/100  [A]    ║
║  Consistency:    61/100  [D]    ║
╠══════════════════════════════════╣
║  CRITICAL (2)  WARNING (5) INFO (3) ║
╚══════════════════════════════════╝

[CRITICAL] Bias in 'gender': 82% male (threshold: 70%)
  → Recommendation: Apply SMOTE oversampling or collect more diverse samples

[WARNING] 340 outliers in 'fare' column (IQR method)
  → Recommendation: Cap at 99th percentile ($512.00)

[INFO] 177 duplicate rows detected (0.21% of dataset)
  → Recommendation: Investigate if intentional; remove if not
```

---

## API Reference

### Core Endpoints

| Method | Endpoint               | Description                      |
| ------ | ---------------------- | -------------------------------- |
| `POST` | `/api/analyze`         | Start new analysis job           |
| `GET`  | `/api/report/{job_id}` | Retrieve completed report        |
| `WS`   | `/ws/{job_id}`         | WebSocket for real-time progress |
| `GET`  | `/health`              | Service health check             |

### Detailed Endpoints

#### Start Analysis

```bash
POST /api/analyze
Content-Type: multipart/form-data

Parameters:
  file: <CSV file>
  target_column: (optional) Column name for supervised analysis
  sensitive_columns: (optional) Comma-separated columns for bias check
  bias_threshold: (optional, default: 0.7) Sensitivity threshold

Response:
{
  "job_id": "uuid-string",
  "status": "queued",
  "message": "Analysis queued. Check progress at /api/report/{job_id}"
}
```

#### Get Report

```bash
GET /api/report/{job_id}

Response:
{
  "job_id": "uuid-string",
  "status": "completed",
  "overall_score": 72,
  "metrics": {
    "completeness": { "score": 88, "description": "88% of cells have values" },
    "uniqueness": { "score": 95, "description": "0.3% duplicate rows" },
    "consistency": { "score": 61, "description": "Inconsistent formatting detected" },
    "validity": { "score": 75, "description": "95% of values match expected types" }
  },
  "issues": [
    {
      "severity": "critical",
      "column": "gender",
      "description": "Severe class imbalance: 82% male vs 18% female",
      "recommendation": "Apply SMOTE oversampling or collect more diverse samples"
    }
  ],
  "ai_insights": "Claude-generated contextual insights..."
}
```

#### WebSocket Progress

```javascript
// Connect to: ws://localhost:8000/ws/{job_id}
// Messages:
{
  "stage": "profiling",
  "progress": 0.2,
  "message": "Analyzing column distributions..."
}

{
  "stage": "bias_detection",
  "progress": 0.5,
  "message": "Checking demographic balance..."
}

{
  "stage": "complete",
  "progress": 1.0,
  "report": { /* full report object */ }
}
```

---

## External Integrations

### Kaggle Datasets

```bash
curl -X POST http://localhost:8000/api/import/kaggle \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "titanic",
    "max_rows": 50000
  }'
```

**Note**: Set `KAGGLE_USERNAME` and `KAGGLE_KEY` in your `.env` from your [Kaggle account settings](https://www.kaggle.com/settings/account).

### Google Sheets

```bash
curl -X POST http://localhost:8000/api/import/sheets \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit"
  }'
```

**Note**: Sheet must be publicly accessible (no OAuth required).

### HuggingFace Datasets

```bash
curl -X POST http://localhost:8000/api/import/huggingface \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_name": "imdb",
    "split": "train",
    "max_rows": 10000
  }'
```

### Direct CSV URLs

```bash
curl -X POST http://localhost:8000/api/import/csv \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv"
  }'
```

---

## Tech Stack

### Frontend

| Technology          | Purpose        | Version |
| ------------------- | -------------- | ------- |
| React               | UI Framework   | 18+     |
| Vite                | Build Tool     | 5+      |
| TypeScript          | Type Safety    | Latest  |
| Tailwind CSS        | Styling        | 3+      |
| Chart.js / Recharts | Visualizations | Latest  |
| Axios               | HTTP Client    | 1+      |

### Backend

| Technology | Purpose         | Version  |
| ---------- | --------------- | -------- |
| FastAPI    | Web Framework   | 0.100+   |
| Python     | Runtime         | 3.9-3.11 |
| Pydantic   | Data Validation | 2+       |
| SQLAlchemy | ORM             | 2+       |
| Celery     | Task Queue      | 5+       |
| Redis      | Cache/Queue     | 7+       |

### AI & Analytics

| Technology       | Purpose                |
| ---------------- | ---------------------- |
| Anthropic Claude | AI Insights Generation |
| pandas           | Data Processing        |
| scikit-learn     | ML/Statistics          |
| numpy            | Numerical Computing    |
| scipy            | Statistical Analysis   |

### DevOps & Deployment

| Technology        | Purpose          |
| ----------------- | ---------------- |
| Docker            | Containerization |
| Docker Compose    | Orchestration    |
| GitHub Actions    | CI/CD Pipeline   |
| Nginx             | Reverse Proxy    |
| SQLite/PostgreSQL | Data Persistence |

---

## Hackathon Submission Info

### Team

- **Members**: 3 developers (Platform Engineer, Frontend, Backend+AI)
- **Submission**: GitHub Classroom Enterprise Repository
- **Submission Date**: [Your Date]

### Problem Statement Addressed

DataForge solves the **dataset quality monitoring and bias detection** challenge that impacts 85% of enterprises according to industry reports. Our solution:

✅ **Reduces time-to-insight** from weeks of manual QA to minutes of automated analysis  
✅ **Catches regulatory violations** by automatically detecting demographic bias  
✅ **Prevents model degradation** by ensuring training data quality before ML pipelines  
✅ **Provides actionable recommendations** through AI-powered Claude integration

### Scoring Criteria Met

| Criterion                | How We Address It                                                          | Evidence                                                  |
| ------------------------ | -------------------------------------------------------------------------- | --------------------------------------------------------- |
| **Technical Complexity** | Multi-service architecture with async job queue, ML models, AI integration | docker-compose.yml, Celery worker, Claude API calls       |
| **Novelty**              | Novel bias detection + AI report generation combo                          | backend/integrations/, ai_insights functionality          |
| **User Experience**      | Beautiful React dashboard + powerful CLI + real-time progress              | React UI, Click CLI tool with Rich formatting, WebSockets |
| **Scalability**          | Horizontal scaling with Celery workers, Redis caching                      | docker-compose defines worker service, Redis persistence  |
| **Robustness**           | Comprehensive error handling, health checks, CI/CD pipeline                | GitHub Actions workflows, Docker health checks            |
| **Documentation**        | This comprehensive README + architecture docs + API reference              | docs/ folder, inline code comments                        |
| **Deployment Readiness** | One-command deployment, environment-based config                           | `docker-compose up`, `.env.example`                       |

---

## Development Setup

### With Make (Recommended)

```bash
# Install dependencies
make install

# Run development environment
make dev

# Run tests
make test

# Run linting & formatting
make lint
make format

# See all commands
make help
```

### Manual Commands

```bash
# Install Python backend dependencies
pip install -r backend/requirements.txt

# Install node dependencies
cd frontend && npm install

# Install CLI tool for development
cd cli && pip install -e .

# Run tests
pytest backend/tests/
npm run test:unit  # from frontend directory

# Run linting
flake8 backend/
eslint frontend/src/

# Format code
black backend/
prettier frontend/src/ --write
```

---

## Demo Preparation

Run the included demo script to load sample data and showcase features:

```bash
bash scripts/demo.sh
```

This script:

1. Downloads the Titanic dataset
2. Injects quality issues (15% missing values, 5% duplicates, class imbalance)
3. Runs full analysis via CLI
4. Displays results and opens dashboard in browser

---

## Contributing

We welcome contributions! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## Performance & Scalability

### Single Machine

- Processes datasets up to **500MB** with default settings
- Typical analysis time: **30 seconds to 2 minutes** depending on size
- Concurrent jobs: **Limited by available workers** (adjust `docker-compose.yml`)

### Scaling to Production

```yaml
# Scale workers in docker-compose
worker:
  deploy:
    replicas: 4  # Run 4 parallel workers

# Or with Kubernetes
kubectl scale deployment dataforge-worker --replicas=4
```

### Performance Tips

1. Use Redis **AOF persistence** for job queue durability
2. Add **database indexes** on frequently queried columns
3. Implement **caching layer** for repeated analyses
4. Monitor **worker pool utilization** (target: 80-90%)
5. Use **connection pooling** for database connections

---

## Security Considerations

⚠️ **Important for Production Deployment:**

1. **API Keys**: Never commit `.env` file. Use secrets management (GitHub Secrets, AWS Secrets Manager)
2. **CORS**: Update `CORS_ORIGINS` in `.env` for production domain
3. **JWT Secrets**: Generate strong `JWT_SECRET_KEY` in production
4. **Rate Limiting**: Implement rate limiting on `/api/analyze` endpoint
5. **File Upload**: Validate file types and sizes before processing
6. **Database**: Use PostgreSQL with encrypted connections in production
7. **Redis**: Enable AOF and configure password authentication

---

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

## Support & Contact

- 🐛 **Found a bug?** [Open an issue](https://github.com/yourusername/DataForge/issues)
- 💡 **Have an idea?** [Start a discussion](https://github.com/yourusername/DataForge/discussions)
- 📧 **Email**: support@dataforge.ai
- 📚 **Documentation**: http://docs.dataforge.ai

---

## Acknowledgments

- **Anthropic** for Claude API and AI capabilities
- **FastAPI** community for excellent web framework
- **React** and **Vite** for modern frontend tooling
- **Kaggle**, **HuggingFace**, and **Google Sheets** APIs for data integration
- All contributors and testers who've helped shape DataForge

---

**Built with ❤️ for data teams who care about quality.**

_Made for hackathons. Built for enterprises. Your data deserves better._
