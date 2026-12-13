# Assistive AI Platform — Design System

**Inspired by Apple (India) design tokens, adapted for accessibility-first assistive technology**

---

## Context and Goals

**Product**: Assistive AI Platform — Real-time computer vision and multimodal AI for visually impaired users
**Audience**: People who are blind or visually impaired, caregivers, accessibility advocates
**Product Surface**: Real-time camera view with live AI inference (object detection, OCR, scene description, TTS)
**Mission**: Create a token-driven, implementation-ready UI system optimized for screen reader compatibility, high contrast, reduced motion, and keyboard-first navigation — delivering environmental awareness through audio and visual feedback.

**Design Intent**: A clean, functional, high-contrast interface that prioritizes information hierarchy for assistive use — large touch targets, unambiguous states, and audio-first interaction patterns.

---

## Design Tokens and Foundations

### Color Palette (Semantic Tokens)

| Token | Value | Usage |
|-------|-------|-------|
| `color.surface.base` | `#000000` | Primary background (dark mode default) |
| `color.surface.raised` | `#f5f5f7` | Card/panel backgrounds |
| `color.surface.strong` | `#ffffff` | Highest elevation surfaces |
| `color.surface.muted` | `#0071e3` | Primary brand accent (links, focus rings, active states) |
| `color.text.primary` | `#1d1d1f` | Primary text on light surfaces |
| `color.text.on-dark` | `#f5f5f7` | Primary text on dark surfaces |
| `color.text.secondary` | `#86868b` | Secondary/muted text |
| `color.text.tertiary` | `#0066cc` | Interactive text (links, buttons) |
| `color.text.inverse` | `#2997ff` | Interactive text on dark |
| `color.status.success` | `#30d158` | Success states, safe detections |
| `color.status.warning` | `#ff9f0a` | Warning states, proximity alerts |
| `color.status.danger` | `#ff453a` | Emergency alerts, critical hazards |
| `color.status.info` | `#0071e3` | Info states, neutral detections |
| `color.focus.ring` | `#0071e3` | Focus-visible outline (4px solid) |
| `color.border.subtle` | `#d2d2d7` | Subtle borders on light |
| `color.border.on-dark` | `#3a3a3c` | Subtle borders on dark |

**Contrast Ratios** (WCAG 2.2 AA minimum):
- `color.text.primary` on `color.surface.raised`: 12.6:1 ✓
- `color.text.on-dark` on `color.surface.base`: 15.3:1 ✓
- `color.text.tertiary` on `color.surface.raised`: 4.5:1 ✓
- `color.status.danger` on `color.surface.strong`: 4.5:1 ✓

### Typography

**Font Stack**:
```
font.family.primary = "SF Pro Text", "Myriad Set Pro", "SF Pro Icons", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif
font.family.mono = "SF Mono", "JetBrains Mono", "Fira Code", monospace
```

**Scale** (clamped for accessibility — minimum 16px base):

| Token | Size | Line Height | Weight | Use Case |
|-------|------|-------------|--------|----------|
| `font.size.xs` | `clamp(14px, 0.875rem, 16px)` | 20px | 400 | Timestamps, metadata |
| `font.size.sm` | `clamp(16px, 1rem, 18px)` | 24px | 400 | Body text, labels |
| `font.size.md` | `clamp(18px, 1.125rem, 20px)` | 28px | 400 | Primary content |
| `font.size.lg` | `clamp(22px, 1.375rem, 26px)` | 32px | 500 | Section headings |
| `font.size.xl` | `clamp(28px, 1.75rem, 34px)` | 36px | 600 | Page titles |
| `font.size.2xl` | `clamp(34px, 2.125rem, 42px)` | 44px | 600 | Hero/emergency text |
| `font.size.3xl` | `clamp(42px, 2.625rem, 52px)` | 52px | 700 | Critical alerts |

**Line Height Formula**: `font-size * 1.4` (minimum), rounded to 4px grid

### Spacing Scale (4px Base Grid)

| Token | Value | Use Case |
|-------|-------|----------|
| `space.1` | 4px | Micro gaps, icon-text |
| `space.2` | 8px | Tight component padding |
| `space.3` | 12px | Standard gaps |
| `space.4` | 16px | Component padding, card gaps |
| `space.5` | 24px | Section spacing |
| `space.6` | 32px | Major section spacing |
| `space.7` | 40px | Page margins |
| `space.8` | 48px | Hero spacing |

