# DataForge Quick Start Reference

## 🚀 Get Started in 3 Steps

```bash
# 1. Clone & setup
git clone https://github.com/yourusername/DataForge.git
cd DataForge
cp .env.example .env

# 2. Add API key (edit .env)
ANTHROPIC_API_KEY=sk-ant-...

# 3. Run everything
docker-compose up --build
```

**Access at:**

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Docs: http://localhost:8000/docs

---

## 📋 Development Workflow

```bash
# Install dependencies
make install

# Start dev environment
make dev

# Run tests
make test

# Format code
make format

# See all commands
make help
```

---

## 🔗 Integration Points (For Team)

### Frontend Member

```javascript
// .env file
VITE_API_URL=http://backend:8000

// API calls
POST /api/analyze (upload CSV)
GET  /api/report/{job_id} (get results)
WS   /ws/{job_id} (real-time progress)
```

### Backend Member

```python
# Start server
uvicorn main:app --reload

# Key routes to implement
@app.post("/api/analyze")
@app.get("/api/report/{job_id}")
@app.websocket("/ws/{job_id}")
```

### Analytics Member

```python
# Core class
from dataforge_analytics import DataQualityAnalyzer

analyzer = DataQualityAnalyzer()
report = analyzer.analyze_dataset("data.csv")
```

### DevOps (You)

```bash
# Orchestrate all pieces
docker-compose up
make dev        # Development
docker-compose build  # Production
```

---

## 📁 Key Files

| File                       | Purpose                       |
| -------------------------- | ----------------------------- |
| `docker-compose.yml`       | Service orchestration         |
| `.env.example`             | Environment template          |
| `Makefile`                 | Development commands          |
| `backend/Dockerfile`       | Backend container             |
| `frontend/Dockerfile`      | Frontend container            |
| `backend/integrations/`    | Kaggle, Sheets, HF connectors |
| `cli/dataforge_cli.py`     | CLI tool                      |
| `.github/workflows/ci.yml` | CI/CD pipeline                |
| `README.md`                | Main documentation            |
| `docs/architecture.md`     | Technical design              |
| `INTEGRATION_CONTRACT.md`  | Team collaboration guide      |

---

## ⚡ Common Commands

```bash
# Development
make dev           # Start all services
make test          # Run tests
make lint          # Check code quality
make clean         # Clean build artifacts

# Docker
docker-compose up --build    # Build & run
docker-compose down          # Stop services
docker-compose logs -f       # View logs

# CLI (after installation)
dataforge profile data.csv                    # Quick profile
dataforge analyze data.csv --output json      # Full analysis
dataforge compare file1.csv file2.csv         # Compare datasets
```

---

## 🐛 Troubleshooting

### Redis connection error

```bash
# Ensure Redis is running
docker-compose ps
# or
redis-server
```

### Port already in use

```bash
# Change port in docker-compose.yml
# Or kill process: lsof -i :5173
```

### API not connecting

```bash
# Check VITE_API_URL in frontend .env
# Should be http://backend:8000 (Docker) or http://localhost:8000 (local)
```

### Tests failing

```bash
# Run with more verbosity
pytest -v -s
# Check coverage
pytest --cov
```

---

## 📞 Help

- See `INTEGRATION_CONTRACT.md` for detailed integration points
- See `README.md` for full documentation
- See `docs/architecture.md` for technical design
- Check `.github/workflows/ci.yml` for CI/CD setup

---

## ✅ Before Submission

- [ ] `make test` passes
- [ ] `make docker` builds successfully
- [ ] Demo script runs: `bash scripts/demo.sh`
- [ ] README is up-to-date
- [ ] `.env.example` has all required variables
- [ ] Git history is clean
- [ ] All files committed (except .env, node_modules, **pycache**)

---

**Keep this handy! 📌**
