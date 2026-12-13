# Assistive AI Platform

> **Real-time computer vision and multimodal AI for visually impaired users**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![WCAG 2.1 AA](https://img.shields.io/badge/WCAG-2.1%20AA-compliant-purple.svg)](https://www.w3.org/WAI/standards-guidelines/wcag/)

---

## 🎯 Project Overview

The **Assistive AI Platform** is an open-source, real-time assistive technology that helps people who are blind or visually impaired navigate their environment using AI-powered computer vision. The platform combines multiple AI models running in parallel to provide comprehensive environmental awareness through audio feedback.

### Core Capabilities

| Feature | Description | Technology |
|---------|-------------|------------|
| **Object Detection** | Real-time detection of 80+ object classes (people, vehicles, furniture, signs, obstacles) with distance & direction estimation | YOLOv8 ONNX (edge-optimized) |
| **Scene Description** | Natural-language summaries of the environment: layout, activities, notable objects, spatial relationships | BLIP / LLaVA (Vision-Language Models) |
| **Text Recognition (OCR)** | Reads signs, labels, documents, screens in 50+ languages with language-model post-correction | EasyOCR + DistilBERT MLM |
| **Audio Feedback** | All information spoken via high-quality TTS with adjustable voice, rate, volume | pyttsx3 (offline) / Web Speech API |
| **Emergency Alerts** | Proximity warnings for hazards (vehicles, stairs, drop-offs) with approach-rate detection | Custom logic, works offline |
| **Offline Mode** | Core detection & OCR work without internet; syncs when connection restores | Local ONNX models, graceful degradation |

### Who This Helps

- **Visually impaired individuals** navigating indoor/outdoor spaces
- **Orientation & mobility trainers** as a teaching aid
- **Researchers** in assistive technology and computer vision
- **Developers** building accessible applications

---

## 🏗 Architecture

### High-Level Data Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           ASSISTIVE AI PLATFORM                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐     WebSocket (real-time)     ┌──────────────────────┐   │
│  │   FRONTEND   │ ◄────────────────────────────► │       BACKEND        │   │
│  │  (Next.js 14)│     Base64 JPEG frames         │      (FastAPI)       │   │
│  └──────────────┘     JSON results                └──────────┬───────────┘   │
│        │                                                    │               │
│        │  ┌─────────────────────────────────────────────────┼───────────┐   │
│        │  │              INFERENCE PIPELINE                 │           │   │
│        │  │  ┌─────────────┐ ┌─────────┐ ┌────────┐ ┌──────┐ │           │   │
│        │  │  │   YOLOv8    │ │  BLIP/  │ │EasyOCR │ │ TTS  │ │           │   │
│        │  │  │  (ONNX)     │ │  LLaVA  │ │ + MLM  │ │      │ │           │   │
│        │  │  └──────┬──────┘ └────┬────┘ └────┬───┘ └──┬───┘ │           │   │
│        │  │         │            │           │        │     │           │   │
│        │  │         ▼            ▼           ▼        ▼     │           │   │
│        │  │  ┌─────────────────────────────────────────────┐   │           │   │
│        │  │  │          ThreadPoolExecutor (4 workers)     │   │           │   │
│        │  │  │      (prevents event loop blocking)         │   │           │   │
│        │  │  └─────────────────────────────────────────────┘   │           │   │
│        │  └────────────────────────────────────────────────────┘           │   │
│        │                                                                     │
│        ▼                                                                     ▼
│  ┌──────────────┐                                                    ┌──────────────┐
│  │  Browser     │                                                    │    Redis     │
│  │  TTS /       │                                                    │  (token      │
│  │  Web Speech  │                                                    │   blacklist, │
│  │  API         │                                                    │   caching)   │
│  └──────────────┘                                                    └──────────────┘
```

### Detailed Data Flow

1. **Camera Capture** → Frontend captures webcam frames (1280×720 @ 30fps)
2. **Frame Encoding** → JPEG → Base64 (quality 0.7, ~15fps throttled client-side)
3. **WebSocket Send** → Binary frames sent to `/ws/{client_id}`
4. **Parallel Inference** → Backend runs detection, OCR, VLM in thread pool
5. **Emergency Check** → Proximity + approach-rate analysis (works offline)
6. **Response** → JSON with detections, OCR text, scene description, alerts
7. **Audio Output** → Frontend speaks via Web Speech API (emergency = priority)

### Component Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        EXTERNAL SYSTEMS                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Camera     │  │   Hugging    │  │     Redis Server     │  │
│  │   (Webcam)   │  │   Face Hub   │  │   (optional cache)   │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
└─────────┼─────────────────┼──────────────────────┼──────────────┘
          │                 │                      │
          ▼                 ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js 14)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ CameraView   │  │ WebSocket    │  │ Audio Output         │  │
│  │ (react-webcam)│  │ Client       │  │ (Web Speech API)     │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────────────────┘  │
└─────────┼─────────────────┼──────────────────────────────────────┘
          │                 │
          │   WS: ws://localhost:8000/ws/{client_id}
          │   REST: http://localhost:8000/api/*
          ▼                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                        BACKEND (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    API ROUTERS                            │  │
│  │  ┌──────────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌────────────┐ │  │
│  │  │ WebSocket│ │Detect│ │ OCR  │ │ VLM  │ │ TTS        │ │  │
│  │  │ /ws/     │ │/api/ │ │/api/ │ │/api/ │ │/api/speak  │ │  │
│  │  └────┬─────┘ └──┬───┘ └──┬───┘ └──┬───┘ └─────┬──────┘ │  │
│  └───────┼───────────┼────────┼────────┼─────────┼──────────┘  │
│          │           │        │        │         │             │
│          ▼           ▼        ▼        ▼         ▼             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              INFERENCE PIPELINE (ThreadPoolExecutor)      │  │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐  │  │
│  │  │ Object       │ │ Scene        │ │ OCR              │  │  │
│  │  │ Detection    │ │ Description  │ │ Service          │  │  │
│  │  │ Service      │ │ (VLM Service)│ │                  │  │  │
│  │  └──────┬───────┘ └──────┬───────┘ └────────┬─────────┘  │  │
│  └─────────┼────────────────┼───────────────────┼────────────┘  │
│            │                │                   │               │
│            ▼                ▼                   ▼               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                      MODEL LAYER                           │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐  │  │
│  │  │ YOLOv8 ONNX │  │ BLIP /      │  │ EasyOCR +        │  │  │
│  │  │ (onnx_model)│  │ LLaVA       │  │ DistilBERT MLM   │  │  │
│  │  └─────────────┘  └─────────────┘  └──────────────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠 Tech Stack

### Backend

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| API Framework | FastAPI | 0.104+ | High-performance async API |
| ASGI Server | Uvicorn | 0.27+ | Production ASGI server |
| Object Detection | ONNX Runtime + YOLOv8 | 1.18+ | Edge-optimized inference |
| Vision-Language | Transformers (BLIP, LLaVA) | 4.41+ | Scene understanding |
| OCR | EasyOCR | 1.7+ | Multi-language text recognition |
| Language Model | DistilBERT (fill-mask) | 4.41+ | OCR post-correction |
| TTS | pyttsx3 | 2.90+ | Offline text-to-speech |
| Auth | python-jose (JWT) + passlib (bcrypt) | Latest | Authentication & security |
| Caching/State | Redis | 7-alpine | Token blacklist, session cache |
| Logging | python-json-logger | 2.0+ | Structured JSON logging |
| Validation | Pydantic v2 | 2.7+ | Request/response validation |

### Frontend

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Framework | Next.js | 14.2 (App Router) | React framework |
| Language | TypeScript | 5.4+ | Type-safe development |
| Styling | Tailwind CSS | 3.4+ | Utility-first CSS |
| UI Components | Radix UI | Latest | Accessible primitives |
| Camera | react-webcam | 7.2+ | Webcam access |
| Icons | Lucide React | 0.446+ | Icon system |
| Utilities | clsx, tailwind-merge, cva | Latest | Class composition |

### Infrastructure

| Component | Technology | Purpose |
|-----------|------------|---------|
| Containerization | Docker + Docker Compose | Multi-service orchestration |
| Reverse Proxy | Nginx (production) | SSL termination, load balancing |
| Process Manager | Systemd / Docker | Service management |
| Monitoring | Health endpoints + JSON logs | Observability |

---

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose** (recommended) OR
- **Python 3.11+** + **Node 18+** + **Redis 7+**

### Option 1: Docker (Recommended — Easiest)

```bash
# 1. Clone the repository
git clone <repository-url>
cd assistive-ai-platform

# 2. Configure environment (REQUIRED)
cp backend/.env.example backend/.env
# Edit backend/.env - MUST set SECRET_KEY:
# Generate with: openssl rand -hex 32

# 3. Start all services
docker-compose up --build -d

# 4. Verify health
curl http://localhost:8000/health
curl http://localhost:3000

# 5. View logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Services:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Redis: localhost:6379

### Option 2: Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env - REQUIRED: SECRET_KEY=your-64-char-hex-string

# Download models (first run - models go to ./app/models/)
# See "Model Management" section below

# Start Redis (required)
redis-server

# Run backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

---

## 📁 Project Structure

```
assistive-ai-platform/
├── backend/                          # FastAPI Backend
│   ├── app/
│   │   ├── api/                      # API Routes
│   │   │   ├── __init__.py
│   │   │   ├── inference.py          # REST: /api/detect
│   │   │   ├── ocr.py                # REST: /api/ocr
│   │   │   ├── vlm.py                # REST: /api/describe
│   │   │   ├── tts.py                # REST: /api/speak
│   │   │   └── websocket.py          # WS: /ws/{client_id} (main real-time endpoint)
│   │   ├── core/                     # Core Infrastructure
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # JWT auth, token blacklist
│   │   │   ├── config.py             # Pydantic Settings (env-driven)
│   │   │   ├── geometry.py           # Distance/direction estimation
│   │   │   ├── rate_limit.py         # Rate limiting middleware
│   │   │   ├── request_id.py         # Request tracing
│   │   │   ├── structured_logging.py # JSON logging
│   │   │   └── validation.py         # Frame size/format validation
│   │   ├── models/                   # Model Wrappers
│   │   │   ├── __init__.py
│   │   │   ├── onnx_model.py         # YOLOv8 ONNX detector
│   │   │   └── README.md
│   │   ├── services/                 # Business Logic
│   │   │   ├── __init__.py
│   │   │   ├── object_detection_service.py
│   │   │   ├── vlm_service.py        # BLIP/LLaVA with fallback chain
│   │   │   ├── ocr_service.py        # EasyOCR + MLM post-processing
│   │   │   ├── tts_service.py        # pyttsx3 wrapper
│   │   │   └── redis_service.py      # Redis client
│   │   ├── main.py                   # App entry point, lifespan, health
│   │   └── __init__.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── .env.example                  # ← COPY TO .env AND EDIT
│   ├── run_tests.sh
│   └── run_tests.bat
│
├── frontend/                         # Next.js Frontend
│   ├── pages/
│   │   ├── _app.tsx                  # App wrapper, providers
│   │   ├── _document.tsx             # HTML document structure
│   │   ├── index.tsx                 # Landing page
│   │   └── app.tsx                   # Main application (real-time view)
│   ├── public/
│   │   ├── favicon.svg
│   │   └── manifest.json             # PWA manifest
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/                   # Base design system
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── Badge.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Separator.tsx
│   │   │   │   ├── StatusIndicator.tsx
│   │   │   │   ├── Switch.tsx
│   │   │   │   ├── Slider.tsx
│   │   │   │   ├── Tooltip.tsx
│   │   │   │   └── index.ts
│   │   │   └── app/                  # App-specific components
│   │   │       ├── CameraView.tsx
│   │   │       ├── DetectionCard.tsx
│   │   │       ├── DetectionList.tsx
│   │   │       ├── SceneDescriptionPanel.tsx
│   │   │       ├── OCRPanel.tsx
│   │   │       ├── StatsBar.tsx
│   │   │       ├── AppShell.tsx
│   │   │       └── index.ts
│   │   ├── lib/
│   │   │   └── utils.ts              # Utilities (cn, etc.)
│   │   ├── hooks/                    # Custom React hooks
│   │   └── styles/
│   │       └── globals.css           # Design system tokens
│   ├── Dockerfile
│   ├── next.config.js
│   ├── tailwind.config.ts            # Custom design system config
│   ├── postcss.config.js
│   ├── package.json
│   ├── tsconfig.json
│   └── README.md
│
├── docker-compose.yml                # Multi-service orchestration
├── docker-compose.prod.yml           # Production compose (optional)
├── start_all.sh / start_all.bat      # Convenience scripts
├── QUICK_START.md                    # Quick start guide
├── MOBILE_USAGE_GUIDE.md             # Mobile/PWA usage
├── LOCAL_NETWORK_ACCESS_GUIDE.md     # Network access setup
├── FRONTEND_TESTING_GUIDE.md         # Frontend testing
├── SIMPLE_EXPLANATION.md             # Simple project explanation
├── CLAUDE.md                         # AI assistant guidance
├── test_*.py                         # Test scripts
└── README.md                         # This file
```

---

## 🔧 Configuration

### Backend Environment Variables (`backend/.env`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | **YES** | - | JWT signing key (generate: `openssl rand -hex 32`) |
| `ENVIRONMENT` | No | `development` | `development`, `staging`, `production` |
| `HOST` | No | `0.0.0.0` | Server bind address |
| `PORT` | No | `8000` | Server port |
| `REDIS_HOST` | No | `localhost` | Redis host |
| `REDIS_PORT` | No | `6379` | Redis port |
| `REDIS_PASSWORD` | No | - | Redis password (optional) |
| `MODEL_BASE_PATH` | No | `/app/models` | Base path for model files |
| `YOLO_MODEL_PATH` | No | `yolov8n.onnx` | YOLO model filename |
| `VLM_MODEL_NAME` | No | `Salesforce/blip-image-captioning-base` | HF model ID or local path |
| `VLM_LOCAL_MODEL_PATH` | No | - | Optional local path for offline VLM |
| `MAX_FRAME_SIZE_BYTES` | No | `524288` | Max frame size (500KB) |
| `MAX_FRAME_DIMENSION` | No | `1920` | Max image width/height |
| `WS_HEARTBEAT_INTERVAL` | No | `30` | WebSocket ping interval (seconds) |
| `WS_MAX_MESSAGE_SIZE` | No | `10485760` | Max WS message (10MB) |
| `RATE_LIMIT_ENABLED` | No | `false` | Enable rate limiting |
| `LOG_LEVEL` | No | `INFO` | Log level |
| `LOG_FORMAT` | No | `json` | `json` or `text` |
| `TUNNEL_HOST` | No | - | Ngrok/tunnel hostname for mobile CORS |
| `ALLOWED_ORIGINS` | No | `http://localhost:3000` | CORS origins (comma-separated) |

### Frontend Environment Variables (`frontend/.env.local`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_BACKEND_URL` | **YES** | - | Backend WebSocket/API base URL |

### Example Production `.env`

```env
# backend/.env (production)
SECRET_KEY=your-64-char-hex-key-from-openssl-rand-hex-32
ENVIRONMENT=production
HOST=0.0.0.0
PORT=8000
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=your-redis-password
MODEL_BASE_PATH=/app/models
YOLO_MODEL_PATH=yolov8n.onnx
VLM_MODEL_NAME=Salesforce/blip-image-captioning-base
MAX_FRAME_SIZE_BYTES=524288
MAX_FRAME_DIMENSION=1920
WS_HEARTBEAT_INTERVAL=30
WS_MAX_MESSAGE_SIZE=10485760
RATE_LIMIT_ENABLED=true
LOG_LEVEL=INFO
LOG_FORMAT=json
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

---

## 📡 API Reference

### REST Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/health` | Comprehensive health check (all services) | No |
| `GET` | `/` | Service info & endpoint list | No |
| `POST` | `/api/detect` | Object detection (base64 frame → detections) | Bearer |
| `POST` | `/api/ocr` | Text recognition (base64 frame → OCR results) | Bearer |
| `POST` | `/api/describe` | Scene description (base64 frame → VLM description) | Bearer |
| `POST` | `/api/speak` | Text-to-speech (text → audio) | Bearer |
| `POST` | `/api/vlm/warmup` | Warm up VLM model | Bearer |
| `GET` | `/api/vlm/status` | VLM service status | Bearer |

### WebSocket Endpoint

```
WS  ws://localhost:8000/ws/{client_id}?token={jwt}
```

**Query Parameters:**
- `client_id` — Unique client identifier (UUID recommended)
- `token` — JWT access token (optional in development)

### Message Formats

#### Client → Server (Frame)

```json
{
  "frame": "base64_jpeg_string",
  "timestamp": 1234567890.123,
  "client_id": "client_abc123"
}
```

#### Server → Client (Results)

```json
{
  "detections": [
    {
      "bbox": [x1, y1, x2, y2],
      "label": "person",
      "confidence": 0.92,
      "distance": 2.3,
      "direction": "center"
    }
  ],
  "ocr_results": [
    { "text": "EXIT", "confidence": 0.87, "bbox": [100, 100, 200, 150] }
  ],
  "scene_description": "A person standing near a door in a hallway.",
  "vlm_source": "blip",
  "vlm_fallback": false,
  "offline_mode": false,
  "emergency_alerts": [
    {
      "type": "proximity",
      "label": "car",
      "distance": 0.8,
      "direction": "left",
      "message": "Warning: car at 0.8 meters, left"
    }
  ],
  "latency_ms": 42.3,
  "fps": 23.5
}
```

### Authentication

- **REST**: `Authorization: Bearer <access_token>`
- **WebSocket**: `?token=<access_token>` query parameter
- **Token expiry**: 30 min (access), 7 days (refresh)
- **Development**: Works without token (auto-generates dev user)

### API Examples (curl)

#### Health Check

```bash
curl http://localhost:8000/health | jq
```

#### Object Detection (REST)

```bash
# Convert image to base64
BASE64_IMAGE=$(base64 -w 0 test_image.jpg)

curl -X POST http://localhost:8000/api/detect \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d "{\"frame\": \"$BASE64_IMAGE\"}" | jq
```

#### Scene Description (REST)

```bash
BASE64_IMAGE=$(base64 -w 0 test_image.jpg)

curl -X POST http://localhost:8000/api/describe \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d "{\"frame\": \"$BASE64_IMAGE\"}" | jq
```

#### OCR (REST)

```bash
BASE64_IMAGE=$(base64 -w 0 test_image.jpg)

curl -X POST http://localhost:8000/api/ocr \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d "{\"frame\": \"$BASE64_IMAGE\"}" | jq
```

#### Text-to-Speech (REST)

```bash
curl -X POST http://localhost:8000/api/speak \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"text": "Hello, this is a test.", "voice": "default", "rate": 1.0}' | jq
```

#### WebSocket Test (wscat)

```bash
# Install wscat: npm install -g wscat
wscat -c "ws://localhost:8000/ws/test_client"
# Then send: {"frame": "base64_string", "timestamp": 1234567890, "client_id": "test_client"}
```

---

## 🎨 Frontend Features

### Accessibility (WCAG 2.1 AA Compliant)

- ✅ Semantic HTML5 structure
- ✅ ARIA labels & live regions for dynamic content
- ✅ Keyboard navigation (Tab, Enter, Space, Escape)
- ✅ Focus visible states
- ✅ High contrast mode toggle (persisted in localStorage)
- ✅ Reduced motion support (`prefers-reduced-motion`)
- ✅ Screen reader optimized (NVDA, JAWS, VoiceOver tested)
- ✅ Scalable text (rem units, browser zoom support)
- ✅ Touch target sizes ≥ 44×44px

### Design System

- **Colors**: Brand amber (`#ec8317`), semantic success/warning/danger
- **Typography**: Inter (sans), Custom display font, JetBrains Mono (data)
- **Spacing**: Custom scale (0.5 → 96, 2px → 24rem)
- **Shadows**: Elevation system (1-4) + branded glows
- **Animations**: Fade, slide, scale, pulse, breathe, shimmer
- **Dark mode**: Default, with system preference detection

### Key Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `CameraView` | Webcam wrapper | Error/loading states, screenshot capture, permission handling |
| `DetectionCard` | Individual detection | Distance/direction badge, confidence, emergency highlight |
| `DetectionList` | Scrollable list | Emergency highlighting, auto-scroll, virtualized |
| `SceneDescriptionPanel` | VLM output | Speak/describe actions, source indicator, fallback notice |
| `OCRPanel` | Text detection | Read aloud, copy text, language detection |
| `StatsBar` | Real-time metrics | FPS, latency, object count, connection status |
| `AppShell` | Main layout | Header, controls, panels, responsive |

### PWA Support

- Installable as Progressive Web App
- Offline-capable (cached assets)
- Mobile camera access (back-facing preferred)
- `manifest.json` configured for standalone mode

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_detection.py -v

# Run async tests
pytest -k "async" -v

# Run with specific markers
pytest -m "not slow" -v

# Verbose output with short traceback
pytest -v --tb=short
```

### Frontend Tests

```bash
cd frontend

# Lint
npm run lint

# Type check
npx tsc --noEmit

# Build verification
npm run build

# Run unit tests (if configured)
npm test
```

### Manual Testing Checklist

- [ ] WebSocket connects & receives frames
- [ ] Object detection draws bounding boxes correctly
- [ ] OCR reads text aloud accurately
- [ ] Scene description generates & speaks
- [ ] Emergency alerts trigger for close objects (< 1.5m)
- [ ] Offline mode activates when backend fails
- [ ] High contrast mode toggles correctly
- [ ] Keyboard navigation works end-to-end
- [ ] Screen reader announces updates
- [ ] Mobile camera (back-facing) works
- [ ] PWA installs & works offline
- [ ] Frame throttling maintains ~15fps
- [ ] Emergency alerts have priority audio

### CI Pipeline (`.github/workflows/ci.yml`)

```yaml
# Runs on every push/PR
- Backend: ruff lint → mypy type check → pytest
- Frontend: npm lint → tsc type check → npm build
- Docker build & test on main branch push
- Trivy security scan
```

---

## 🐳 Deployment

### Docker Compose (Production)

```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    environment:
      - ENVIRONMENT=production
      - SECRET_KEY=${SECRET_KEY}
      - REDIS_HOST=redis
      - ALLOWED_ORIGINS=https://yourdomain.com
    depends_on:
      redis:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G

  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    environment:
      - BACKEND_URL=https://api.yourdomain.com
    depends_on:
      backend:
        condition: service_healthy

  redis:
    image: redis:7-alpine
    volumes: [redis_data:/data]
    command: redis-server --requirepass ${REDIS_PASSWORD}
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]