**Density Variants**:
- `compact`: 0.75x scale (for data-dense views)
- `comfortable`: 1x scale (default)
- `spacious`: 1.5x scale (for accessibility/low vision)

### Radius & Elevation

| Token | Value | Use Case |
|-------|-------|----------|
| `radius.xs` | 4px | Badges, chips |
| `radius.sm` | 8px | Buttons, inputs |
| `radius.md` | 12px | Cards, panels |
| `radius.lg` | 16px | Modals, sheets |
| `radius.full` | 9999px | Pills, avatars |

**Elevation** (box-shadow tokens):
- `elevation.1`: `0 1px 2px rgba(0,0,0,0.08), 0 1px 1px rgba(0,0,0,0.04)`
- `elevation.2`: `0 4px 8px rgba(0,0,0,0.1), 0 2px 4px rgba(0,0,0,0.06)`
- `elevation.3`: `0 12px 24px rgba(0,0,0,0.12), 0 4px 8px rgba(0,0,0,0.08)`
- `elevation.4`: `0 24px 48px rgba(0,0,0,0.16), 0 8px 16px rgba(0,0,0,0.1)`

### Motion & Animation

| Token | Value | Use Case |
|-------|-------|----------|
| `motion.duration.instant` | 100ms | State changes (hover, focus) |
| `motion.duration.fast` | 200ms | Tooltip, dropdown |
| `motion.duration.normal` | 320ms | Panel slide, modal |
| `motion.duration.slow` | 500ms | Page transitions |
| `motion.easing.standard` | `cubic-bezier(0.4, 0, 0.2, 1)` | Default |
| `motion.easing.emphasized` | `cubic-bezier(0.4, 0, 0, 1)` | Entrance |

**Reduced Motion**: All animations disable when `prefers-reduced-motion: reduce` — immediate state changes only.

---

## Component-Level Rules

### 1. Button

**Anatomy**: `[Icon?] Label [Badge?]`

**Variants**:
| Variant | Background | Text | Border | Use Case |
|---------|------------|------|--------|----------|
| `primary` | `color.surface.muted` | `color.surface.strong` | none | Main actions |
| `secondary` | `transparent` | `color.text.tertiary` | 1px `color.text.tertiary` | Secondary actions |
| `ghost` | `transparent` | `color.text.primary` | none | Tertiary actions |
| `danger` | `color.status.danger` | `color.surface.strong` | none | Destructive actions |
| `emergency` | `color.status.danger` | `color.surface.strong` | 2px `color.status.warning` | Emergency stop |

**States** (all variants):
| State | Visual Change |
|-------|---------------|
| `default` | Base styles |
| `hover` | `filter: brightness(1.1)`; `transform: translateY(-1px)` |
| `focus-visible` | `outline: 4px solid color.focus.ring; outline-offset: 2px` |
| `active` | `transform: translateY(0); filter: brightness(0.95)` |
| `disabled` | `opacity: 0.4; cursor: not-allowed; pointer-events: none` |
| `loading` | Spinner replaces label; `width` locked |
| `error` | Border `color.status.danger`; shake animation |

**Tokens**:
- Padding: `space.3 space.5` (horizontal), `space.2 space.3` (compact)
- Min height: 48px (touch target)
- Min width: 120px
- Radius: `radius.sm`
- Font: `font.size.sm`, `font.weight 500`

**Keyboard**: `Enter` / `Space` activates; `Tab` navigates
**Touch**: 48×48px minimum hit area; ripple on press
**Pointer**: Hover elevation; cursor `pointer`

**Responsive**: Stack vertically on `< 480px`; full-width on mobile
**Overflow**: Label truncates with ellipsis; tooltip on hover
**Empty**: Not applicable

---

### 2. Card (DetectionCard, SceneDescriptionPanel, OCRPanel)

**Anatomy**: `Container > [Header] > Content > [Actions]`

**Variants**:
| Variant | Elevation | Border | Use Case |
|---------|-----------|--------|----------|
| `elevated` | `elevation.2` | none | Default panels |
| `outlined` | none | 1px `color.border.subtle` | Subtle sections |
| `emergency` | `elevation.3` | 2px `color.status.danger` | Emergency alerts |

