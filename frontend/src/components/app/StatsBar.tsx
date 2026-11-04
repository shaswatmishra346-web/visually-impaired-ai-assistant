'use client'

import * as React from 'react'
import { Badge } from '@/components/ui/Badge'
import { StatusIndicator } from '@/components/ui/StatusIndicator'
import { Separator } from '@/components/ui/Separator'
import { cn } from '@/lib/utils'

export interface StatsBarProps {
  isConnected: boolean
  fps: number
  latency: number
  detectionCount: number
  ocrCount: number
  error?: string
  className?: string
}

export function StatsBar({
  isConnected,
  fps,
  latency,
  detectionCount,
  ocrCount,
  error,
  className,
}: StatsBarProps) {
  const getFPSColor = (fps: number) => {
    if (fps >= 20) return 'success'
    if (fps >= 10) return 'warning'
    return 'danger'
  }

  const getLatencyColor = (latency: number) => {
    if (latency <= 100) return 'success'
    if (latency <= 250) return 'warning'
    return 'danger'
  }

  return (
    <div
      className={cn(
        'flex flex-wrap items-center gap-3 px-4 py-3 bg-bg-secondary/80 backdrop-blur-xl border-b border-border-subtle',
        className
      )}
      role="status"
      aria-live="polite"
      aria-label="Connection and performance stats"
    >
      <StatusIndicator
        status={isConnected ? 'online' : 'offline'}
        size="md"
        label={isConnected ? 'Connected' : 'Disconnected'}
      />

      <Separator orientation="vertical" className="h-6" />

      <div className="flex items-center gap-1.5">
        <Badge variant="neutral" size="sm" className="gap-1">
          <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="font-mono tabular-nums text-body-xs">{fps.toFixed(1)}</span>
          <span className="text-text-muted text-body-xs">FPS</span>
        </Badge>
      </div>

      <Separator orientation="vertical" className="h-6" />

      <div className="flex items-center gap-1.5">
        <Badge
          variant={getLatencyColor(latency) as any}
          size="sm"
          className="gap-1"
        >
          <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
          <span className="font-mono tabular-nums text-body-xs">{Math.round(latency)}</span>
          <span className="text-text-muted text-body-xs">ms</span>
        </Badge>
      </div>

      <Separator orientation="vertical" className="h-6" />

      <div className="flex items-center gap-1.5">
        <Badge variant="primary" size="sm" className="gap-1">
          <span className="text-text-muted" aria-hidden="true">👁️</span>
          <span className="font-mono tabular-nums text-body-xs">{detectionCount}</span>
          <span className="text-text-muted text-body-xs">objects</span>
        </Badge>
      </div>

      <Separator orientation="vertical" className="h-6" />

      <div className="flex items-center gap-1.5">
        <Badge variant="neutral" size="sm" className="gap-1">
          <span className="text-text-muted" aria-hidden="true">📝</span>
          <span className="font-mono tabular-nums text-body-xs">{ocrCount}</span>
          <span className="text-text-muted text-body-xs">text</span>
        </Badge>
      </div>

      {error && (
        <>
          <Separator orientation="vertical" className="h-6" />
          <div className="flex-1 min-w-[200px]">
            <Badge variant="danger" size="sm" className="w-full justify-center gap-1">
              <svg className="h-3 w-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
              <span className="text-body-xs truncate max-w-xs">{error}</span>
            </Badge>
          </div>
        </>
      )}
    </div>
  )
}