# Demo Quick Reference Card
**Print this (half-page) and keep during presentation**

---

## 🚀 STARTUP
```
Double-click: start_all.bat
→ Wait for "Application startup complete" (backend)
→ Wait for "ready - started server" (frontend)
→ Open: http://localhost:3000
→ Click "Start Application"
→ Allow camera + audio
```

---

## ⌨️ HOTKEYS (Memorize!)
| Key | Action |
|-----|--------|
| **D** | Describe Scene |
| **O** | Announce Objects |
| **R** | Read Text |
| **A** | Toggle Auto-Describe |
| **H** | Toggle High Contrast |
| **Esc** | Stop Speech / Close |

---

## 🎯 DEMO FLOW (5 min)

| Time | Feature | Object | Key Point |
|------|---------|--------|-----------|
| 0:30 | **Object Detection** | ☕ Mug | "YOLOv8n ONNX, 30ms, 80 classes" |
| 1:30 | **OCR** | 📱 Phone/Book | "EasyOCR + MLM fixes 0/O, 1/l" |
| 3:00 | **Scene Description** | (auto) | "BLIP local, 200-500ms, no cloud" |
| 4:30 | **Emergency Alert** | ✋ Hand → camera | "<45ms, directional audio, offline" |
| 5:30 | **Accessibility** | Tab / H key | "WCAG AA, screen reader tested" |

---

## 📊 STATS TO MENTION
- **FPS:** 18-22 (CPU)
- **Latency:** ~180ms P95
- **Emergency:** <45ms
- **OCR Accuracy:** 94%
- **Offline:** 100% core features

---

## 💬 SOUNDBITES
| Topic | One-Liner |
|-------|-----------|
| Privacy | "Camera never leaves device" |
| Speed | "Parallel inference = 500ms not 600ms" |
| Cost | "Runs on phone you already own" |
| Safety | "Emergency bypasses normal pipeline" |
| Accessibility | "Built with, not bolted on" |

---

## 🚨 IF THINGS BREAK

| Problem | Fix |
|---------|-----|
| No camera | 🔒 in address bar → Allow → Refresh |
| No audio | Check browser volume, try `speakText("test")` in console |
| Backend down | Check terminal, port 8000 free? |
| Low FPS | Lower camera res in browser settings |
| Model loading | Wait 30-60s first run |
| WS disconnect | Auto-reconnects (see console) |

**Nuclear option:** Play backup video (`demo_backup_*.mp4`)

---

## 🎓 PROF Q&A CHEATSHEET

| Q | A |
|---|---|
| Distance accuracy? | ±15% — supplement to cane |
| Battery life? | 2-3 hrs continuous |
| Handwriting? | Limited — printed text optimized |
| Languages? | 80+ OCR, 50+ TTS voices |
| Biggest challenge? | Mobile thermal → adaptive quality |
| Safety guarantee? | Redundant detection, priority pipeline |

---

## 📱 MOBILE DEMO (Bonus)
```
PC: ipconfig → IPv4 (e.g., 192.168.1.47)
Phone: http://192.168.1.47:3000
```
Shows local network access for caregivers.

---

## ✅ PRE-FLIGHT (10 min before)
- [ ] start_all.bat works
- [ ] http://localhost:8000/health = healthy
- [ ] http://localhost:3000 loads
- [ ] Camera + audio work
- [ ] Objects on desk: ☕ 📱 📄
- [ ] Backup video ready
- [ ] Water + notes

---

**YOU BUILT THIS. OWN IT.** 💪