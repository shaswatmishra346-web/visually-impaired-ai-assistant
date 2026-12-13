'use client'

import * as React from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { DetectionCard, type Detection } from './DetectionCard'
import { Badge } from '@/components/ui/Badge'
import { Separator } from '@/components/ui/Separator'
import { cn } from '@/lib/utils'

export interface DetectionListProps {
  detections: Detection[]
// eslint-disable-next-line no-unused-vars
  onSpeak?: (_text: string) => void
  maxVisible?: number
  className?: string
  isLoading?: boolean
}

export function DetectionList({
  detections,
  onSpeak,
  maxVisible = 10,
  className,
  isLoading = false,
}: DetectionListProps) {
  const visibleDetections = detections.slice(0, maxVisible)
  const emergencyDetections = detections.filter((d) => d.distance < 1.5)
  const hasEmergency = emergencyDetections.length > 0

  // Skeleton loader for loading state
  if (isLoading) {
    return (
      <Card variant="elevated" padding="md" className={className}>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <span className="text-text-secondary" aria-hidden="true">👁️</span>
              Detections
            </CardTitle>
            <Badge variant="neutral" size="sm">—</Badge>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="max-h-64 overflow-y-auto scrollbar-hide">
            {[0, 1, 2, 3].map((i) => (
              <React.Fragment key={i}>
                {i > 0 && <Separator className="mx-3 my-1 border-border-on-dark/50" />}
                <div className="px-3 py-3">
                  <div className="flex items-center gap-3">
                    <div className="h-10 w-10 rounded-lg bg-border-on-dark/30 animate-pulse-subtle" aria-hidden="true" />
                    <div className="flex-1 space-y-2">
                      <div className="h-4 w-3/4 bg-border-on-dark/30 rounded animate-pulse-subtle" aria-hidden="true" />
                      <div className="h-3 w-1/2 bg-border-on-dark/20 rounded animate-pulse-subtle" aria-hidden="true" />
                    </div>
                  </div>
                </div>
              </React.Fragment>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  if (detections.length === 0) {
    return (
      <Card variant="elevated" padding="md" className={className}>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <span className="text-text-secondary" aria-hidden="true">👁️</span>
              Detections
            </CardTitle>
            <Badge variant="neutral" size="sm">
              0
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <svg className="mx-auto h-10 w-10 text-text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
            </svg>
            <p className="mt-3 text-md text-text-secondary">No objects detected</p>
            <p className="mt-1 text-sm text-text-secondary">Point your camera at objects to identify them</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card variant="elevated" padding="md" className={cn('overflow-hidden', className)}>
      <CardHeader>
        <div className="flex items-center justify-between flex-wrap gap-2">
          <CardTitle className="flex items-center gap-2">
            <span className="text-text-secondary" aria-hidden="true">👁️</span>
            Detections
          </CardTitle>
          <div className="flex items-center gap-2">
            {hasEmergency && (
              <Badge variant="danger" size="sm" dot>
                {emergencyDetections.length} Close
              </Badge>
            )}
            <Badge variant="primary" size="sm">
              {detections.length}
            </Badge>
          </div>
        </div>
      </CardHeader>
      <CardContent className="p-0">
        <div className="max-h-64 overflow-y-auto scrollbar-hide">
          {visibleDetections.map((detection, index) => (
            <React.Fragment key={index}>
              {index > 0 && <Separator className="mx-3 my-1 border-border-on-dark/50" />}
              <DetectionCard
                detection={detection}
                index={index}
                onSpeak={onSpeak}
                isEmergency={detection.distance < 1.5}
              />
            </React.Fragment>
          ))}
          {detections.length > maxVisible && (
            <div className="px-3 py-2 text-center border-t border-border-on-dark/50">
              <span className="text-xs text-text-secondary">
                +{detections.length - maxVisible} more detections
              </span>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  )
}