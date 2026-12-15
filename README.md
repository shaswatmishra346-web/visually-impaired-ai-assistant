# Assistive AI Platform

Real-time computer vision for visually impaired navigation. Phone camera → audio descriptions of surroundings. Works offline.

## What it does

Point your phone camera at the world. Hear: "Person left, 2 meters." "Text: Exit sign." "Stairs down, 1 meter." Runs at ~15 FPS on a mid-range phone. No cloud, no account, no data leaves the device.

**Core capabilities:**
- Object detection (YOLOv8n ONNX) — 80 classes, distance + direction
- Scene description (BLIP / LLaVA) — natural language summaries
- OCR (EasyOCR + DistilBERT post-correction) — reads signs, labels, menus
- TTS (pyttsx3 offline, Web Speech API in browser) — speaks everything
- Emergency alerts — proximity warnings for vehicles, stairs, drop-offs
- Offline-first — detection + OCR work without internet; VLM falls back gracefully

## Who this is for

- Visually impaired users navigating unfamiliar spaces
- O&M trainers as a teaching aid
- Researchers in assistive tech / edge CV
- Anyone building accessible applications

## Architecture (the short version)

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

- **Frontend**: Next.js 14 App Router, TypeScript, Tailwind, Radix UI. Camera via react-webcam. Audio via Web Speech API. PWA-ready.
- **Backend**: FastAPI + Uvicorn. ONNX Runtime for YOLO, Transformers for VLM, EasyOCR for text. Redis for token blacklist (memory fallback). Structured JSON logging.
- **Real-time**: WebSocket at `/ws/{client_id}`. Client sends base64 JPEG (~500KB, 1920px max) at ~15 FPS. Server returns detections, OCR, scene description, alerts, latency, FPS.
- **Inference**: 4-worker thread pool keeps event loop free. All three models run in parallel per frame.
- **Auth**: JWT (HS256), 30min access / 7day refresh. Dev mode works without token.

## Quick start

### Docker (easiest)

```bash
git clone https://github.com/shaswatmishra346-web/visually-impaired-ai-assistant.git
cd visually-impaired-ai-assistant

# REQUIRED: generate a secret key
cp backend/.env.example backend/.env
# Edit backend/.env → SECRET_KEY=$(openssl rand -hex 32)

docker-compose up --build -d

# Verify
curl http://localhost:8000/health
# Frontend at http://localhost:3000
```

### Local development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # set SECRET_KEY
redis-server  # required
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local
npm run dev
```

**Models:** YOLOv8n ONNX downloads automatically on first run (~6 MB). For VLM offline, download BLIP-base and set `VLM_LOCAL_MODEL_PATH` in `.env`.

## Project structure (what matters)

```
backend/
├── app/
│   ├── api/
│   │   ├── websocket.py      # Main real-time endpoint (20KB)
│   │   ├── inference.py      # REST: /api/detect
│   │   ├── ocr.py            # REST: /api/ocr
│   │   ├── vlm.py            # REST: /api/describe
│   │   └── tts.py            # REST: /api/speak
│   ├── core/
│   │   ├── config.py         # Pydantic Settings (all env-driven)
│   │   ├── auth.py           # JWT + Redis token blacklist
│   │   └── geometry.py       # Distance/direction from bbox
│   ├── models/
│   │   └── onnx_model.py     # YOLOv8 ONNX wrapper
│   ├── services/
│   │   ├── object_detection_service.py
│   │   ├── vlm_service.py    # BLIP/LLaVA with fallback chain
│   │   ├── ocr_service.py    # EasyOCR + MLM post-processing
│   │   └── tts_service.py    # pyttsx3 wrapper
│   └── main.py               # App entry, lifespan, health
└── requirements.txt

frontend/
├── pages/app.tsx             # Main real-time view (27KB)
├── src/components/app/       # CameraView, DetectionList, SceneDescriptionPanel, OCRPanel, StatsBar
├── src/components/ui/        # Design system (Button, Card, Badge, etc.)
├── src/hooks/                # Custom React hooks
├── tailwind.config.ts        # Custom design tokens
└── package.json
```

## API (the endpoints you'll actually use)

| Method | Endpoint | What it does |
|--------|----------|--------------|
| GET | `/health` | Full health check (all services) |
| POST | `/api/detect` | Object detection (base64 → detections) |
| POST | `/api/ocr` | Text recognition (base64 → text + bboxes) |
| POST | `/api/describe` | Scene description (base64 → caption) |
| POST | `/api/speak` | TTS (text → audio) |
| WS | `/ws/{client_id}` | Real-time frame streaming |

**WebSocket message format:**
```json
// Client → Server
{"frame": "base64_jpeg", "timestamp": 1234567890.123, "client_id": "abc"}