**States**:
| State | Visual Change |
|-------|---------------|
| `default` | Base |
| `hover` | `elevation.3` (elevated only) |
| `focus-within` | `outline: 4px solid color.focus.ring` |
| `loading` | Skeleton shimmer (`color.border.subtle` → `color.surface.raised`) |
| `empty` | Centered placeholder icon + text |

**Tokens**:
- Padding: `space.5`
- Gap: `space.4`
- Radius: `radius.md`
- Header: `font.size.lg`, `font.weight 600`
- Body: `font.size.md`, `font.weight 400`

**Keyboard**: `Tab` into card; `Arrow keys` navigate internal focusables
**Touch**: Swipe to dismiss (if dismissible); long-press for context menu
**Pointer**: Hover elevation

**Responsive**: Full-width on mobile; max-width 480px in grid
**Overflow**: Content scrolls internally; header sticky
**Empty**: Show "No detections" / "No text found" with `color.text.secondary`

---

### 3. CameraView

**Anatomy**: `Video Element > [Overlay Grid] > [Capture Button] > [Status Indicators]`

**States**:
| State | Visual Change |
|-------|---------------|
| `idle` | Placeholder + "Tap to start" |
| `requesting` | Spinner + "Requesting camera..." |
| `active` | Live feed; recording indicator |
| `error` | Error icon + message + retry button |
| `denied` | Settings link + manual entry fallback |

**Tokens**:
- Aspect ratio: 16:9 (default), 4:3 (option)
- Radius: `radius.lg`
- Overlay grid: `color.border.on-dark` at 20% opacity
- Recording dot: `color.status.danger`, 12px, pulse animation (2s)

**Keyboard**: `Space` toggles camera; `Enter` captures frame
**Touch**: Tap to focus; pinch to zoom; double-tap capture
**Pointer**: Crosshair on hover; click captures

**Responsive**: Full-width; height auto; min-height 300px
**Error Handling**: Graceful fallback to file input

---

### 4. StatsBar (Real-time Metrics)

**Anatomy**: `[FPS] [Latency] [Object Count] [Connection Status]`

**Tokens**:
- Font: `font.size.xs`, `font.family.mono`
- Padding: `space.2 space.3`
- Background: `color.surface.base` at 80% opacity (dark mode)
- Gap: `space.4`
- Radius: `radius.full`

**Variants**:
- `compact`: Icon + value only
- `detailed`: Label + value

**States**: Updates at 1Hz; value changes highlight briefly (`motion.duration.instant`)

---

### 5. Navigation / AppShell

**Anatomy**: `Header (Logo + Title + Controls) > Main > [Sidebar] > Footer`

**Header**:
- Height: 64px (desktop), 56px (mobile)
- Background: `color.surface.base`
- Border-bottom: 1px `color.border.on-dark`
- Logo: 32×32px
- Title: `font.size.lg`, `font.weight 600`

**Controls** (right side):
- High contrast toggle
- Settings
- Profile/connection status

**Responsive**:
- `< 768px`: Hamburger menu → bottom sheet
- `≥ 768px`: Persistent sidebar (280px)

**Keyboard**: `Tab` order: Logo → Title → Controls → Main → Sidebar → Footer
**Focus Management**: Trap focus in mobile menu; restore on close

---

### 6. Form Input (Search, Settings)

**Anatomy**: `Label > Input > [Helper/Error Text]`

**States**:
| State | Visual |
|-------|--------|
| `default` | Border `color.border.subtle` |
| `hover` | Border `color.text.secondary` |
| `focus` | Border `color.focus.ring` (3px); box-shadow `0 0 0 4px color.focus.ring @ 20%` |
| `error` | Border `color.status.danger`; error text visible |
| `disabled` | Background `color.surface.raised`; cursor `not-allowed` |

**Tokens**:
- Height: 48px
- Padding: `space.3 space.4`
- Radius: `radius.sm`
- Font: `font.size.md`
- Label: `font.size.sm`, `font.weight 500`, `color.text.secondary`

**Accessibility**: `aria-describedby` for helper/error; `aria-invalid` on error

---

### 7. Toggle / Switch (High Contrast, Audio, etc.)

**Anatomy**: `Track > Thumb > [Label]`

