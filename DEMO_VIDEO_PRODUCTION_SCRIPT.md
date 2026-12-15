# Assistive AI Platform — Demo Video Production Script

**Project:** Real-time Computer Vision & Multimodal AI for Visually Impaired Users  
**Video Duration:** 2:30–3:00 minutes  
**Format:** Screen recording + voiceover (MP4, 1080p/30fps)  
**Recording Tool:** OBS Studio / Windows Game Bar (Win+G) / Phone on tripod  
**Target:** Backup for live presentation + standalone demo video  

---

## 🎬 Production Overview

| Scene | Duration | Content | Recording Method |
|-------|----------|---------|------------------|
| 1 | 0:00–0:12 | Landing Page | Screen record |
| 2 | 0:12–0:45 | Object Detection (YOLOv8) | Screen record + physical demo |
| 3 | 0:45–1:30 | OCR Text Recognition | Screen record + physical demo |
| 4 | 1:30–2:15 | Scene Description (BLIP/LLaVA) | Screen record + physical demo |
| 5 | 2:15–2:45 | Emergency Alerts | Screen record + physical demo |
| 6 | 2:45–3:00 | Accessibility & Closing | Screen record |

**Total: ~3 minutes**

---

## 🎤 Complete Voiceover Script (Read While Recording)

> **Tips:** Speak slightly slower than normal. Pause 1–2 seconds between sentences. Record voiceover separately if needed, then sync in editing.

---

### SCENE 1: Landing Page (0:00–0:12)

**Visual:** Browser at `http://localhost:3000` — clean landing page with "Assistive AI Platform" heading, tagline, "Start Application" button.

**Voiceover:**
> "This is the Assistive AI Platform — a real-time visual assistant for blind and visually impaired users. Clean landing page, high contrast, fully screen-reader accessible. One button to start."

**Action:**
1. Hover over "Start Application" button (1 sec)
2. Click "Start Application"
3. Allow camera permission in browser prompt
4. Wait for camera feed to appear + TTS says "Application started"

---

### SCENE 2: Object Detection — YOLOv8 (0:12–0:45)

**Visual:** Main app view — camera feed on left, detection panels on right (Object Detection, Scene Description, OCR, Stats Bar).

**Voiceover:**
> "The app uses YOLOv8n in ONNX format — 80 object classes, running locally on CPU at about 30 milliseconds per frame. Yellow bounding boxes show detected objects with labels, confidence scores, and estimated distance."

**Action:**
1. Hold up **coffee mug** in front of camera — hold steady for 3 seconds
2. Slowly move mug **closer** to camera (watch distance update) — 2 seconds
3. Slowly move mug **farther** away — 2 seconds
4. Place mug down, pick up **phone** — show detection switches
5. Hold up **multiple objects** (mug + phone + book) simultaneously — 3 seconds

**Voiceover (continue):**
> "Distance estimation comes from bounding box geometry — updates in real time as objects move. Direction — left, center, right — helps with spatial awareness. We're getting 18 to 20 FPS end-to-end on CPU."

**Action:**
1. Point to Stats Bar showing FPS/latency
2. Tab to "Announce Objects" button (or press `O` key) — let TTS speak detections

---

### SCENE 3: OCR — Text Recognition (0:45–1:30)

**Visual:** Same app view. OCR panel visible on right.

**Voiceover:**
> "EasyOCR handles text recognition with an MLM post-processor that fixes common confusions like zero vs O, one vs I, five vs S. It supports 80-plus languages automatically."

**Action:**
1. Hold up **phone/book with clear text** (e.g., a book cover, printed document) — hold steady for 4 seconds
2. Wait for text to appear in OCR panel — TTS reads it automatically
3. Click **"Read Text"** button in OCR panel — TTS repeats
4. Hold up **printed sign** (e.g., "EXIT" or "CAUTION" or "STOP") — 3 seconds
5. Show text detection on sign

**Voiceover (continue):**
> "Detected text appears in the panel and is spoken aloud automatically. Manual trigger lets users read specific text on demand. Works on signs, labels, documents, currency — real-world text, not just clean scans."

**Action:**
1. Slightly tilt/rotate the sign — show robustness
2. Point to OCR panel showing detected text

---

### SCENE 4: Scene Description — BLIP/LLaVA (1:30–2:15)

**Visual:** App view. Scene Description panel visible.

**Voiceover:**
> "BLIP generates natural language scene descriptions every few seconds, running completely locally — no API keys, no cloud. On-demand descriptions via the Describe button."