// Server → Client
{
  "detections": [{"bbox": [x1,y1,x2,y2], "label": "person", "confidence": 0.92, "distance": 2.3, "direction": "center"}],
  "ocr_results": [{"text": "EXIT", "confidence": 0.87, "bbox": [...]}],
  "scene_description": "A hallway with a person near a door.",
  "vlm_source": "blip",
  "emergency_alerts": [{"type": "proximity", "label": "car", "distance": 0.8, "message": "Warning: car at 0.8m left"}],
  "latency_ms": 42,
  "fps": 23.5
}
```

## Configuration (backend/.env)

| Variable | Required | Notes |
|----------|----------|-------|
| `SECRET_KEY` | **YES** | `openssl rand -hex 32` |
| `ENVIRONMENT` | No | `development` / `staging` / `production` |
| `REDIS_HOST` | No | Default `localhost` |
| `VLM_MODEL_NAME` | No | HF model ID or `local` for offline |
| `VLM_LOCAL_MODEL_PATH` | No | Path if using local VLM |
| `ALLOWED_ORIGINS` | No | Comma-separated, no wildcards in prod |
| `RATE_LIMIT_ENABLED` | No | Enable in production |
| `MAX_FRAME_SIZE_BYTES` | No | Default 524288 (500KB) |

Frontend only needs `NEXT_PUBLIC_BACKEND_URL` in `.env.local`.

## Testing

```bash
# Backend
cd backend && pytest                    # All tests
pytest --cov=app --cov-report=html      # With coverage
pytest tests/test_detection.py -v       # Single file

# Frontend
cd frontend && npm run lint             # ESLint
npx tsc --noEmit                        # Type check
npm run build                           # Build verification
```

**Manual checklist:**
- [ ] WebSocket connects, receives frames
- [ ] Detections draw correctly with distance/direction
- [ ] OCR reads text, speaks it
- [ ] Scene description generates + speaks
- [ ] Emergency alerts fire for close objects (<1.5m)
- [ ] High contrast mode toggles
- [ ] Keyboard navigation works end-to-end
- [ ] Screen reader (NVDA/JAWS/VoiceOver) announces updates
- [ ] Mobile back camera works
- [ ] PWA installs, works offline

## Deployment notes

- **Models**: Stored in `/app/models` (Docker volume). For air-gapped, pre-download YOLO + VLM and set `VLM_LOCAL_MODEL_PATH`.
- **GPU**: Use `onnxruntime-gpu` + NVIDIA Container Toolkit. CPU works fine with yolov8n (~15 FPS on modern laptop).
- **Reverse proxy**: Nginx needs WebSocket upgrade support (see `docker-compose.prod.yml` example).
- **Security**: Set `SECRET_KEY`, `ALLOWED_ORIGINS` to exact domains, `RATE_LIMIT_ENABLED=true`, `ENVIRONMENT=production`, Redis password + TLS.
- **Scaling**: Multiple backend replicas behind LB. Redis for shared token blacklist. WebSocket sticky sessions required.

## Performance (rough numbers, CPU, yolov8n)

| Component | Latency |
|-----------|---------|
| YOLOv8 detection | 20–40 ms |
| EasyOCR | 100–300 ms |
| BLIP caption | 500–1500 ms |
| **Total pipeline (parallel)** | **50–100 ms** |

Thread pool = 4 workers. Tune with CPU cores. Reduce frame size / resolution for speed.

## Accessibility

Built to WCAG 2.1 AA:
- Semantic HTML, ARIA live regions (polite for updates, assertive for emergencies)
- Full keyboard navigation (Tab, Enter, Space, Escape)
- High contrast mode (persisted)
- Reduced motion support
- Tested with NVDA, JAWS, VoiceOver
- Touch targets ≥ 44×44px

## Known limitations

- VLM (BLIP/LLaVA) is slow on CPU — 0.5–1.5s per frame. Use smaller model or GPU.
- EasyOCR struggles with curved text, low contrast, handwriting.
- Distance estimation assumes monocular camera — approximate, not precise.
- Emergency alerts are heuristic-based (bbox proximity + approach rate), not perfect.
- No multi-camera / stereo depth yet.
- iOS Safari requires HTTPS for camera + Web Speech API.

## Roadmap

- Multi-language TTS (Coqui)
- Custom OCR vocabulary
- Haptic feedback (mobile vibration API)
- Object tracking across frames (DeepSORT)
- Voice commands for hands-free control
- On-device LLM for scene reasoning (llama.cpp)
- Native mobile apps (React Native)

## License

MIT — see LICENSE file.

## Acknowledgments

- Ultralytics (YOLOv8)
- Hugging Face (Transformers, model hub)
- JaidedAI (EasyOCR)
- Radix UI (accessible primitives)
- ONNX Runtime (cross-platform inference)
- Beta testers from the visually impaired community

---

**If this helps you or someone you know, contribute or share. Star the repo if it's useful.**