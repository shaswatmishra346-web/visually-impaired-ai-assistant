'use client'

import * as React from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Separator } from '@/components/ui/Separator'
import { Button } from '@/components/ui/Button'
import { cn } from '@/lib/utils'

export interface OCRResult {
  text: string
  confidence: number
  bbox?: [number, number, number, number]
}

export interface OCRPanelProps {
  results: OCRResult[]
// eslint-disable-next-line no-unused-vars
  onSpeak?: (_text: string) => void
  maxVisible?: number
  className?: string
  isLoading?: boolean
}

export function OCRPanel({
  results,
  onSpeak,
  maxVisible = 8,
  className,
  isLoading = false,
}: OCRPanelProps) {
  const visibleResults = results.slice(0, maxVisible)

  // Skeleton loader for loading state
  if (isLoading) {
    return (
      <Card variant="elevated" padding="md" className={className}>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <span className="text-text-secondary" aria-hidden="true">📝</span>
              Text Detected
            </CardTitle>
            <Badge variant="neutral" size="sm">—</Badge>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="max-h-64 overflow-y-auto scrollbar-hide">
            {[0, 1, 2].map((i) => (
              <React.Fragment key={i}>
                {i > 0 && <Separator className="mx-3 my-1 border-border-on-dark/50" />}
                <div className="px-3 py-3">
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex-1 min-w-0 space-y-2">
                      <div className="h-5 w-full bg-border-on-dark/30 rounded animate-pulse-subtle font-mono" aria-hidden="true" />
                      <div className="h-3 w-1/3 bg-border-on-dark/20 rounded animate-pulse-subtle" aria-hidden="true" />
                    </div>
                  </div>
                </div>
              </React.Fragment>
            ))}
          </div>
          <div className="mt-3 pt-3 border-t border-border-on-dark/50">
            <div className="h-12 w-full bg-border-on-dark/30 rounded animate-pulse-subtle" aria-hidden="true" />
          </div>
        </CardContent>
      </Card>
    )
  }

  if (results.length === 0) {
    return (
      <Card variant="elevated" padding="md" className={className}>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <span className="text-text-secondary" aria-hidden="true">📝</span>
              Text Detected
            </CardTitle>
            <Badge variant="neutral" size="sm">0</Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <svg className="mx-auto h-10 w-10 text-text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 19.5A2.5 2.5 0 016.5 17H20" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z" />
            </svg>
            <p className="mt-3 text-md text-text-secondary">No text detected</p>
            <p className="mt-1 text-sm text-text-secondary">Point camera at text to read it</p>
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
            <span className="text-text-secondary" aria-hidden="true">📝</span>
            Text Detected
          </CardTitle>
          <Badge variant="primary" size="sm">{results.length}</Badge>
        </div>
      </CardHeader>
      <CardContent className="p-0">
        <div className="max-h-64 overflow-y-auto scrollbar-hide">
          {visibleResults.map((result, index) => (
            <React.Fragment key={index}>
              {index > 0 && <Separator className="mx-3 my-1 border-border-on-dark/50" />}
              <div className="px-3 py-3 hover:bg-surface-raised/50 transition-colors group">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1 min-w-0">
                    <p className="text-md text-text-primary font-mono truncate">
                      &ldquo;{result.text}&rdquo;
                    </p>
                    <div className="mt-1.5 flex items-center gap-2 text-xs text-text-secondary">
                      <Badge variant="neutral" size="sm">
                        {Math.round(result.confidence * 100)}%
                      </Badge>
                      {result.bbox && (
                        <span className="text-text-secondary">
                          [{result.bbox[0]}, {result.bbox[1]}]&rarr;[{result.bbox[2]}, {result.bbox[3]}]
                        </span>
                      )}
                    </div>
                  </div>
                  {onSpeak && (
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => onSpeak(result.text)}
                      className="opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0"
                      aria-label={`Read "${result.text}"`}
                    >
                      <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1a1 1 0 011 1v3.343l1.293-1.293a1 1 0 011.414 0l2.007 2.007a1 1 0 010 1.414z" />
                      </svg>
                    </Button>
                  )}
                </div>
              </div>
            </React.Fragment>
          ))}
          {results.length > maxVisible && (
            <div className="px-3 py-2 text-center border-t border-border-on-dark/50">
              <span className="text-xs text-text-secondary">
                +{results.length - maxVisible} more text regions
              </span>
            </div>
          )}
        </div>
        <div className="mt-3 pt-3 border-t border-border-on-dark/50">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onSpeak?.(results.map((r) => r.text).join('. '))}
            disabled={results.length === 0}
            className="w-full"
          >
            <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1a1 1 0 011 1v3.343l1.293-1.293a1 1 0 011.414 0l2.007 2.007a1 1 0 010 1.414z" />
            </svg>
            Read All Text ({results.length})
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}