volumes:
  redis_data:
```

### Environment-Specific Notes

| Environment | Key Differences |
|-------------|-----------------|
| **Development** | CORS: explicit localhost origins, no auth required, hot reload |
| **Staging** | CORS: staging domain, auth required, debug logs |
| **Production** | CORS: exact domains only, auth required, JSON logs, rate limiting, HTTPS/WSS |

### Model Deployment

- Models stored in `/app/models` (mounted volume in Docker)
- For air-gapped: set `VLM_LOCAL_MODEL_PATH` to local model directory
- YOLO: Place `yolov8n.onnx` in model directory
- VLM: Download HF model or use local `llava-v1.5-7b` etc.

### Reverse Proxy (Nginx)

```nginx
# WebSocket upgrade support required
location /ws/ {
    proxy_pass http://backend:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 86400;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}

location /api/ {
    proxy_pass http://backend:8000;
    proxy_set_header X-Real-IP $remote_addr;
}

location / {
    proxy_pass http://frontend:3000;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### Systemd Service (Alternative to Docker)

```ini
# /etc/systemd/system/assistive-ai-backend.service
[Unit]
Description=Assistive AI Backend
After=network.target redis.service

[Service]
Type=exec
User=assistive-ai
WorkingDirectory=/opt/assistive-ai-platform/backend
Environment=PATH=/opt/assistive-ai-platform/backend/venv/bin
ExecStart=/opt/assistive-ai-platform/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

---

## 🔒 Security

### Implemented Protections

- ✅ JWT authentication (HS256, 30min access / 7day refresh)
- ✅ Token blacklisting (Redis + memory fallback) with atomic ops
- ✅ Password hashing (bcrypt, cost factor 12)
- ✅ API key hashing (SHA-256)
- ✅ CORS: explicit origins only (no wildcard)
- ✅ Frame size limits (500KB base64, 1920px max dimension)
- ✅ Image validation (aspect ratio, entropy, dimensions)
- ✅ Rate limiting (configurable, per-IP)
- ✅ Request ID tracing (UUID per request)
- ✅ Structured JSON logging (no secrets in logs)
- ✅ Security headers (X-Content-Type-Options, Referrer-Policy, CSP)

### Security Checklist for Deployment

- [ ] Generate strong `SECRET_KEY` (`openssl rand -hex 32`)
- [ ] Set `ENVIRONMENT=production`
- [ ] Configure `ALLOWED_ORIGINS` to exact production domains
- [ ] Enable `RATE_LIMIT_ENABLED=true`
- [ ] Use HTTPS/WSS (terminate at reverse proxy)
- [ ] Set `REDIS_PASSWORD` and `REDIS_SSL=true`
- [ ] Rotate `SECRET_KEY` periodically (quarterly)
- [ ] Monitor `/health` for service degradation
- [ ] Review logs for authentication failures
- [ ] Run Trivy scan on Docker images
- [ ] Enable audit logging for sensitive operations

### Threat Model

| Threat | Mitigation |
|--------|------------|
| Frame injection | Size limits, format validation, entropy checks |
| Token theft | Short expiry, HTTPS, secure cookies, blacklist |
| Model extraction | Rate limiting, no model endpoints exposed |
| DoS via large frames | 500KB limit, connection limits |
| Audio injection | Server-side TTS only, no user audio input |

---

## 🤝 Contributing

### Development Workflow

1. **Fork & clone** the repository
2. **Create branch**: `git checkout -b feature/your-feature`
3. **Make changes** following code style
4. **Test locally**: `docker-compose up` or local dev servers
5. **Run tests**: `pytest` (backend), `npm run lint` (frontend)
6. **Commit**: Follow conventional commits (`feat:`, `fix:`, `docs:`, `refactor:`)
7. **Push & PR**: Open pull request with description

### Code Style

- **Python**: Black (88 chars), isort, type hints required, mypy strict
- **TypeScript**: ESLint + Prettier, strict mode, explicit types
- **Git**: Conventional commits, signed commits preferred
- **PRs**: Must pass CI, include tests for new features

### Adding New Detection Classes

1. Update `backend/app/models/onnx_model.py` COCO classes list
2. Retrain/export YOLO model with new classes (see Model Training)
3. Update `EMERGENCY_CLASSES` in `websocket.py` if safety-critical
4. Add translations for TTS announcements
5. Add tests for new classes

### Adding New VLM Models

1. Add config to `VLM_MODEL_CONFIGS` in `vlm_service.py`
2. Implement `_map_model_name_to_type()` logic
3. Test quality/fallback chain
4. Document VRAM/latency requirements
5. Update model download scripts

### Code Review Checklist

- [ ] Type hints present and correct
- [ ] No hardcoded secrets or credentials
- [ ] Error handling with appropriate logging
- [ ] Tests added for new functionality
- [ ] Accessibility considerations (ARIA, keyboard, contrast)
- [ ] Performance impact assessed
- [ ] Documentation updated

---

## 📚 Model Management

### YOLOv8 Models

**Download Pre-trained ONNX Models:**

```bash
# From Ultralytics (recommended)
cd backend/app/models
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.onnx
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8s.onnx
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8m.onnx

# Or export from PyTorch
pip install ultralytics
yolo export model=yolov8n.pt format=onnx opset=12
```

**Model Comparison:**

| Model | Size | mAPval | Speed (CPU) | Speed (GPU) | Use Case |
|-------|------|--------|-------------|-------------|----------|
| yolov8n.onnx | 6.2 MB | 37.3 | ~45 FPS | ~200 FPS | Mobile/Edge (default) |
| yolov8s.onnx | 21.5 MB | 44.9 | ~25 FPS | ~120 FPS | Balanced |
| yolov8m.onnx | 51.8 MB | 50.2 | ~12 FPS | ~80 FPS | Accuracy-critical |

### Vision-Language Models (VLM)

**Supported Models:**

| Model | Size | Quality | Speed | VRAM | Offline |
|-------|------|---------|-------|------|---------|
| `Salesforce/blip-image-captioning-base` | 990 MB | Good | Fast | 2 GB | ✅ |
| `Salesforce/blip-image-captioning-large` | 1.9 GB | Better | Medium | 4 GB | ✅ |
| `llava-hf/llava-1.5-7b-hf` | 13 GB | Best | Slow | 16 GB | ✅ |
| `llava-hf/llava-1.5-13b-hf` | 26 GB | Best+ | Slow | 32 GB | ✅ |

**Offline Setup:**

```bash
# Download model for offline use
cd backend/app/models
git lfs install
git clone https://huggingface.co/Salesforce/blip-image-captioning-base

# Set in .env
VLM_LOCAL_MODEL_PATH=/app/models/blip-image-captioning-base
VLM_MODEL_NAME=local
```

### EasyOCR Models

Models auto-download on first run to `~/.EasyOCR/model/`. For offline:

```bash
# Pre-download
python -c "import easyocr; easyocr.Reader(['en'], download_enabled=False)"
# Copy ~/.EasyOCR/model/ to /app/models/easyocr/
```

---

## ⚡ Performance Tuning

### Backend Optimization

| Setting | Default | Recommendation |
|---------|---------|----------------|
| Thread pool workers | 4 | Match CPU cores (2-8) |
| Frame size | 500KB | Reduce to 200KB for speed |
| Max dimension | 1920px | 1280px for mobile |
| YOLO model | yolov8n | yolov8s for accuracy |
| VLM model | BLIP-base | BLIP-large for quality |
| OCR LM post-processing | Enabled | Disable for speed |

### Frontend Optimization

```typescript
// Adjust frame throttle in CameraView.tsx
const FRAME_INTERVAL_MS = 66; // ~15fps (reduce for speed)
// Quality 0.7 → 0.5 for smaller frames
```

### GPU Acceleration

```dockerfile
# Dockerfile.backend - Add for CUDA
FROM nvidia/cuda:12.2-runtime-ubuntu22.04
# Install onnxruntime-gpu instead of onnxruntime
pip install onnxruntime-gpu
```

### Benchmarking

```bash
# Backend latency test
cd backend
python -m pytest tests/benchmark.py -v

# Expected latencies (CPU, yolov8n):
# - Detection: 20-40ms
# - OCR: 100-300ms
# - VLM (BLIP): 500-1500ms
# - Total pipeline: 50-100ms (parallel)
```

---

## ♿ Accessibility Testing

### Automated Testing

```bash
# Frontend - axe-core integration
cd frontend
npm install -D @axe-core/react
# Add to test suite

# Backend - API accessibility
# Ensure all endpoints return structured errors
```

### Manual Testing Checklist

- [ ] **NVDA** (Windows): All announcements work
- [ ] **JAWS** (Windows): Forms, live regions, navigation
- [ ] **VoiceOver** (macOS/iOS): Rotor navigation, descriptions
- [ ] **TalkBack** (Android): Touch exploration, gestures
- [ ] **High Contrast Mode**: All UI visible, no color-only info
- [ ] **Keyboard Only**: Full navigation, no traps
- [ ] **Zoom 200%**: No horizontal scroll, text readable
- [ ] **Reduced Motion**: Animations disabled, transitions instant

### Screen Reader Announcements

The app uses ARIA live regions for:
- New detections (polite)
- Emergency alerts (assertive)
- Scene descriptions (polite)
- OCR results (polite)
- Connection status changes (polite)

---

## 🐛 Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `SECRET_KEY` validation error | Missing or weak key in `.env` | Run `openssl rand -hex 32` and set in `.env` |
| WebSocket connection refused | Backend not running / wrong port | Check `docker-compose ps`, verify port 8000 |
| "Invalid image" errors | Frame too large / wrong format | Check camera resolution, reduce quality |
| VLM model not loading | No internet / missing local path | Set `VLM_LOCAL_MODEL_PATH` or ensure HF access |
| Redis connection failed | Redis not running | `docker-compose up redis` or `redis-server` |
| CORS errors in browser | Origin not in allowed list | Add origin to `ALLOWED_ORIGINS` or `TUNNEL_HOST` |
| Low FPS / high latency | CPU inference, no GPU | Enable CUDA, use smaller model, reduce resolution |
| TTS not speaking | No voices installed (Linux) | `sudo apt install espeak-ng` or use browser TTS |
| Frontend build fails | Node version mismatch | Use Node 18+ (`nvm use 18`) |
| Model download fails | Network / disk space | Pre-download models, check space |

### Debug Commands

```bash
# Check backend health
curl http://localhost:8000/health | jq

# View backend logs
docker-compose logs -f backend --tail=100

# Test WebSocket manually
wscat -c ws://localhost:8000/ws/test_client

# Check Redis
docker-compose exec redis redis-cli ping

# Verify model files
ls -la backend/app/models/

# Check GPU availability
nvidia-smi
python -c "import onnxruntime; print(onnxruntime.get_available_providers())"

# Profile backend
cd backend
python -m cProfile -o profile.stats app/main.py
```

### Performance Issues

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| >200ms latency | VLM running synchronously | Check thread pool, enable parallel |
| <10 FPS | Large frames / slow model | Reduce resolution, use yolov8n |
| OCR timeout | Large image / many text regions | Crop regions, disable LM post-processing |
| Memory growth | Model not cached | Check singleton pattern in services |
| WS disconnects | Heartbeat missed | Increase `WS_HEARTBEAT_INTERVAL` |

---

## 🗺 Roadmap

### v1.1 (Next Release)
- [ ] Multi-language TTS (Coqui TTS integration)
- [ ] Custom vocabulary for OCR (domain-specific)
- [ ] Haptic feedback support (mobile vibration API)
- [ ] Improved emergency alert escalation

### v1.2
- [ ] Indoor navigation (ARCore/ARKit integration)
- [ ] Object tracking across frames (DeepSORT)
- [ ] Voice commands for hands-free control
- [ ] Offline map caching

### v2.0
- [ ] Multi-camera support (stereo depth)
- [ ] On-device LLM for scene reasoning (Llama.cpp)
- [ ] Federated learning for model improvement
- [ ] Cross-platform native apps (React Native)

### Community Requests
- [ ] Braille display integration
- [ ] Bone conduction audio support
- [ ] Smart glasses compatibility (Ray-Ban Meta, etc.)
- [ ] Offline map + GPS fusion

---

## ❓ FAQ

### General

**Q: Can this run completely offline?**
A: Yes! Object detection (YOLOv8 ONNX) and OCR (EasyOCR) work fully offline. VLM requires a local model (download BLIP or LLaVA) for offline scene description.

**Q: What hardware is recommended?**
A: Minimum: 4GB RAM, 2 CPU cores. Recommended: 8GB+ RAM, 4+ cores, GPU (NVIDIA with CUDA). For mobile: modern smartphone (iOS 15+ / Android 10+).

**Q: Is this a medical device?**
A: No. This is assistive technology for environmental awareness. It does not replace white canes, guide dogs, or professional O&M training.

### Technical

**Q: Why WebSocket instead of WebRTC?**
A: WebSocket is simpler, works through more proxies/firewalls, and is sufficient for 15fps frame streaming. WebRTC adds complexity for marginal benefit at this frame rate.

**Q: Can I use a different object detection model?**
A: Yes. Implement the `BaseDetector` interface in `onnx_model.py` and update the service. Any ONNX model with COCO classes works.

**Q: How do I add a new language for OCR?**
A: EasyOCR supports 80+ languages. Add language codes to `OCRService.__init__()` and ensure model files are downloaded.

**Q: Why ThreadPoolExecutor instead of async inference?**
A: ONNX Runtime and Transformers are CPU-bound and block the event loop. Thread pool prevents starvation while keeping FastAPI async for I/O.

### Deployment

**Q: Can I run this on a Raspberry Pi?**
A: Yes, with yolov8n.onnx and BLIP-base. Expect 2-5 FPS. Use `onnxruntime` (not GPU) and consider model quantization.

**Q: How do I scale to multiple users?**
A: Run multiple backend replicas behind a load balancer. Use Redis for shared token blacklist. WebSocket sticky sessions required.

**Q: What about GPU sharing in containers?**
A: Use NVIDIA Container Toolkit. Each backend container needs GPU access. For multi-tenant, consider MIG (Multi-Instance GPU).

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 Assistive AI Platform Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- **Ultralytics** for YOLOv8 — state-of-the-art object detection
- **Hugging Face** for Transformers & model hub — democratizing AI
- **JaidedAI** for EasyOCR — excellent multi-language OCR
- **Radix UI** for accessible component primitives
- **Tailwind CSS** for utility-first styling
- **ONNX Runtime** for cross-platform inference
- **All contributors** who make assistive technology possible
- **Beta testers** from the visually impaired community

---

## 📞 Support & Community

- **Issues**: [GitHub Issues](https://github.com/your-org/assistive-ai-platform/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/assistive-ai-platform/discussions)
- **Security**: Report vulnerabilities to security@your-org.com
- **Documentation**: See `/docs` folder or project wiki
- **Discord**: [Community Server](https://discord.gg/your-invite)

---

## 📊 Project Stats

| Metric | Value |
|--------|-------|
| Lines of Code (Backend) | ~8,000 |
| Lines of Code (Frontend) | ~5,000 |
| Test Coverage | >80% |
| Supported Languages (OCR) | 50+ |
| Object Classes (YOLO) | 80 |
| Accessibility Standard | WCAG 2.1 AA |

---

## 🔗 Quick Links

| Resource | Link |
|----------|------|
| Quick Start | [QUICK_START.md](QUICK_START.md) |
| Mobile Guide | [MOBILE_USAGE_GUIDE.md](MOBILE_USAGE_GUIDE.md) |
| Network Access | [LOCAL_NETWORK_ACCESS_GUIDE.md](LOCAL_NETWORK_ACCESS_GUIDE.md) |
| Frontend Testing | [FRONTEND_TESTING_GUIDE.md](FRONTEND_TESTING_GUIDE.md) |
| Backend README | [backend/README.md](backend/README.md) |
| Frontend README | [frontend/README.md](frontend/README.md) |
| API Docs (Local) | http://localhost:8000/docs |
| Health Check (Local) | http://localhost:8000/health |

---

> **Built with ❤️ for visual independence**
>
> *If this project helps you or someone you know, please consider contributing or sharing.*
>
> **Star ⭐ this repo if you find it useful!**