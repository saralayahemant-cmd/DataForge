"""API Reference Documentation for DataForge."""

# This file is a reference guide - actual content is in OpenAPI/Swagger

## Endpoints Overview

### Analysis Endpoints

- POST `/api/analyze` - Start new analysis job
- GET `/api/report/{job_id}` - Get analysis report
- GET `/api/status/{job_id}` - Get job status

### Import Endpoints

- POST `/api/import/kaggle` - Import from Kaggle
- POST `/api/import/sheets` - Import from Google Sheets
- POST `/api/import/huggingface` - Import from HuggingFace
- POST `/api/import/csv` - Import from CSV URL

### WebSocket Endpoints

- WS `/ws/{job_id}` - Real-time progress updates

### Health & Admin

- GET `/health` - Service health check
- GET `/docs` - OpenAPI/Swagger documentation
- GET `/redoc` - ReDoc documentation

## Implementation Notes

- See backend/routers/ for endpoint implementations
- See backend/services/ for business logic
- Pydantic models in backend/models/ for request/response validation
- WebSocket integration with backend/integrations/websocket_handler.py

For detailed API documentation:

1. Run: docker-compose up
2. Open: http://localhost:8000/docs (Swagger UI)
3. Or: http://localhost:8000/redoc (ReDoc)