**Action:**
1. Wait for **auto-description** to appear (3–5 seconds) — TTS speaks it
2. Click **"Describe Scene"** button (or press `D` key) — trigger on-demand
3. Wait for new description
4. Point to **VLM Source badge** showing "BLIP" or "LLaVA"

**Voiceover (continue):**
> "The VLM source badge shows which model ran — BLIP for speed, LLaVA for detail — with automatic fallback. Typical latency 200 to 500 milliseconds. The description updates as the scene changes."

**Action:**
1. Change scene slightly (move objects, change camera angle)
2. Wait for auto-update or click Describe again
3. Show new description

---

### SCENE 5: Emergency Alerts — Safety Feature (2:15–2:45)

**Visual:** App view. Emergency alert banner area (top of camera feed).

**Voiceover:**
> "Safety-critical feature: approach-rate detection tracks distance change over frames. Emergency alerts bypass the normal pipeline for sub-50-millisecond latency."

**Action:**
1. Position hand **far from camera** (1+ meter)
2. Move hand **quickly toward camera** — fast, deliberate motion
3. **Red emergency banner** appears + urgent TTS warning
4. Hold hand close — show alert persists
5. Move hand away — alert clears

**Voiceover (continue):**
> "Directional audio in left or right ear indicates hazard direction. Vehicle, stair, drop-off, and person classes trigger immediate warnings. Works 100 percent offline — no cloud, no delay."

**Action:**
1. Point to directional indicator (left/center/right)
2. Show Stats Bar — emergency latency ~45ms

---

### SCENE 6: Accessibility & Closing (2:45–3:00)

**Visual:** Full app view with all panels active.

**Voiceover:**
> "Built for accessibility from day one: keyboard navigation, high contrast mode, reduced motion support, ARIA live regions for screen readers. Tested with NVDA, JAWS, and VoiceOver."

**Action:**
1. Press **Tab** repeatedly — show focus moving through UI
2. Press **H** key — toggle **High Contrast mode** (show theme change)
3. Press **H** again — toggle back
4. Press **Esc** — stop any ongoing speech
5. Show **Stats Bar** — 18 FPS, ~180ms latency

**Voiceover (continue):**
> "Real-time stats: 18 FPS, 180 milliseconds latency, all local. Four AI models — object detection, scene description, OCR, TTS — running in parallel via thread pool."

**Action:**
1. Show final screen with all panels active, camera feed live
2. Slowly pull back to show full browser window

**Voiceover (closing):**
> "The Assistive AI Platform: privacy-first, offline-capable, actually accessible. Runs on the smartphone you already own."

**Action:**
1. Hold final frame for 2 seconds
2. Fade to black

---

## 🎥 Recording Checklist

### Before Recording
- [ ] Run full demo once to verify everything works
- [ ] Clean desktop (hide personal files, close extra tabs)
- [ ] Set browser to full screen (F11)
- [ ] Test microphone audio (record 10 sec test)
- [ ] Have demo objects ready on desk:
  - [ ] Coffee mug / cup
  - [ ] Phone or book with text
  - [ ] Printed sign ("EXIT", "STOP", "CAUTION")
  - [ ] Your hand (for emergency alert)
- [ ] Close unnecessary apps (reduce background noise/CPU)
- [ ] Disable notifications (Focus Assist / Do Not Disturb)

### Recording Settings
| Setting | Value |
|---------|-------|
| Resolution | 1920×1080 (or 1280×720) |
| Frame Rate | 30 FPS |
| Audio | System audio + Microphone |
| Format | MP4 (H.264) |
| Bitrate | 8–12 Mbps (1080p) |

### During Recording
- [ ] Move camera/smoothly (not jerky)
- [ ] Hold objects steady for 2–3 seconds each
- [ ] Speak clearly, slightly slower than normal
- [ ] Show each feature for 3–5 seconds
- [ ] Keep mouse movements deliberate and visible
- [ ] If mistake: pause → fix → resume (edit out later)
- [ ] Don't narrate obvious actions ("I'm clicking...")
- [ ] Don't show errors or loading states

---

## 📱 Alternative: Phone Recording (Easiest, No OBS)

If screen recording software is problematic:

1. **Prop phone** on stand/tripod pointing at monitor (landscape)
2. **Ensure no glare/reflections** — angle screen slightly
3. **Record in landscape** (16:9)
4. **Speak directly into phone mic** (or use wired lav mic)
5. **Edit on phone** (iMovie, CapCut, InShot, etc.)
6. **Export 1080p MP4**

---

