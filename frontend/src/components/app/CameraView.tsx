'use client'

import * as React from 'react'
import Webcam from 'react-webcam'
import { cn } from '@/lib/utils'

export interface CameraViewRef {
  getScreenshot: (format?: string, quality?: number) => string | null
  getVideoElement: () => HTMLVideoElement | null
}

export interface CameraViewProps {
  ref?: React.RefObject<CameraViewRef | null>
  videoConstraints?: MediaTrackConstraints
  mirrored?: boolean
  screenshotFormat?: 'image/jpeg' | 'image/png' | 'image/webp'
  screenshotQuality?: number
  className?: string
  onError?: (error: Error) => void
  onLoad?: () => void
}

export const CameraView = React.forwardRef<CameraViewRef, CameraViewProps>(
  (
    {
      videoConstraints = {
        facingMode: 'environment',
        width: { ideal: 1280 },
        height: { ideal: 720 },
        frameRate: { ideal: 30, max: 30 },
      },
      mirrored = false,
      screenshotFormat = 'image/jpeg',
      screenshotQuality = 0.8,
      className,
      onError,
      onLoad,
      ...props
    },
    ref
  ) => {
    const [hasError, setHasError] = React.useState(false)
    const [isLoaded, setIsLoaded] = React.useState(false)
    const videoRef = React.useRef<HTMLVideoElement>(null)
    const webcamRef = React.useRef<Webcam>(null)

    React.useImperativeHandle(ref, () => ({
      getScreenshot: (format?: string, quality?: number) => {
        if (!videoRef.current) return null
        const canvas = document.createElement('canvas')
        canvas.width = videoRef.current.videoWidth
        canvas.height = videoRef.current.videoHeight
        const ctx = canvas.getContext('2d')
        if (!ctx) return null
        if (mirrored) {
          ctx.translate(canvas.width, 0)
          ctx.scale(-1, 1)
        }
        ctx.drawImage(videoRef.current, 0, 0)
        return canvas.toDataURL(format || screenshotFormat, quality || screenshotQuality)
      },
      getVideoElement: () => videoRef.current,
    }))

    const handleError = React.useCallback((error: React.SyntheticEvent<HTMLVideoElement>) => {
      setHasError(true)
      onError?.(new Error('Camera access denied or unavailable'))
    }, [onError])

    const handleLoad = React.useCallback(() => {
      setIsLoaded(true)
      onLoad?.()
    }, [onLoad])

    if (hasError) {
      return (
        <div className={cn('relative flex items-center justify-center bg-surface-900/50 border border-border-subtle rounded-2xl', className)}>
          <div className="text-center p-8">
            <svg className="mx-auto h-12 w-12 text-text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
            </svg>
            <h3 className="mt-4 text-heading-sm text-text-primary">Camera Unavailable</h3>
            <p className="mt-2 text-body-sm text-text-muted">Please grant camera permissions to use this feature</p>
          </div>
        </div>
      )
    }

    return (
      <div className={cn('relative overflow-hidden bg-black', className)}>
        <Webcam
          ref={webcamRef}
          videoConstraints={videoConstraints}
          mirrored={mirrored}
          screenshotFormat={screenshotFormat}
          screenshotQuality={screenshotQuality}
          onError={handleError}
          onLoad={handleLoad}
          className={cn(
            'w-full h-full object-cover transition-opacity duration-300',
            isLoaded ? 'opacity-100' : 'opacity-0'
          )}
          style={{
            transform: mirrored ? 'scaleX(-1)' : 'none',
          }}
          {...props}
        />
        {!isLoaded && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/50 backdrop-blur-sm z-10">
            <div className="text-center p-6">
              <div className="mx-auto h-8 w-8 animate-spin rounded-full border-2 border-border-subtle border-t-brand-500" aria-hidden="true" />
              <p className="mt-3 text-body-sm text-text-muted">Initializing camera...</p>
            </div>
          </div>
        )}
      </div>
    )
  }
)
CameraView.displayName = 'CameraView'

export default CameraView