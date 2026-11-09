'use client'

import * as React from 'react'
import { CameraView, type CameraViewRef } from './CameraView'
import { DetectionList } from './DetectionList'
import { SceneDescriptionPanel } from './SceneDescriptionPanel'
import { OCRPanel } from './OCRPanel'
import { StatsBar } from './StatsBar'
import { Button } from '@/components/ui/Button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Switch } from '@/components/ui/Switch'
import { Separator } from '@/components/ui/Separator'
import { cn } from '@/lib/utils'

export interface AppShellProps {
  isConnected: boolean
  detections: Array<{
    bbox: [number, number, number, number]
    label: string
    confidence: number
    distance: number
    direction: 'left' | 'center' | 'right'
  }>
  ocrResults: Array<{
    text: string
    confidence: number
    bbox?: [number, number, number, number]
  }>
  sceneDescription: string
  isLoading: boolean
  fps: number
  latency: number
  error?: string
  onSpeak: (text: string) => void
  onDescribeScene: () => void
  onAnnounceObjects: () => void
  onReadText: () => void
  onToggleAutoDescribe: () => void
  onToggleHighContrast: () => void
  autoDescribe: boolean
  highContrast: boolean
  offlineMode: boolean
  vlmSource: string
  vlmFallback: boolean
  emergencyAlerts: Array<{
    type: 'proximity' | 'approaching'
    label: string
    distance: number
    direction: string
    message: string
    approach_rate?: number
  }>
}