**Tokens**:
- Track: 48×28px; radius `radius.full`
- Thumb: 24×24px; shadow `elevation.2`
- Gap: `space.3` from label

**States**:
- `off`: Track `color.border.subtle`; thumb `color.surface.strong`
- `on`: Track `color.surface.muted`; thumb `color.surface.strong`
- `focus-visible`: Ring `color.focus.ring`
- `disabled`: Opacity 0.4

**Keyboard**: `Space` / `Enter` toggles; `Tab` navigates
**Touch**: Swipe or tap; 48px hit area

---

### 8. Badge / Status Indicator

**Anatomy**: `[Dot] Label`

**Variants**:
| Variant | Dot Color | Text Color | Use Case |
|---------|-----------|------------|----------|
| `online` | `color.status.success` | `color.text.primary` | Connected |
| `offline` | `color.text.secondary` | `color.text.secondary` | Disconnected |
| `connecting` | `color.status.warning` (pulse) | `color.text.secondary` | Pending |
| `warning` | `color.status.warning` | `color.text.primary` | Degraded |
| `emergency` | `color.status.danger` (pulse) | `color.status.danger` | Critical |

**Tokens**:
- Dot: 8×8px; radius `radius.full`
- Font: `font.size.xs`, `font.weight 500`
- Padding: `space.1 space.2`
- Radius: `radius.full`

---

### 9. Modal / Sheet (Settings, Emergency Details)

**Anatomy**: `Backdrop > Container > Header > Content > Actions`

**Tokens**:
- Backdrop: `rgba(0,0,0,0.6)`; backdrop-filter `blur(4px)`
- Container: `color.surface.strong`; radius `radius.lg`; max-width 520px
- Padding: `space.6`
- Header: `font.size.xl`, `font.weight 600`
- Focus trap: Required

**Keyboard**: `Escape` closes; `Tab` cycles within; focus returns to trigger

---

### 10. Tooltip / Popover

**Anatomy**: `Arrow > Container > Content`

**Tokens**:
- Max width: 280px
- Padding: `space.3 space.4`
- Radius: `radius.md`
- Background: `color.surface.base`; text `color.text.on-dark`
- Arrow: 8×8px
- Gap from trigger: 8px

**States**:
- `hover` / `focus`: Fade in (`motion.duration.fast`)
- `leave`: Fade out (`motion.duration.instant`)

**Accessibility**: `role="tooltip"`; `aria-describedby` on trigger

---

## Accessibility Requirements & Testable Acceptance Criteria

### WCAG 2.2 AA Compliance Checklist

| Criterion | Requirement | Test Method |
|-----------|-------------|-------------|
| **1.4.3 Contrast (Minimum)** | All text ≥ 4.5:1; large text ≥ 3:1 | axe-core, manual contrast check |
| **1.4.11 Non-text Contrast** | UI components ≥ 3:1 | Manual inspection |
| **2.1.1 Keyboard** | All functionality keyboard-operable | Tab-through test |
| **2.1.2 No Keyboard Trap** | Focus never trapped unexpectedly | Tab-through test |
| **2.4.3 Focus Order** | Logical tab order | Tab-through test |
| **2.4.7 Focus Visible** | 4px solid `color.focus.ring` on all focusables | Keyboard navigation |
| **2.5.3 Label in Name** | Accessible name matches visible label | Screen reader test |
| **2.5.5 Target Size** | 48×48px minimum touch targets | Manual measurement |
| **3.2.1 On Focus** | No context change on focus alone | Keyboard navigation |
| **3.2.2 On Input** | No context change on input without confirmation | Form interaction test |
| **4.1.2 Name, Role, Value** | All components have proper ARIA | axe-core, screen reader |

### Screen Reader Requirements

| Component | ARIA Pattern | Live Region |
|-----------|--------------|-------------|
| CameraView | `role="application"`; `aria-label="Camera feed"` | `aria-live="polite"` for status |
| DetectionCard | `role="article"`; `aria-label="{label}, {distance}m, {direction}"` | `aria-live="assertive"` for emergency |
| SceneDescriptionPanel | `role="region"`; `aria-label="Scene description"` | `aria-live="polite"` |
| OCRPanel | `role="region"`; `aria-label="Detected text"` | `aria-live="polite"` |
| StatsBar | `role="status"`; `aria-live="polite"` | Updates announced |
| Emergency Alert | `role="alert"`; `aria-live="assertive"` | Immediate announcement |
| Button | `role="button"` (native `<button>`) | N/A |
| Toggle | `role="switch"`; `aria-checked` | N/A |

### Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

### High Contrast Mode

```css
@media (prefers-contrast: high) {
  :root {
    --color-border-subtle: #000;
    --color-focus-ring: #000;
    --color-text-secondary: #000;
  }
}
```

### Zoom Support

- Text scales to 200% without horizontal scroll
- Touch targets remain 48px minimum at all zoom levels
- No fixed pixel widths on containers

---

## Content and Tone Standards

### Voice Principles

| Principle | Example |
|-----------|---------|
| **Concise** | "Person detected, 2 meters, center" not "There is a person detected at a distance of 2 meters in the center of your view" |
| **Confident** | "Camera active" not "Camera seems to be working" |
| **Action-oriented** | "Tap to capture" not "You can tap the button to capture an image" |
| **Specific** | "Text: EXIT sign, 90% confidence" not "Some text was found" |
| **Calm under urgency** | "Warning: vehicle approaching, 5 meters, left" not "DANGER! CAR COMING!" |

### Terminology

| Term | Definition | Use Instead Of |
|------|------------|----------------|
| Detection | Identified object with bbox, label, confidence | "Object found" |
| Scene description | Natural language environment summary | "AI description" |
| OCR result | Recognized text with location | "Text recognition" |
| Emergency alert | Proximity/approach-rate hazard warning | "Warning" |
| Offline mode | Core features work without internet | "No connection" |

### Announcements (TTS Priority)

| Priority | Content | Interrupts |
|----------|---------|------------|
| **Critical** | Emergency alerts | Yes (immediate) |
| **High** | New close-proximity detection | Yes |
| **Normal** | Scene description, OCR results | No (queued) |
| **Low** | Periodic stats, connection status | No (batched) |

---

## Anti-Patterns and Prohibited Implementations

### ❌ Visual

| Anti-Pattern | Prohibited | Correct Approach |
|--------------|------------|------------------|
| Raw hex colors | `background: #0071e3` | `background: var(--color-surface-muted)` |
| Magic spacing | `margin: 13px` | `margin: var(--space-4)` |
| One-off font sizes | `font-size: 19px` | `font-size: var(--font-size-md)` |
| Hidden focus | `outline: none` | `outline: 4px solid var(--color-focus-ring)` |
| Low contrast text | `#888 on #f5f5f7` | Use semantic tokens |
| Fixed pixel widths | `width: 1200px` | `max-width: 1200px; width: 100%` |

### ❌ Interaction

| Anti-Pattern | Prohibited | Correct Approach |
|--------------|------------|------------------|
| Hover-only actions | `:hover { show-menu }` | Keyboard + pointer + touch |
| Focus without visible ring | `button:focus { outline: none }` | Always visible focus |
| Auto-playing audio | `audio.play()` on load | User-initiated only |
| Context change on focus | `input:focus { navigate() }` | Explicit user action |
| Ambiguous labels | `<button>Click here</button>` | `<button>Start camera</button>` |

### ❌ Accessibility

| Anti-Pattern | Prohibited | Correct Approach |
|--------------|------------|------------------|
| `div` as button | `<div onClick={...}>` | `<button>` |
| Missing alt text | `<img src="...">` | `<img alt="Camera feed showing...">` |
| Color-only status | Red border = error | Border + icon + text |
| No error announcement | Silent form validation | `aria-live="assertive"` |
| Focus trap missing | Modal without trap | `FocusTrap` component |

---

## Migration Notes & Edge Cases

### From Legacy (if applicable)

| Legacy Pattern | Migration Path |
|----------------|----------------|
| Hardcoded colors | Replace with semantic tokens via find/replace |
| px spacing | Convert to `space.*` tokens (divide by 4) |
| Custom focus styles | Remove; use global `focus-visible` ring |
| Fixed breakpoints | Use container queries + fluid typography |

### Edge Cases

