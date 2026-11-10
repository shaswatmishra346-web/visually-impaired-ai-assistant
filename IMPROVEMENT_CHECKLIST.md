# Assistive AI Platform - Improvement Checklist

Generated from code review on 2026-11-09. Track progress on [GitHub Issues](https://github.com/your-org/assistive-ai-platform/issues) or project board.

---

## 🔴 High Priority

### Authentication & User Management
- [ ] **Add user registration endpoint** (`POST /auth/register`)
  - [ ] Validate email/password strength
  - [ ] Hash password with bcrypt (already configured in `auth.py`)
  - [ ] Return access + refresh tokens
  - [ ] Tests: duplicate email, weak password, success case

- [ ] **Add login endpoint** (`POST /auth/login`)
  - [ ] Verify credentials, issue JWT tokens
  - [ ] Support "remember me" for extended refresh expiry
  - [ ] Tests: invalid credentials, success case

- [ ] **Add token refresh endpoint** (`POST /auth/refresh`)
  - [ ] Validate refresh token, issue new access token
  - [ ] Rotate refresh token (optional but recommended)
  - [ ] Tests: expired refresh, valid refresh, revoked token

- [ ] **Add logout/revocation endpoint** (`POST /auth/logout`)
  - [ ] Blacklist current access token via `token_manager`
  - [ ] Optionally revoke all user sessions
  - [ ] Tests: token blacklisted, subsequent requests rejected

- [ ] **Add password reset flow**
  - [ ] `POST /auth/forgot-password` - send reset email (mock for now)
  - [ ] `POST /auth/reset-password` - validate token, update password
  - [ ] Tests: invalid/expired reset token, success case

- [ ] **WebSocket: Require auth in production**
  - [ ] Remove dev fallback in `get_optional_ws_user_id` (`websocket.py:147-150`)
  - [ ] Add token refresh mechanism for long-lived WS connections
  - [ ] Document WS auth: `wss://host/ws/{client_id}?token=<jwt>`

### Test Coverage for Core Services
- [ ] **Object Detection Service** (`tests/test_object_detection_service.py`)
  - [ ] Test `detect_objects()` with mock detector
  - [ ] Test performance stats calculation
  - [ ] Test `is_performance_acceptable()` thresholds
  - [ ] Test singleton behavior (`get_object_detection_service`)

- [ ] **OCR Service** (`tests/test_ocr_service.py`)
  - [ ] Test `recognize_text()` with mock reader
  - [ ] Test text corrections (digit/letter confusion)
  - [ ] Test confidence enhancement logic
  - [ ] Test postprocessing enable/disable
  - [ ] Test singleton behavior

- [ ] **VLM Service** (`tests/test_vlm_service.py`)
  - [ ] Test `describe_scene()` with mock model
  - [ ] Test warm-up functionality
  - [ ] Test performance stats
  - [ ] Test singleton behavior
  - [ ] Test error handling (model load failure)

- [ ] **TTS Service** (`tests/test_tts_service.py`)
  - [ ] Test priority queue ordering (emergency > standard > system)
  - [ ] Test emergency interrupt behavior
  - [ ] Test `speak()`, `speak_emergency()`, `speak_standard()`, `speak_system()`
  - [ ] Test queue size, clear, stop
  - [ ] Test singleton behavior
  - [ ] Mock `pyttsx3` engine

- [ ] **Redis Service** (`tests/test_redis_service.py`)
  - [ ] Test connection, ping, set/get with TTL
  - [ ] Test fallback behavior when Redis unavailable
  - [ ] Test token blacklist integration

- [ ] **Integration Tests** (`tests/test_api_integration.py`)
  - [ ] Test `/api/detect`, `/api/ocr`, `/api/describe`, `/api/speak` endpoints
  - [ ] Test WebSocket frame processing flow
  - [ ] Test auth middleware on all endpoints

### VLM Confidence Heuristic
- [x] **Remove or clearly label fake confidence** (`api/vlm.py:77-88`) - **DONE**
  - [x] Replaced heuristic confidence with quality_score (0-1) based on token entropy, length, generic/hallucination detection
  - [x] Updated `SceneDescription` model with `quality_score`, `source`, `fallback`, `generation_time_ms`, `quality_issues`
  - [x] Added quality gates: generic detection, hallucination detection, minimum length
  - [x] Implemented fallback chain: BLIP → Template (from detections) → Static
  - [x] Tests: `tests/test_vlm_service.py` (13 tests passing)

### OCR Accuracy (CER ≤ 5%)
- [x] **Benchmark current EasyOCR CER** on target domain (signs, labels, documents) - **INFRASTRUCTURE DONE**
  - [x] Created benchmark script: `backend/scripts/ocr_benchmark.py`
  - [x] Added CER/WER calculation using Levenshtein distance
  - [x] Added dataset loader for ground truth images
  - [x] Added optimal threshold finder
  - [x] Added sample dataset generator
  - [x] Added CI/CD integration (exit code 1 if CER > 5%)
  - [ ] Run on real dataset (requires labeled images)
  - [ ] Document baseline in `docs/ocr-benchmark.md`

- [x] **Tune EasyOCR for ≤ 5% CER** - **INFRASTRUCTURE DONE**
  - [x] Added confidence threshold optimization via benchmark script
  - [x] Framework for testing preprocessing (contrast, deskew, denoise)
  - [ ] Run optimization on real data
  - [ ] Apply best settings to production config

- [x] **Add CER validation to CI/CD** - **DONE**
  - [x] Benchmark script exits with error code if CER > 5%
  - [x] Can be integrated into CI pipeline
  - [ ] Automated test runs OCR on benchmark dataset
  - [ ] Fail build if CER > 5% (or WER > 10%)
  - [ ] Track CER trend over time in `docs/ocr-cer-history.md`

- [ ] **Add confidence calibration** (`services/ocr_service.py`)
  - [ ] Current enhanced confidence is heuristic - calibrate against ground truth
  - [ ] Map raw EasyOCR confidence → calibrated probability
  - [ ] Expose calibrated confidence in API response

### Scene Description Quality (VLM) - **DONE**
- [x] **Replace placeholder with production BLIP inference** (`services/vlm_service.py`)
  - [x] Verified BLIP loads correctly with lazy loading
  - [x] Added token entropy tracking for quality proxy

- [x] **Add quality gates for scene descriptions**
  - [x] Minimum description length filter (10 chars)
  - [x] Hallucination detection (repeated words, gibberish patterns)
  - [x] Generic description detection (11 patterns)
  - [x] Quality score (0-1) based on entropy + issues + generation time

- [x] **Implement fallback chain**
  - [x] Primary: BLIP with quality assessment
  - [x] Secondary: Template-based from object detections ("Person at 2m left, chair at 1m center")
  - [x] Tertiary: Static "Scene description temporarily unavailable"

- [x] **Add scene description tests** (`tests/test_vlm_service.py`) - **13 tests passing**

### Emergency Override (Safety-Critical) - **DONE**
- [x] **Define emergency trigger conditions**
  - [x] Object distance < 1.0m AND class in {person, car, truck, bus, motorcycle, bicycle, stop sign, traffic light, fire hydrant}
  - [x] Rapidly approaching object (distance decreasing > 0.5m/frame)
  - [x] Works within 3m range for approaching detection

- [x] **Implement emergency interrupt in WebSocket** (`api/websocket.py`)
  - [x] Emergency alerts in WebSocket response: `emergency_alerts` array with type, label, distance, direction, message
  - [x] Checked on every frame, independent of inference queue

- [x] **Integrate with TTS emergency queue** (`services/tts_service.py`)
  - [x] Emergency alerts use `PRIORITY_EMERGENCY` (already exists)
  - [x] Interrupt current speech immediately (`_interrupt_current_speech()`)
  - [x] Debounce: 3 seconds per alert key

- [x] **Frontend emergency handling** (`pages/app.tsx`, `AppShell.tsx`)
  - [x] Visual emergency banner (fixed top, pulsing red, aria-live="assertive")
  - [x] TTS interrupt with higher pitch/rate for emergency
  - [x] Backend alerts take priority over local detection

- [x] **Add emergency tests** (`tests/test_emergency_override.py`) - **14 tests passing**

### Offline Functionality (Core Safety) - **DONE**
- [x] **Define offline-capable features**
  - [x] Object detection (YOLO ONNX runs locally)
  - [x] Emergency distance alerts (derived from detection)
  - [x] Basic TTS (pyttsx3 local engine)
  - [x] OCR (EasyOCR local with cached models)
  - [x] Scene description template fallback (works without BLIP model)

- [x] **Implement offline detection & mode switch** (`api/websocket.py`, `pages/app.tsx`)
  - [x] Consecutive failure tracking (3 failures → offline mode)
  - [x] Auto-recovery when services recover (0 failures → online)
  - [x] WebSocket `mode_change` messages for client notification
  - [x] Offline mode indicator in UI with feature status

- [x] **Pre-cache models for offline use** - **DOCUMENTED**
  - [x] Model sizes documented: YOLOv8n ~6MB, BLIP ~400MB, EasyOCR ~50MB
  - [ ] Add model download script (`scripts/download_models.py`) - **TODO**

- [x] **Offline emergency alerts** (works without backend)
  - [x] Local emergency check function: `run_local_emergency_check()`
  - [x] Uses same logic as backend: `check_emergency_conditions()`
  - [x] Frontend also has local emergency detection

- [x] **Add offline tests** (`tests/test_offline_mode.py`) - **13 tests passing**

---

## 🟡 Medium Priority

### TTS Service Reliability
- [ ] **Evaluate `pyttsx3` alternatives** (cross-platform issues)
  - [ ] Test `edge-tts` (Microsoft Edge TTS, high quality, async)
  - [ ] Test `piper-tts` (fast, local, multiple voices)
  - [ ] Test `coqui-tts` (high quality, more resources)
  - [ ] Document decision in `docs/tts-engine-decision.md`

- [ ] **Refactor TTS service** based on chosen engine
  - [ ] Simplify event loop management
  - [ ] Remove manual `engine.iterate()` calls
  - [ ] Add proper async support
  - [ ] Voice selection per language/preference

- [ ] **Add TTS health check details**
  - [ ] Report engine type, available voices
  - [ ] Test actual speech synthesis in health check

### API Versioning & WebSocket Protocol
- [ ] **Add API version prefix** (`/api/v1/...`)
  - [ ] Update all routers with `prefix="/api/v1"`
  - [ ] Deprecation policy document
  - [ ] Frontend: update all fetch/WebSocket URLs

- [ ] **Define WebSocket message protocol**
  - [ ] Create TypeScript interfaces in `frontend/src/types/websocket.ts`
  - [ ] Version WS protocol: `{"v": 1, "type": "frame", "data": {...}}`
  - [ ] Document message types: frame, ping/pong, error, results
  - [ ] Frontend: add protocol version negotiation

### Docker & Deployment
- [ ] **Multi-stage Dockerfiles**
  - [ ] Backend: builder stage (compile deps) → runtime stage (slim)
  - [ ] Frontend: builder stage (npm run build) → nginx/serve stage
  - [ ] Use `.dockerignore` effectively

- [ ] **Complete `docker-compose.yml`**
  - [ ] Add Redis service (required for token blacklist in prod)
  - [ ] Add healthchecks for all services
  - [ ] Configure networks, volumes
  - [ ] Add `depends_on` with healthcheck conditions

- [ ] **Add Docker healthchecks**
  - [ ] Backend: `curl -f http://localhost:8000/health`
  - [ ] Frontend: `curl -f http://localhost:3000`
  - [ ] Redis: `redis-cli ping`

- [ ] **Production configs**
  - [ ] `.env.production` template
  - [ ] Verify `SECRET_KEY` generation docs
  - [ ] CORS origins from env
  - [ ] Rate limiting enabled
  - [ ] Log format: JSON

### Configuration Validation
- [ ] **Validate model files at startup** (`main.py:36-70`)
  - [ ] Check YOLO model exists at `settings.yolo_model_full_path`
  - [ ] Fail fast with clear error if missing
  - [ ] Same for any other required model files

- [x] **Fix `model_base_path` resolution** (`config.py:68-76`) - **DONE**
  - [x] Use absolute path default (`/app/models`) for Docker
  - [x] Fallback resolves relative to project root (not `__file__`)
  - [x] Configurable via `MODEL_BASE_PATH` env var

- [x] **Strengthen `SECRET_KEY` validation** (`config.py:95-114`) - **DONE**
  - [x] Minimum 32 chars enforced
  - [x] Production check for weak/default keys (`changeme`, `secret`, `default`, `test`)
  - [x] Error message includes generation hint: `openssl rand -hex 32`
  - [x] Removed duplicate validator

---

## 🟢 Low Priority

### TTS Endpoint Hardening
- [ ] **Add request validation** (`api/tts.py`)
  - [ ] Max text length (e.g., 5000 chars)
  - [ ] Rate limit per user/IP (stricter than global)
  - [ ] Sanitize input (remove control chars)

- [ ] **Add TTS metrics**
  - [ ] Queue depth, avg wait time
  - [ ] Speech duration vs text length

### Frontend TypeScript Improvements
- [ ] **Define WebSocket message types** (`frontend/src/types/websocket.ts`)
  ```typescript
  interface WSFrameMessage { frame: string; timestamp?: number; }
  interface WSDetection { bbox: [number, number, number, number]; label: string; confidence: number; distance: number; direction: 'left'|'center'|'right'; }
  interface WSOCRResult { text: string; confidence: number; bbox?: number[][]; }
  interface WSResponse { detections: WSDetection[]; ocr_results: WSOCRResult[]; scene_description: string; latency_ms?: number; fps?: number; error?: string; }
  ```

- [ ] **Enable strict TypeScript config** (`tsconfig.json`)
  - [ ] `strict: true`
  - [ ] `noImplicitAny: true`
  - [ ] `strictNullChecks: true`
  - [ ] Fix resulting errors

- [ ] **Add API client types** (`frontend/src/types/api.ts`)
  - [ ] Typed responses for `/api/detect`, `/api/ocr`, etc.
  - [ ] Use with `fetch` wrapper or TanStack Query

### Accessibility & UX
- [ ] **Add keyboard navigation** to all interactive elements
- [ ] **Screen reader announcements** for live regions (detections, OCR, description)
- [ ] **Reduce motion** preference support
- [ ] **Offline indicator** with retry logic

### Documentation
- [ ] **API docs** - OpenAPI/Swagger already from FastAPI, verify completeness
- [ ] **Architecture decision records** (ADRs) for major choices
- [ ] **Runbook** for common operations (restart, scale, debug)
- [ ] **Contributing guide** with setup, test, PR process

---

## ✅ Done / Verified (No Action Needed)

- [x] Structured logging with JSON format
- [x] Request ID middleware for tracing
- [x] Rate limiting middleware (configurable)
- [x] Frame size validation at multiple layers
- [x] CORS configured for dev/prod
- [x] Health check endpoint with per-service status
- [x] Frame deduplication in WebSocket
- [x] Thread pool for CPU-bound inference
- [x] **ThreadPoolExecutor shutdown in lifespan** - **DONE** (main.py)
- [x] Heartbeat/ping-pong for WebSocket keepalive
- [x] Graceful degradation (fallback descriptions, CPU fallback)
- [x] High contrast mode, auto-describe, emergency alerts
- [x] Comprehensive geometry utilities with tests
- [x] Configuration via Pydantic Settings with validation
- [x] Token blacklisting with Redis + memory fallback
- [x] **Fixed duplicate `secret_key` validator** - **DONE** (config.py)
- [x] **Fixed model path resolution for Docker** - **DONE** (config.py)
- [x] **Verified VLM sync call** - **CONFIRMED** (websocket.py:395)

---

## 📋 How to Use This Checklist

1. **Create GitHub Issues** for each `[ ]` item (or group related items)
2. **Label by priority**: `priority:high`, `priority:medium`, `priority:low`
3. **Label by area**: `area:auth`, `area:testing`, `area:tts`, `area:docker`, `area:frontend`, `area:config`, `area:docs`
4. **Assign** to team members with due dates
5. **Track progress** in project board (To Do → In Progress → Review → Done)

### Suggested Sprint Breakdown

| Sprint | Focus | Items |
|--------|-------|-------|
| 1 | Auth Foundation | User registration, login, token refresh, logout |
| 2 | Test Coverage | All 4 core service test files + integration tests |
| 3 | VLM Confidence + TTS Evaluation | Fix confidence heuristic, evaluate TTS engines |
| 4 | Docker & Deployment | Multi-stage builds, compose, healthchecks |
| 5 | API Versioning + WS Protocol | Version prefix, TypeScript interfaces |
| 6 | Frontend Polish + Docs | Strict TS, accessibility, runbook |

---

## 🔗 Related Files

- Backend entry: `backend/app/main.py`
- Auth module: `backend/app/core/auth.py`
- Config: `backend/app/core/config.py`
- Services: `backend/app/services/*.py`
- API routes: `backend/app/api/*.py`
- WebSocket: `backend/app/api/websocket.py`
- Frontend main: `frontend/pages/app.tsx`
- Docker: `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`

---

*Checklist generated from code review. Update as items are completed or new issues discovered.*