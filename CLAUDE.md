# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Assistive AI Platform** - Real-time computer vision and multimodal AI for visually impaired users. Combines object detection (YOLOv8), scene description (BLIP/LLaVA), OCR (EasyOCR), and TTS to provide environmental awareness through audio feedback.

## Architecture

```
Frontend (Next.js 14) ←→ WebSocket ←→ Backend (FastAPI)
                                    ↓
                         ThreadPoolExecutor (4 workers)
                                    ↓
                    ┌────────┬────────┬────────┬────────┐
                    │ YOLOv8 │ BLIP/  │EasyOCR │  TTS   │
                    │ (ONNX) │ LLaVA  │ + MLM  │        │
                    └────────┴────────┴────────┴────────┘
```

- **Frontend**: Next.js 14 (App Router), TypeScript, Tailwind CSS, Radix UI
- **Backend**: FastAPI, Uvicorn, ONNX Runtime, Transformers, EasyOCR, Redis
- **Real-time**: WebSocket at `/ws/{client_id}` for frame streaming
- **Inference**: Parallel execution in thread pool to prevent event loop blocking

## Common Development Commands

### Backend (from `/backend` directory)

```bash
# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # Edit SECRET_KEY (generate: openssl rand -hex 32)

# Run
redis-server  # Required
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Test
pytest                    # All tests
pytest tests/test_detection.py -v  # Single test file
pytest -k "async" -v      # Async tests only
pytest --cov=app --cov-report=html  # With coverage

# Lint & Type Check
pip install ruff mypy
ruff check app/ tests/
mypy app/ --ignore-missing-imports
```

### Frontend (from `/frontend` directory)

```bash
# Setup
npm install
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local

# Run
npm run dev           # Development server (localhost:3000)
npm run build         # Production build
npm start             # Production server

# Test & Lint
npm run lint          # ESLint
npx tsc --noEmit      # TypeScript type check
```

### Docker (from root)

```bash
docker-compose up --build -d    # Start all services
docker-compose logs -f backend  # View backend logs
docker-compose logs -f frontend # View frontend logs
docker-compose down             # Stop all services
```

### Health Checks

```bash
curl http://localhost:8000/health  # Backend health
curl http://localhost:3000         # Frontend
curl http://localhost:8000/docs    # Swagger API docs
```

## Key Files & Directories

### Backend (`/backend/app/`)
- `main.py` - App entry point, lifespan, health endpoints
- `api/websocket.py` - Main real-time WebSocket endpoint (20KB)
- `api/inference.py` - REST: `/api/detect` (object detection)
- `api/ocr.py` - REST: `/api/ocr` (text recognition)
- `api/vlm.py` - REST: `/api/describe` (scene description)
- `api/tts.py` - REST: `/api/speak` (text-to-speech)
- `core/config.py` - Pydantic Settings (env-driven config)
- `core/auth.py` - JWT auth, token blacklist (Redis + memory fallback)
- `core/geometry.py` - Distance/direction estimation
- `models/onnx_model.py` - YOLOv8 ONNX detector wrapper
- `services/object_detection_service.py` - Detection business logic
- `services/vlm_service.py` - BLIP/LLaVA with fallback chain
- `services/ocr_service.py` - EasyOCR + MLM post-processing
- `services/tts_service.py` - pyttsx3 wrapper
- `services/redis_service.py` - Redis client

### Frontend (`/frontend/`)
- `pages/app.tsx` - Main real-time application view (27KB)
- `pages/index.tsx` - Landing page
- `src/components/app/` - CameraView, DetectionList, SceneDescriptionPanel, OCRPanel, StatsBar, AppShell
- `src/components/ui/` - Base design system (Button, Card, Badge, Input, etc.)
- `src/hooks/` - Custom React hooks
- `src/lib/utils.ts` - Utilities (cn, etc.)
- `src/styles/globals.css` - Design system tokens
- `tailwind.config.ts` - Custom design system config

## Important Configuration

### Backend Environment (`backend/.env`)
| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | **YES** | JWT signing key (`openssl rand -hex 32`) |
| `ENVIRONMENT` | No | `development`, `staging`, `production` |
| `REDIS_HOST` | No | Redis host (default: localhost) |
| `MODEL_BASE_PATH` | No | Base path for models (default: `/app/models`) |
| `VLM_MODEL_NAME` | No | HF model ID or local path |
| `ALLOWED_ORIGINS` | No | CORS origins (comma-separated) |
| `RATE_LIMIT_ENABLED` | No | Enable rate limiting |