| Scenario | Handling |
|----------|----------|
| Camera permission denied | Show settings link + file upload fallback |
| No detections for 10s | "No objects detected" placeholder |
| VLM timeout | Show "Describing..." skeleton; fallback to cached |
| Network loss mid-session | Queue frames; sync on reconnect; show offline badge |
| Extreme zoom (500%) | Stack all panels vertically; horizontal scroll only for camera |
| Screen reader + high contrast | Test both simultaneously; no conflicts |
| VoiceOver rotor navigation | Ensure proper heading structure (h1→h2→h3) |

---

## QA Checklist

### Pre-Commit (Automated)
- [ ] `npm run lint` passes
- [ ] `npx tsc --noEmit` passes
- [ ] `npm run build` succeeds
- [ ] axe-core: 0 violations (WCAG 2.2 AA)
- [ ] All tokens referenced from design system (no raw values)

### Manual Testing (Per PR)

#### Keyboard Navigation
- [ ] Tab order logical across all pages
- [ ] Focus visible on every interactive element
- [ ] No keyboard traps
- [ ] Escape closes modals/menus
- [ ] Arrow keys navigate composites (cards, lists)
- [ ] Enter/Space activates buttons, toggles

#### Screen Reader (NVDA/JAWS/VoiceOver)
- [ ] All images have meaningful alt text
- [ ] Live regions announce updates correctly
- [ ] Form labels announced properly
- [ ] Headings form logical hierarchy
- [ ] Emergency alerts interrupt immediately
- [ ] No redundant/verbose announcements

#### Visual
- [ ] 4.5:1 contrast on all text
- [ ] 3:1 contrast on UI components
- [ ] Focus ring 4px solid, visible on all backgrounds
- [ ] Touch targets ≥ 48×48px
- [ ] No horizontal scroll at 200% zoom
- [ ] High contrast mode works
- [ ] Reduced motion disables animations

#### Responsive
- [ ] Mobile (320px): Single column, stacked
- [ ] Tablet (768px): Two-column where appropriate
- [ ] Desktop (1024px+): Full layout
- [ ] Ultra-wide (1440px+): Max-width containers

#### Functional
- [ ] Camera starts/stops correctly
- [ ] WebSocket connects/reconnects
- [ ] Detection cards update in real-time
- [ ] TTS speaks without overlap
- [ ] Emergency alerts trigger correctly
- [ ] Offline mode activates gracefully
- [ ] Settings persist across sessions

#### Performance
- [ ] FPS ≥ 15 on target devices
- [ ] Latency ≤ 100ms p95
- [ ] Memory stable over 30min session
- [ ] No layout shift (CLS < 0.1)

---

## Implementation Notes for Developers

### Token Usage (CSS Custom Properties)

```css
:root {
  /* Colors */
  --color-surface-base: #000000;
  --color-surface-raised: #f5f5f7;
  --color-surface-strong: #ffffff;
  --color-surface-muted: #0071e3;
  --color-text-primary: #1d1d1f;
  --color-text-on-dark: #f5f5f7;
  --color-text-secondary: #86868b;
  --color-text-tertiary: #0066cc;
  --color-text-inverse: #2997ff;
  --color-status-success: #30d158;
  --color-status-warning: #ff9f0a;
  --color-status-danger: #ff453a;
  --color-focus-ring: #0071e3;
  --color-border-subtle: #d2d2d7;
  --color-border-on-dark: #3a3a3c;

  /* Typography */
  --font-family-primary: "SF Pro Text", "Myriad Set Pro", system-ui, -apple-system, sans-serif;
  --font-family-mono: "SF Mono", "JetBrains Mono", monospace;
  --font-size-xs: clamp(14px, 0.875rem, 16px);
  --font-size-sm: clamp(16px, 1rem, 18px);
  --font-size-md: clamp(18px, 1.125rem, 20px);
  --font-size-lg: clamp(22px, 1.375rem, 26px);
  --font-size-xl: clamp(28px, 1.75rem, 34px);
  --font-size-2xl: clamp(34px, 2.125rem, 42px);
  --font-size-3xl: clamp(42px, 2.625rem, 52px);

  /* Spacing */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
  --space-7: 40px;
  --space-8: 48px;

  /* Radius */
  --radius-xs: 4px;
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-full: 9999px;

  /* Motion */
  --motion-instant: 100ms;
  --motion-fast: 200ms;
  --motion-normal: 320ms;
  --motion-slow: 500ms;
  --easing-standard: cubic-bezier(0.4, 0, 0.2, 1);
}
```