## ✂️ Post-Production (5–10 min Edit)

### Quick Edit Checklist
- [ ] Trim start/end dead air
- [ ] Add 2-second fade in / fade out
- [ ] Boost audio if quiet (normalize to -3dB)
- [ ] Add captions/subtitles (accessibility!)
- [ ] Blur any personal info (bookmarks, URLs, etc.)
- [ ] Export as MP4 (H.264, 1080p, 30fps)

### Optional Enhancements
- [ ] Add text overlays for key stats (FPS, latency, model names)
- [ ] Zoom-in on key UI moments (detection boxes, OCR text)
- [ ] Add subtle background music (very low, royalty-free)
- [ ] Picture-in-picture: webcam corner (optional)

### File Naming
```
demo_backup_YYYYMMDD_v1.mp4
```
Example: `demo_backup_20261215_v1.mp4`

---

## ✅ Test Playback (Before Presentation)

- [ ] Plays on presentation computer (test the exact machine)
- [ ] Audio audible in room (test with room speakers)
- [ ] No watermarks / timecodes
- [ ] Correct aspect ratio (16:9, not stretched)
- [ ] File size reasonable (<200MB for 3 min)
- [ ] Backup copy on USB + cloud

---

## 📋 Embed in Presentation

### PowerPoint / Google Slides
1. Insert → Video → This Device → Select `demo_backup_*.mp4`
2. Set: **Play Automatically** (or On Click)
3. Check: **Hide While Not Playing**
4. Test in **Presentation Mode** (not edit mode)

### Backup Slide Structure
```
Slide: "Live Demo"
  ↓ (if fails)
Slide: "Demo Video" → Auto-plays video
  ↓ (after video ends)
Slide: "Technical Architecture" (continue presentation)
```

---

## 🎯 Gemini Prompt for Video Generation (If Using AI Video)

If you want to generate supplemental B-roll or animations with Gemini/Veo:

> **Prompt for B-roll clips:**
> "Clean, professional screen recording style footage of a web application for visually impaired users. Show: 1) Camera feed with yellow YOLOv8 bounding boxes on objects (cup, phone, book) with distance labels like '1.2m center', 2) OCR panel detecting text 'EXIT' on a sign with confidence score, 3) Scene description panel showing 'A person sitting at a desk with a coffee mug and laptop', 4) Red emergency alert banner 'Warning: person at 0.5 meters center' with directional audio indicator, 5) High contrast mode toggle changing UI theme, 6) Stats bar showing '18 FPS, 180ms latency'. Minimal, accessible UI design. 16:9, 1080p, smooth 30fps."

> **Prompt for diagram animation:**
> "Technical architecture diagram animation: Frontend (Next.js) ↔ WebSocket ↔ Backend (FastAPI) → ThreadPool (4 workers) → YOLOv8, BLIP, EasyOCR, TTS running in parallel. Clean motion graphics, labeled arrows, 16:9."

---

## 📝 Quick Reference Card (Print for Recording Day)

```
┌─────────────────────────────────────────────┐
│         DEMO VIDEO RECORDING DAY            │
├─────────────────────────────────────────────┤
│ ☐ App running smooth (test 10 min before)  │
│ ☐ Objects on desk: ☕ 📱 📄 ✋              │
│ ☐ Mic tested & audio levels set            │
│ ☐ OBS / Game Bar / Phone ready             │
│ ☐ Desktop clean, browser fullscreen (F11)  │
│ ☐ Notifications OFF (Focus Assist)         │
│ ☐ Water + notes nearby                     │
│ ☐ 10 min buffer before presentation        │
│ ☐ Video copied to USB + tested on machine  │
└─────────────────────────────────────────────┘

SCENE ORDER:
1. Landing → Start App (12s)
2. YOLO: mug → phone → multi (33s)
3. OCR: book → sign → Read Text (45s)
4. BLIP: auto → manual → badge (45s)
5. Emergency: hand fast → alert (30s)
6. Accessibility: Tab → H → Stats (15s)
TOTAL: ~3 min

HOTKEYS: D=Describe, O=Objects, R=Read, H=Contrast, Esc=Stop
```

---

## 🔗 Related Files

- `DEMO_VIDEO_SCRIPT.md` — Original script (reference)
- `DEMO_GUIDE.md` — Live demo guide
- `DEMO_QUICK_REF.md` — Quick reference card
- `PRESENTATION_SCHEDULE_FOR_TEACHER.md` — Full presentation plan

---

*Record this the day before presentation. Sleep on it. You'll be glad you have it.* 🎬