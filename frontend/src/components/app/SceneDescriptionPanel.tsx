'use client'

import * as React from 'react'
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'

export interface SceneDescriptionPanelProps {
  description: string
  isLoading?: boolean
// eslint-disable-next-line no-unused-vars
  onSpeak?: (_text: string) => void
  onDescribe?: () => void
  className?: string
}

export function SceneDescriptionPanel({
  description,
  isLoading = false,
  onSpeak,
  onDescribe,
  className,
}: SceneDescriptionPanelProps) {
  const [isSpeaking, setIsSpeaking] = React.useState(false)

  const handleSpeak = React.useCallback(() => {
    if (description && onSpeak) {
      setIsSpeaking(true)
      onSpeak(description)
      setTimeout(() => setIsSpeaking(false), 2000)
    }
  }, [description, onSpeak])

  return (
    <Card variant="elevated" padding="md" className={className}>
      <CardHeader>
        <div className="flex items-center justify-between flex-wrap gap-2">
          <CardTitle className="flex items-center gap-2">
            <span className="text-text-secondary" aria-hidden="true">🎯</span>
            Scene Description
          </CardTitle>
          {isLoading && (
            <Badge variant="primary" size="sm" dot>
              Analyzing...
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="min-h-[80px]">
          {isLoading ? (
            <div className="space-y-3 animate-pulse-subtle" aria-hidden="true">
              <div className="h-4 w-3/4 bg-border-on-dark/30 rounded" />
              <div className="h-4 w-full bg-border-on-dark/30 rounded" />
              <div className="h-4 w-5/6 bg-border-on-dark/30 rounded" />
              <div className="h-4 w-2/3 bg-border-on-dark/30 rounded" />
            </div>
          ) : description ? (
            <p className="text-md text-text-primary leading-relaxed animate-slide-up">{description}</p>
          ) : (
            <div className="text-center py-6 text-text-secondary">
              <svg className="mx-auto h-10 w-10" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
              <p className="mt-3 text-md">No description available</p>
              <p className="mt-1 text-sm">Tap "Describe Scene" to analyze</p>
            </div>
          )}
        </div>
      </CardContent>
      <CardFooter className="flex-wrap gap-2">
        <Button
          variant={description ? 'primary' : 'outline'}
          size="sm"
          onClick={handleSpeak}
          disabled={!description || isSpeaking}
          className="flex-1 sm:flex-none"
        >
          {isSpeaking ? (
            <>
              <svg className="h-4 w-4 animate-spin" fill="none" viewBox="0 0 24 24" aria-hidden="true">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Speaking...
            </>
          ) : (
            <>
              <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1a1 1 0 011 1v3.343l1.293-1.293a1 1 0 011.414 0l2.007 2.007a1 1 0 010 1.414z" />
              </svg>
              Speak Description
            </>
          )}
        </Button>
        {onDescribe && (
          <Button
            variant="secondary"
            size="sm"
            onClick={onDescribe}
            disabled={isLoading}
            className="flex-1 sm:flex-none"
          >
            <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            Describe Scene
          </Button>
        )}
      </CardFooter>
    </Card>
  )
}