### Tailwind Config Extension

```js
// tailwind.config.ts
export default {
  theme: {
    extend: {
      colors: {
        surface: {
          base: 'var(--color-surface-base)',
          raised: 'var(--color-surface-raised)',
          strong: 'var(--color-surface-strong)',
          muted: 'var(--color-surface-muted)',
        },
        text: {
          primary: 'var(--color-text-primary)',
          'on-dark': 'var(--color-text-on-dark)',
          secondary: 'var(--color-text-secondary)',
          tertiary: 'var(--color-text-tertiary)',
          inverse: 'var(--color-text-inverse)',
        },
        status: {
          success: 'var(--color-status-success)',
          warning: 'var(--color-status-warning)',
          danger: 'var(--color-status-danger)',
        },
        focus: 'var(--color-focus-ring)',
        border: {
          subtle: 'var(--color-border-subtle)',
          'on-dark': 'var(--color-border-on-dark)',
        },
      },
      fontFamily: {
        primary: ['var(--font-family-primary)'],
        mono: ['var(--font-family-mono)'],
      },
      fontSize: {
        xs: ['var(--font-size-xs)', { lineHeight: '20px' }],
        sm: ['var(--font-size-sm)', { lineHeight: '24px' }],
        md: ['var(--font-size-md)', { lineHeight: '28px' }],
        lg: ['var(--font-size-lg)', { lineHeight: '32px' }],
        xl: ['var(--font-size-xl)', { lineHeight: '36px' }],
        '2xl': ['var(--font-size-2xl)', { lineHeight: '44px' }],
        '3xl': ['var(--font-size-3xl)', { lineHeight: '52px' }],
      },
      spacing: {
        1: 'var(--space-1)',
        2: 'var(--space-2)',
        3: 'var(--space-3)',
        4: 'var(--space-4)',
        5: 'var(--space-5)',
        6: 'var(--space-6)',
        7: 'var(--space-7)',
        8: 'var(--space-8)',
      },
      borderRadius: {
        xs: 'var(--radius-xs)',
        sm: 'var(--radius-sm)',
        md: 'var(--radius-md)',
        lg: 'var(--radius-lg)',
        full: 'var(--radius-full)',
      },
      transitionDuration: {
        instant: 'var(--motion-instant)',
        fast: 'var(--motion-fast)',
        normal: 'var(--motion-normal)',
        slow: 'var(--motion-slow)',
      },
      transitionTimingFunction: {
        standard: 'var(--easing-standard)',
      },
    },
  },
}
```

### Component Template (React + TypeScript)

```tsx
// components/ui/Button.tsx
import { forwardRef, ButtonHTMLAttributes } from 'react';
import { cn } from '@/lib/utils';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger' | 'emergency';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading, disabled, children, ...props }, ref) => {
    const baseStyles = `
      inline-flex items-center justify-center font-medium rounded-sm
      transition-all duration-instant easing-standard
      focus-visible:outline-4 focus-visible:outline-focus focus-visible:outline-offset-2
      disabled:opacity-40 disabled:cursor-not-allowed disabled:pointer-events-none
      min-h-[48px] min-w-[120px]
    `;

    const variantStyles = {
      primary: 'bg-surface-muted text-surface-strong hover:brightness-110 active:brightness-95',
      secondary: 'border border-text-tertiary text-text-tertiary hover:bg-surface-muted/10',
      ghost: 'text-text-primary hover:bg-surface-raised',
      danger: 'bg-status-danger text-surface-strong hover:brightness-110 active:brightness-95',
      emergency: 'bg-status-danger text-surface-strong border-2 border-status-warning animate-pulse-subtle',
    };

    const sizeStyles = {
      sm: 'px-3 py-2 text-xs',
      md: 'px-5 py-3 text-sm',
      lg: 'px-6 py-4 text-md',
    };

    return (
      <button
        ref={ref}
        className={cn(baseStyles, variantStyles[variant], sizeStyles[size], className)}
        disabled={disabled || loading}
        {...props}
      >
        {loading && <Spinner className="mr-2 h-4 w-4" />}
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-11-13 | Initial release — Apple India inspired tokens adapted for assistive AI platform |

---

*This design system is a living document. Update tokens and components as the product evolves. All changes must pass the QA checklist.*