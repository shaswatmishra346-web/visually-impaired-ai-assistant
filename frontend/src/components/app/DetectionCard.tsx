'use client'

import * as React from 'react'
import { cn } from '@/lib/utils'
import { Badge } from '@/components/ui/Badge'
import { formatDistance, getDistanceColor, getDistanceLabel } from '@/lib/utils'

export interface Detection {
  bbox: [number, number, number, number]
  label: string
  confidence: number
  distance: number
  direction: 'left' | 'center' | 'right'
}

export interface DetectionCardProps {
  detection: Detection
  index: number
  onSpeak?: (text: string) => void
  isEmergency?: boolean
  className?: string
}

export function DetectionCard({
  detection,
  index,
  onSpeak,
  isEmergency = false,
  className,
}: DetectionCardProps) {
  const distanceColor = getDistanceColor(detection.distance)
  const distanceLabel = getDistanceLabel(detection.distance)
  const formattedDistance = formatDistance(detection.distance)
  const directionIcons = {
    left: (
      <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M15 19l-7-7 7-7" />
      </svg>
    ),
    center: (
      <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="3" stroke="currentColor" strokeWidth={2.5} />
      </svg>
    ),
    right: (
      <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M9 5l7 7-7 7" />
      </svg>
    ),
  }

  return (
    <article
      className={cn(
        'group relative flex items-center gap-3 p-3 rounded-xl bg-surface-800/50 border transition-all duration-200',
        isEmergency
          ? 'border-danger-500/30 bg-danger-500/5 animate-pulse-soft'
          : 'border-border-subtle hover:border-border-default hover:bg-surface-800',
        className
      )}
      style={{ animationDelay: `${index * 50}ms` }}
    >
      <div className="relative flex-shrink-0 w-12 h-12 rounded-xl bg-surface-700 flex items-center justify-center overflow-hidden">
        <span className="text-2xl" aria-hidden="true">
          {getObjectEmoji(detection.label)}
        </span>
        {isEmergency && (
          <span className="absolute -top-1 -right-1 h-5 w-5 rounded-full bg-danger-500 flex items-center justify-center animate-pulse-soft">
            <svg className="h-3 w-3 text-white" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
              <path fillRule="evenodd" d="M8.485 2.495c.673-.673 1.767-.673 2.44 0l3.535 3.535c.673.673.673 1.767 0 2.44L10.44 17.485c-.673.673-1.767.673-2.44 0L3.045 11.51c-.673-.673-.673-1.767 0-2.44L8.485 2.495zM10 11a1 1 0 100-2 1 1 0 000 2zm0 2a1 1 0 100 2 1 1 0 000-2z" clipRule="evenodd" />
            </svg>
          </span>
        )}
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <h4 className="text-body-sm font-semibold text-text-primary truncate capitalize">
            {detection.label}
          </h4>
          <Badge variant={distanceColor as any} size="sm" dot dotColor="currentColor">
            {formattedDistance}
          </Badge>
          <Badge variant="neutral" size="sm">
            {detection.direction}
          </Badge>
        </div>
        <div className="mt-1.5 flex items-center gap-3 text-body-xs text-text-muted">
          <span className="flex items-center gap-1">
            {directionIcons[detection.direction]}
            <span>{detection.direction.charAt(0).toUpperCase() + detection.direction.slice(1)}</span>
          </span>
          <span className="flex items-center gap-1">
            <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
            {formatConfidence(detection.confidence)}
          </span>
        </div>
      </div>

      {onSpeak && (
        <button
          onClick={() => onSpeak(`${detection.label}, ${formattedDistance}, ${detection.direction}`)}
          className="flex-shrink-0 p-2 rounded-lg text-text-muted hover:text-brand-400 hover:bg-surface-700 transition-colors"
          aria-label={`Announce ${detection.label} at ${formattedDistance} ${detection.direction}`}
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1a1 1 0 011 1v3.343l1.293-1.293a1 1 0 011.414 0l2.007 2.007a1 1 0 010 1.414z" />
          </svg>
        </button>
      )}
    </article>
  )
}

function getObjectEmoji(label: string): string {
  const emojiMap: Record<string, string> = {
    person: '👤',
    bicycle: '🚲',
    car: '🚗',
    motorcycle: '🏍️',
    airplane: '✈️',
    bus: '🚌',
    train: '🚂',
    truck: '🚛',
    boat: '⛵',
    'traffic light': '🚦',
    'fire hydrant': '🧯',
    'stop sign': '🛑',
    bench: '🪑',
    bird: '🐦',
    cat: '🐱',
    dog: '🐕',
    horse: '🐎',
    sheep: '🐑',
    cow: '🐄',
    elephant: '🐘',
    bear: '🐻',
    zebra: '🦓',
    giraffe: '🦒',
    backpack: '🎒',
    umbrella: '☂️',
    handbag: '👜',
    suitcase: '🧳',
    bottle: '🍾',
    'wine glass': '🍷',
    cup: '☕',
    fork: '🍴',
    knife: '🔪',
    spoon: '🥄',
    bowl: '🥣',
    banana: '🍌',
    apple: '🍎',
    sandwich: '🥪',
    orange: '🍊',
    broccoli: '🥦',
    carrot: '🥕',
    'hot dog': '🌭',
    pizza: '🍕',
    donut: '🍩',
    cake: '🍰',
    chair: '🪑',
    couch: '🛋️',
    'potted plant': '🪴',
    bed: '🛏️',
    'dining table': '🍽️',
    toilet: '🚽',
    tv: '📺',
    laptop: '💻',
    mouse: '🖱️',
    remote: '📱',
    keyboard: '⌨️',
    'cell phone': '📱',
    microwave: '📦',
    oven: '🔥',
    toaster: '🍞',
    sink: '🚿',
    refrigerator: '🧊',
    book: '📖',
    clock: '🕐',
    vase: '🏺',
    scissors: '✂️',
    'teddy bear': '🧸',
    'hair drier': '💨',
    toothbrush: '🪥',
  }
  return emojiMap[label.toLowerCase()] || '📦'
}

export function formatConfidence(confidence: number): string {
  return `${Math.round(confidence * 100)}%`
}