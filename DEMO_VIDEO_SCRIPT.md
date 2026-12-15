# Pre-Recorded Demo Video Script

**Purpose:** Backup if live demo fails during presentation  
**Duration:** 2-3 minutes  
**Format:** Screen recording with voiceover  
**Record with:** OBS Studio, Windows Game Bar (Win+G), or phone camera on screen

---

## 🎥 Recording Checklist

### Before Recording
- [ ] Run full demo once to verify everything works
- [ ] Clean desktop (hide personal files, close extra tabs)
- [ ] Set browser to full screen (F11)
- [ ] Test microphone audio
- [ ] Have demo objects ready: mug, phone/book, printed sign

### Recording Settings
- **Resolution:** 1920x1080 (or 1280x720)
- **Frame rate:** 30 FPS
- **Audio:** System audio + microphone
- **Format:** MP4 (H.264)

---

## 📝 Voiceover Script (Read While Recording)

### 0:00-0:15 — Landing Page
> "This is the Assistive AI Platform — a real-time visual assistant for blind and visually impaired users. Clean landing page, high contrast, fully screen-reader accessible. One button to start."

**Action:** Click "Start Application" → Allow camera

### 0:15-0:45 — Object Detection
> "The app uses YOLOv8n in ONNX format — 80 object classes, running locally on CPU at ~30ms per frame. Yellow bounding boxes show detected objects with labels, confidence scores, and estimated distance."

**Action:** Show coffee mug → Move closer/farther → Show multiple objects

> "Distance estimation comes from bounding box geometry. Direction — left, center, right — helps with spatial awareness. We're getting 18-20 FPS end-to-end."

### 0:45-1:30 — OCR Text Recognition
> "EasyOCR handles text recognition with an MLM post-processor that fixes common confusions like zero vs O, one vs I. It supports 80+ languages automatically."

**Action:** Hold up phone/book with text → Wait for detection → Click "Read Text"

> "Detected text appears in the panel and is spoken aloud automatically. Manual trigger lets users read specific text on demand."

### 1:30-2:15 — Scene Description
> "BLIP generates natural language scene descriptions every few seconds, running completely locally — no API keys, no cloud. On-demand descriptions via the Describe button."

**Action:** Wait for auto description OR click "Describe Scene"

> "The VLM source badge shows which model ran — BLIP for speed, LLaVA for detail — with automatic fallback. Typical latency 200-500ms."

### 2:15-2:45 — Emergency Alerts
> "Safety-critical feature: approach-rate detection tracks distance change over frames. Emergency alerts bypass the normal pipeline for sub-50ms latency."

**Action:** Move hand quickly toward camera → Show red alert + audio

> "Directional audio in left/right ear indicates hazard direction. Vehicle, stair, drop-off, and person classes trigger immediate warnings. Works 100% offline."

### 2:45-3:15 — Accessibility & Performance
> "Built for accessibility from day one: keyboard navigation, high contrast mode, reduced motion support, ARIA live regions for screen readers. Tested with NVDA, JAWS, VoiceOver."

**Action:** Tab through UI → Toggle high contrast → Show stats bar

> "Real-time stats: 18 FPS, ~180ms latency, all local. Four AI models — object detection, scene description, OCR, TTS — running in parallel via thread pool."

### 3:15-3:30 — Closing
> "The Assistive AI Platform: privacy-first, offline-capable, actually accessible. Runs on the smartphone you already own."

**Action:** Show final screen with all panels active

---

## 🎬 Recording Tips

### Do's
- Move camera smoothly (not jerky)
- Hold objects steady for 2-3 seconds
- Speak clearly, slightly slower than normal
- Show each feature for 3-5 seconds
- Keep mouse movements deliberate

### Don'ts
- Don't rush — 3 minutes is plenty
- Don't narrate what's obvious ("I'm clicking...")
- Don't show errors or loading states
- Don't switch tabs/windows

### If Something Goes Wrong
- Pause recording → Fix → Resume (edit out later)
- Or: Record in segments, stitch together
- Keep raw footage for re-recording

---

## 📱 Alternative: Phone Recording (Easiest)

If screen recording is problematic:
1. Prop phone on stand/tripod pointing at monitor
2. Record in landscape
3. Ensure no glare/reflections
4. Speak directly into phone mic
5. Edit in phone (iMovie, CapCut, etc.)

---

## 🔧 Post-Recording

### Quick Edit (5 min)
- Trim start/end dead air
- Add 2-sec fade in/out
- Boost audio if quiet
- Export as MP4

### File Naming
```
demo_backup_YYYYMMDD.mp4
```
Example: `demo_backup_20261215.mp4`

### Test Playback
- [ ] Plays on presentation computer
- [ ] Audio audible in room
- [ ] No watermarks/timecodes
- [ ] Correct aspect ratio

---

## 🎯 Embed in Presentation

### PowerPoint / Google Slides
1. Insert → Video → This Device
2. Set: **Play Automatically** or **On Click**
3. Check: **Hide While Not Playing**
4. Test in presentation mode

### Backup Plan Slide
```
Slide: "Live Demo"
  ↓ (if fails)
Slide: "Demo Video" → Auto-plays video
  ↓ (after video)
Slide: "Technical Architecture" (continue presentation)
```

---

## 📋 Recording Day Checklist

- [ ] Application running smoothly (test 10 min before)
- [ ] Demo objects on desk
- [ ] Microphone tested
- [ ] Screen recorder ready (OBS / Game Bar / phone)
- [ ] Desktop clean
- [ ] Browser full screen (F11)
- [ ] 10 min buffer time before presentation
- [ ] Video file copied to presentation USB/laptop
- [ ] Video tested on presentation machine

---

*Record this the day before presentation. Sleep on it. You'll be glad you have it.* 🎬