export function AppShell({
  isConnected,
  detections,
  ocrResults,
  sceneDescription,
  isLoading,
  fps,
  latency,
  error,
  onSpeak,
  onDescribeScene,
  onAnnounceObjects,
  onReadText,
  onToggleAutoDescribe,
  onToggleHighContrast,
  autoDescribe,
  highContrast,
  offlineMode,
  vlmSource,
  vlmFallback,
  emergencyAlerts,
}: AppShellProps) {
  const [showControls, setShowControls] = React.useState(true)

  // Combine backend emergency alerts with local detection-based emergencies
  const emergencyDetections = detections.filter((d) => d.distance < 1.5)
  const hasEmergency = emergencyDetections.length > 0 || emergencyAlerts.length > 0

  const cameraRef = React.useRef<CameraViewRef>(null)

  return (
    <div className={cn('min-h-screen bg-bg-primary flex flex-col', highContrast && 'high-contrast')}>
      {/* Emergency Banner - Backend alerts take priority */}
      {emergencyAlerts.length > 0 && (
        <div
          className="fixed top-0 left-0 right-0 z-50 bg-danger-600 px-4 py-2 text-center animate-pulse-soft"
          role="alert"
          aria-live="assertive"
        >
          <div className="max-w-4xl mx-auto flex items-center justify-center gap-2">
            <svg className="h-5 w-5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
            <span className="text-body-sm font-medium text-white">
              {emergencyAlerts.map((a) => a.message).join('; ')}
            </span>
          </div>
        </div>
      )}
      {/* Local Emergency Banner (fallback when no backend alerts) */}
      {emergencyAlerts.length === 0 && emergencyDetections.length > 0 && (
        <div
          className="fixed top-0 left-0 right-0 z-50 bg-danger-600 px-4 py-2 text-center animate-pulse-soft"
          role="alert"
          aria-live="assertive"
        >
          <div className="max-w-4xl mx-auto flex items-center justify-center gap-2">
            <svg className="h-5 w-5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
            <span className="text-body-sm font-medium text-white">
              {emergencyDetections.map((d) => `${d.label} at ${d.distance.toFixed(1)}m ${d.direction}`).join(', ')}
            </span>
          </div>
        </div>
      )}

      {/* Stats Bar */}
      <StatsBar
        isConnected={isConnected}
        fps={fps}
        latency={latency}
        detectionCount={detections.length}
        ocrCount={ocrResults.length}
        error={error}
      />

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Camera View - Full width on mobile, left side on desktop */}
        <div className="relative flex-1 w-full lg:w-1/2 min-h-0">
          <CameraView
            ref={cameraRef}
            videoConstraints={{
              facingMode: 'environment',
              width: { ideal: 1280 },
              height: { ideal: 720 },
              frameRate: { ideal: 30, max: 30 },
            }}
            className="w-full h-full"
          />

          {/* Camera Overlay Controls */}
          <div className="absolute inset-0 pointer-events-none flex items-end justify-between p-4 lg:p-6">
            {/* Left: Connection Status */}
            <div className="pointer-events-auto flex flex-col gap-2">
              <div className="flex items-center gap-2 flex-wrap">
                <Badge
                  variant={isConnected ? (offlineMode ? 'warning' : 'success') : 'danger'}
                  size="sm"
                  dot
                  className="bg-black/60 backdrop-blur-sm"
                >
                  {offlineMode ? 'Offline Mode' : isConnected ? 'Live' : 'Offline'}
                </Badge>
                {isLoading && (
                  <Badge variant="primary" size="sm" dot className="bg-black/60 backdrop-blur-sm">
                    Processing
                  </Badge>
                )}
                {/* VLM Source Indicator */}
                {vlmSource !== 'unknown' && (
                  <Badge
                    variant={vlmFallback ? 'warning' : 'primary'}
                    size="sm"
                    className="bg-black/60 backdrop-blur-sm"
                  >
                    {vlmSource === 'blip' ? 'AI' : vlmSource === 'template' ? 'Template' : 'Static'}
                    {vlmFallback && ' (fallback)'}
                  </Badge>
                )}
              </div>
              {/* Offline Mode Banner */}
              {offlineMode && (
                <div className="flex items-center gap-2 text-xs text-warning-400 bg-warning-900/30 px-2 py-1 rounded">
                  <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 5.636l-3.536 3.536m0 5.656l3.536 3.536M9.172 9.172L5.636 5.636m3.536 9.192l-3.536 3.536M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-5 0a4 4 0 11-8 0 4 4 0 018 0z" />
                  </svg>
                  <span>Safety features active locally</span>
                </div>
              )}
            </div>

            {/* Right: Quick Actions */}
            <div className="pointer-events-auto flex flex-col gap-2 items-end">
              <Button
                variant="ghost"
                size="icon"
                onClick={onDescribeScene}
                disabled={isLoading}
                className="bg-black/60 backdrop-blur-sm hover:bg-brand-500/20 text-white"
                aria-label="Describe scene"
              >
                <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                </svg>
              </Button>
              <Button
                variant="ghost"
                size="icon"
                onClick={onAnnounceObjects}
                disabled={detections.length === 0}
                className="bg-black/60 backdrop-blur-sm hover:bg-brand-500/20 text-white"
                aria-label="Announce objects"
              >
                <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
              </Button>
            </div>
          </div>
        </div>

        {/* Side Panel - Right side on desktop, bottom on mobile */}
        <div className={cn(
          'w-full lg:w-1/2 flex flex-col',
          'lg:border-l lg:border-border-subtle'
        )}>
          {/* Scrollable Panels */}
          <div className="flex-1 overflow-y-auto p-4 lg:p-6 space-y-4">
            {/* Scene Description */}
            <SceneDescriptionPanel
              description={sceneDescription}
              isLoading={isLoading}
              onSpeak={onSpeak}
              onDescribe={onDescribeScene}
            />

            {/* Detections */}
            <DetectionList
              detections={detections}
              onSpeak={onSpeak}
            />

            {/* OCR Results */}
            <OCRPanel
              results={ocrResults}
              onSpeak={onSpeak}
            />
          </div>

          {/* Bottom Controls */}
          <div className="p-4 lg:p-6 border-t border-border-subtle bg-bg-secondary/50 backdrop-blur-xl">
            <div className="max-w-md mx-auto space-y-3">
              {/* Quick Action Buttons */}
              <div className="grid grid-cols-3 gap-2">
                <Button
                  variant="primary"
                  size="sm"
                  onClick={onDescribeScene}
                  disabled={isLoading}
                  className="h-12"
                >
                  <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                  <span className="hidden sm:inline">Describe</span>
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={onAnnounceObjects}
                  disabled={detections.length === 0}
                  className="h-12"
                >
                  <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                  <span className="hidden sm:inline">Objects</span>
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={onReadText}
                  disabled={ocrResults.length === 0}
                  className="h-12"
                >
                  <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 19.5A2.5 2.5 0 016.5 17H20" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z" />
                  </svg>
                  <span className="hidden sm:inline">Read Text</span>
                </Button>
              </div>

              {/* Settings Toggles */}
              <Separator className="my-2" />
              <div className="grid grid-cols-2 gap-4">
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-body-sm text-text-secondary">Auto Describe</span>
                  <Switch
                    checked={autoDescribe}
                    onCheckedChange={onToggleAutoDescribe}
                    aria-label="Auto describe scene"
                  />
                </label>
                <label className="flex items-center justify-between cursor-pointer">
                  <span className="text-body-sm text-text-secondary">High Contrast</span>
                  <Switch
                    checked={highContrast}
                    onCheckedChange={onToggleHighContrast}
                    aria-label="High contrast mode"
                  />
                </label>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}