### Frontend Environment (`frontend/.env.local`)
| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_BACKEND_URL` | **YES** | Backend WebSocket/API base URL |

## API Reference

### REST Endpoints
- `GET /health` - Comprehensive health check
- `POST /api/detect` - Object detection (base64 frame → detections)
- `POST /api/ocr` - Text recognition (base64 frame → OCR results)
- `POST /api/describe` - Scene description (base64 frame → VLM description)
- `POST /api/speak` - Text-to-speech (text → audio)
- `GET /api/vlm/status` - VLM service status

### WebSocket
```
WS  ws://localhost:8000/ws/{client_id}?token={jwt}
```

**Client → Server**: `{ "frame": "base64_jpeg", "timestamp": 1234567890.123, "client_id": "client_abc" }`

**Server → Client**: `{ detections, ocr_results, scene_description, vlm_source, emergency_alerts, latency_ms, fps }`

### Authentication
- REST: `Authorization: Bearer <access_token>`
- WebSocket: `?token=<access_token>` query parameter
- Development: Works without token (auto-generates dev user)

## Testing

### Backend
```bash
cd backend
pytest                          # All tests
pytest tests/test_detection.py -v  # Specific file
pytest -k "async" -v            # Async tests
pytest --cov=app --cov-report=html  # Coverage
```

### Frontend
```bash
cd frontend
npm run lint        # ESLint
npx tsc --noEmit    # Type check
npm run build       # Build verification
```

### CI Pipeline (`.github/workflows/ci.yml`)
- Backend: ruff lint → mypy type check → pytest
- Frontend: npm lint → tsc type check → npm build
- Docker build & test on main branch push
- Trivy security scan

## Key Implementation Details

### Inference Pipeline
- ThreadPoolExecutor with 4 workers prevents blocking the event loop
- Parallel execution: YOLOv8, VLM, OCR run simultaneously
- Frame throttling: ~15fps client-side (66ms interval)
- Max frame: 500KB base64, 1920px max dimension

### Emergency Alerts
- Proximity warnings for hazards (vehicles, stairs, drop-offs)
- Approach-rate detection (works offline)
- Triggered in `websocket.py` based on detection distance/direction

### Offline Mode
- Core detection & OCR work without internet
- VLM falls back gracefully (BLIP → local LLaVA → offline message)
- Redis used for token blacklist + caching (memory fallback available)

### Accessibility (WCAG 2.1 AA)
- Semantic HTML5, ARIA labels, live regions
- Keyboard navigation (Tab, Enter, Space, Escape)
- High contrast mode toggle (persisted)
- Reduced motion support (`prefers-reduced-motion`)
- Screen reader optimized (NVDA, JAWS, VoiceOver)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `SECRET_KEY` validation error | Run `openssl rand -hex 32` and set in `.env` |
| WebSocket connection refused | Check backend running on port 8000 |
| "Invalid image" errors | Reduce camera resolution/quality |
| VLM model not loading | Set `VLM_LOCAL_MODEL_PATH` or ensure HF access |
| Redis connection failed | Start redis-server or `docker-compose up redis` |
| CORS errors | Add origin to `ALLOWED_ORIGINS` or `TUNNEL_HOST` |
| Low FPS / high latency | Use smaller model, reduce resolution, enable CUDA |

## Adding New Features

### New Detection Classes
1. Update COCO classes in `backend/app/models/onnx_model.py`
2. Retrain/export YOLO model with new classes
3. Update `EMERGENCY_CLASSES` in `websocket.py` if safety-critical
4. Add TTS translations

### New VLM Models
1. Add config to `VLM_MODEL_CONFIGS` in `vlm_service.py`
2. Implement `_map_model_name_to_type()` logic
3. Test quality/fallback chain
4. Document VRAM/latency requirements

## Code Style

- **Python**: Black (88 chars), isort, type hints required
- **TypeScript**: ESLint + Prettier, strict mode, explicit types
- **Git**: Conventional commits (`feat:`, `fix:`, `docs:`, `refactor:`)

## Project Docs
- `README.md` - Full project documentation
- `QUICK_START.md` - Quick start guide
- `MOBILE_USAGE_GUIDE.md` - Mobile/PWA usage
- `LOCAL_NETWORK_ACCESS_GUIDE.md` - Network access setup
- `FRONTEND_TESTING_GUIDE.md` - Frontend testing
- `backend/README.md` - Backend specifics
- `frontend/README.md` - Frontend specifics