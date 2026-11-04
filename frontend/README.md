# Frontend - Assistive AI Platform

This directory contains the frontend application for the Assistive AI Platform, redesigned with a custom design system.

## Structure

```
frontend/
├── pages/
│   ├── _app.js          # Global app wrapper with providers
│   ├── _document.js     # HTML document structure
│   ├── index.js         # Landing page
│   └── app.js           # Main application page
├── public/
│   ├── manifest.json    # PWA manifest
│   └── favicon.svg      # App icon
├── src/
│   ├── components/
│   │   ├── ui/          # Base UI components (Button, Card, Badge, etc.)
│   │   └── app/         # App-specific components (CameraView, DetectionList, etc.)
│   ├── lib/
│   │   └── utils.ts     # Utility functions
│   └── styles/
│       └── globals.css  # Global styles with Tailwind + custom design system
├── styles/
│   └── globals.css      # Entry point for global styles
├── tailwind.config.ts   # Tailwind configuration with custom design system
├── postcss.config.js    # PostCSS configuration
├── next.config.js       # Next.js configuration
└── package.json         # Dependencies and scripts
```

## Design System

### Colors
- **Brand**: Warm amber/orange palette (`brand-500` = `#ec8317`)
- **Semantic**: Success (green), Warning (amber), Danger (red)
- **Surfaces**: Dark mode optimized with depth layers
- **Text**: High contrast ratios for accessibility

### Typography
- **Display**: `font-display` for headlines
- **Sans**: `font-sans` (Inter) for body text
- **Mono**: `font-mono` (JetBrains Mono) for data/numbers

### Spacing
Custom spacing scale from `0.5` (2px) to `96` (24rem)

### Shadows
Custom elevation system (`elevation-1` to `elevation-4`) plus branded glows

### Animations
Custom keyframes for fade, slide, scale, pulse, bounce, shimmer, float, breathing

## Components

### Base UI Components
- `Button` - Multiple variants (primary, secondary, ghost, danger, outline)
- `Card` - With hover/interactive variants
- `Badge` - With color variants and dot indicator
- `Input` - With label, error, hint, and icon support
- `Separator` - Horizontal/vertical with variants
- `StatusIndicator` - Online/offline/connecting/warning states
- `Switch` - Accessible toggle with label
- `Slider` - Range input with value display
- `Tooltip` - Radix-based tooltip system

### App Components
- `CameraView` - Webcam wrapper with error/loading states
- `DetectionCard` - Individual detection with distance/direction
- `DetectionList` - Scrollable list with emergency highlighting
- `SceneDescriptionPanel` - VLM output with speak/describe actions
- `OCRPanel` - Text detection results with read aloud
- `StatsBar` - Real-time performance metrics
- `AppShell` - Main application layout

## Accessibility Features

- WCAG 2.1 AA compliant
- High contrast mode toggle
- Reduced motion support
- Screen reader optimized (ARIA labels, live regions)
- Keyboard navigation
- Focus visible states
- Semantic HTML structure

## Development

```bash
# Install dependencies
npm install

# Development server
npm run dev

# Production build
npm run build
npm start

# Linting
npm run lint
```

## Environment Variables

Create `.env.local` for local development:

```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## WebSocket Connection

The app connects to the backend WebSocket at:
- Development: `ws://localhost:8000/ws/{clientId}`
- Production: `wss://{hostname}:8000/ws/{clientId}`

## PWA Support

The app includes a manifest.json for installation as a Progressive Web App.