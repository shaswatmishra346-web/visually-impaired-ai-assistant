'use client'

import * as React from 'react'
import Webcam from 'react-webcam'
import { cn } from '@/lib/utils'

export interface CameraViewRef {
  // eslint-disable-next-line no-unused-vars
  getScreenshot: (_format?: string, _quality?: number) => string | null
  getVideoElement: () => HTMLVideoElement | null
  requestPermission: () => Promise<boolean>
}

export interface CameraViewProps {
  ref?: React.RefObject<CameraViewRef | null>
  videoConstraints?: MediaTrackConstraints
  mirrored?: boolean
  screenshotFormat?: 'image/jpeg' | 'image/png' | 'image/webp'
  screenshotQuality?: number
  className?: string
// eslint-disable-next-line no-unused-vars
  onError?: (_error: Error) => void
  onLoad?: () => void
}

// Detect if we're on a mobile device (has touch screen, small screen, or mobile user agent)
const isMobileDevice = (): boolean => {
  if (typeof window === 'undefined') return false
  return (
    'ontouchstart' in window ||
    navigator.maxTouchPoints > 0 ||
    /Mobi|Android|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent) ||
    window.innerWidth < 768
  )
}

// Get default video constraints based on device type
const getDefaultVideoConstraints = (): MediaTrackConstraints => {
  const mobile = isMobileDevice()
  return {
    // On mobile, prefer back (environment) camera; on desktop, use front (user) camera directly
    facingMode: mobile ? { ideal: 'environment' } : 'user',
    width: { ideal: 1280, max: 1920 },
    height: { ideal: 720, max: 1080 },
    frameRate: { ideal: 30, max: 30 },
  }
}

// Get progressive fallback constraints (tried in order)
const getFallbackConstraintsList = (): MediaTrackConstraints[] => {
  const mobile = isMobileDevice()
  return [
    // First fallback: lower resolution, same facing mode
    {
      facingMode: mobile ? { ideal: 'environment' } : 'user',
      width: { ideal: 640, max: 1280 },
      height: { ideal: 480, max: 720 },
      frameRate: { ideal: 15, max: 30 },
    },
    // Second fallback: any camera, lower resolution
    {
      facingMode: 'user',
      width: { ideal: 640, max: 1280 },
      height: { ideal: 480, max: 720 },
      frameRate: { ideal: 15, max: 30 },
    },
    // Third fallback: minimal constraints
    {
      width: { ideal: 320, max: 640 },
      height: { ideal: 240, max: 480 },
      frameRate: { ideal: 10, max: 15 },
    },
  ]
}

// Progressive fallback constraint index tracker
const useProgressiveConstraints = (initialConstraints: MediaTrackConstraints) => {
  const [constraints, setConstraints] = React.useState<MediaTrackConstraints>(initialConstraints)
  const [fallbackIndex, setFallbackIndex] = React.useState(0)
  const fallbackList = getFallbackConstraintsList()

  const tryNextFallback = React.useCallback((): MediaTrackConstraints | null => {
    if (fallbackIndex < fallbackList.length) {
      const nextConstraints = fallbackList[fallbackIndex]
      setFallbackIndex(prev => prev + 1)
      setConstraints(nextConstraints)
      return nextConstraints
    }
    return null
  }, [fallbackIndex, fallbackList])

  const resetConstraints = React.useCallback(() => {
    setConstraints(initialConstraints)
    setFallbackIndex(0)
  }, [initialConstraints])

  return { constraints, tryNextFallback, resetConstraints, hasMoreFallbacks: fallbackIndex < fallbackList.length }
}

export const CameraView = React.forwardRef<CameraViewRef, CameraViewProps>(
  (
    {
      videoConstraints = getDefaultVideoConstraints(),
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
    const [errorMessage, setErrorMessage] = React.useState<string | null>(null)
    const [showPermissionPrompt, setShowPermissionPrompt] = React.useState(false)
    const [isRequestingPermission, setIsRequestingPermission] = React.useState(false)
    const [showHTTPSWarning, setShowHTTPSWarning] = React.useState(false)
    const { constraints, tryNextFallback, resetConstraints, hasMoreFallbacks } = useProgressiveConstraints(videoConstraints)
    const webcamRef = React.useRef<Webcam>(null)

    // Check for secure context (HTTPS or localhost) - required for camera access
    React.useEffect(() => {
      if (typeof window !== 'undefined') {
        const secure = window.isSecureContext
        if (!secure) {
          setShowHTTPSWarning(true)
          setErrorMessage(
            'Camera requires HTTPS. Please access this site via HTTPS or use localhost. ' +
            'For local network access, use a reverse proxy with SSL (e.g., ngrok, cloudflared).'
          )
        }
      }
    }, [])

    // Get the actual video element from the Webcam component
    const getVideoElement = React.useCallback((): HTMLVideoElement | null => {
      return webcamRef.current?.video || null
    }, [])

    // Request camera permission explicitly
    const requestPermission = React.useCallback(async (): Promise<boolean> => {
      if (typeof navigator === 'undefined' || !navigator.mediaDevices) {
        setErrorMessage('Camera API not available in this browser')
        return false
      }

      // Check secure context before requesting
      if (typeof window !== 'undefined' && !window.isSecureContext) {
        setErrorMessage(
          'Camera requires HTTPS. Please access this site via HTTPS or use localhost. ' +
          'For local network access, use a reverse proxy with SSL (e.g., ngrok, cloudflared).'
        )
        setShowHTTPSWarning(true)
        return false
      }

      setIsRequestingPermission(true)
      setErrorMessage(null)

      try {
        // Try to get user media with simplified constraints first
        const stream = await navigator.mediaDevices.getUserMedia({
          video: getFallbackConstraintsList()[0], // Use first fallback (lowest requirement)
        })
        // Stop the test stream immediately
        stream.getTracks().forEach(track => track.stop())
        return true
      } catch (err) {
        console.error('Camera permission request failed:', err)
        const error = err as Error & { name?: string }
        if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
          setErrorMessage('Camera access denied. Please enable camera permissions in your browser settings and click "Retry".')
        } else if (error.name === 'NotFoundError') {
          setErrorMessage('No camera found. Please connect a camera and try again.')
        } else if (error.name === 'NotReadableError') {
          setErrorMessage('Camera is in use by another application. Please close other apps using the camera.')
        } else if (error.name === 'OverconstrainedError') {
          setErrorMessage('Camera constraints not supported. Trying fallback settings...')
          // Try next fallback
          tryNextFallback()
        } else {
          setErrorMessage(`Camera error: ${error.message}`)
        }
        return false
      } finally {
        setIsRequestingPermission(false)
      }
    }, [tryNextFallback])

    React.useImperativeHandle(ref, () => ({
      getScreenshot: (format?: string, quality?: number) => {
        const video = getVideoElement()
        if (!video) return null
        const canvas = document.createElement('canvas')
        canvas.width = video.videoWidth
        canvas.height = video.videoHeight
        const ctx = canvas.getContext('2d')
        if (!ctx) return null
        if (mirrored) {
          ctx.translate(canvas.width, 0)
          ctx.scale(-1, 1)
        }
        ctx.drawImage(video, 0, 0)
        return canvas.toDataURL(format || screenshotFormat, quality || screenshotQuality)
      },
      getVideoElement,
      requestPermission,
    }))

    // eslint-disable-next-line no-unused-vars
    const handleError = React.useCallback((_error: React.SyntheticEvent<HTMLVideoElement>) => {
      setHasError(true)
      const err = new Error('Camera access denied or unavailable')

      // Try to get more specific error from the video element
      const videoEl = getVideoElement()
      if (videoEl && videoEl.error) {
        const mediaError = videoEl.error
        // MediaError uses numeric codes, not names
        switch (mediaError.code) {
          case MediaError.MEDIA_ERR_ABORTED:
            setErrorMessage('Camera access was aborted. Please try again.')
            break
          case MediaError.MEDIA_ERR_NETWORK:
            setErrorMessage('Network error occurred while accessing camera.')
            break
          case MediaError.MEDIA_ERR_DECODE:
            setErrorMessage('Camera stream could not be decoded. Trying fallback settings...')
            const nextConstraints = tryNextFallback()
            if (nextConstraints) {
              setHasError(false)
              return
            }
            break
          case MediaError.MEDIA_ERR_SRC_NOT_SUPPORTED:
            setErrorMessage('Camera format not supported. Trying fallback settings...')
            const fallbackConstraints = tryNextFallback()
            if (fallbackConstraints) {
              setHasError(false)
              return
            }
            break
          default:
            setErrorMessage('Camera access denied. Please grant camera permissions in your browser settings.')
        }
      } else {
        setErrorMessage('Camera access denied. Please grant camera permissions in your browser settings.')
      }
      onError?.(err)
    }, [getVideoElement, onError, tryNextFallback])

    const handleLoad = React.useCallback(() => {
      setIsLoaded(true)
      setErrorMessage(null)
      setShowPermissionPrompt(false)
      onLoad?.()
    }, [onLoad])

    // Handle case where camera takes too long to initialize
    React.useEffect(() => {
      if (isLoaded || hasError || showHTTPSWarning) return
      const timer = setTimeout(() => {
        if (!isLoaded && !hasError && !isRequestingPermission && !showHTTPSWarning) {
          // Try fallback constraints before showing permission prompt
          const nextConstraints = tryNextFallback()
          if (!nextConstraints) {
            setErrorMessage('Camera is taking too long to start. Please check permissions.')
            setShowPermissionPrompt(true)
          }
        }
      }, 5000)
      return () => clearTimeout(timer)
    }, [isLoaded, hasError, isRequestingPermission, showHTTPSWarning, tryNextFallback])

    // Auto-request permission on mount
    React.useEffect(() => {
      if (!isLoaded && !hasError && !showPermissionPrompt && !showHTTPSWarning) {
        requestPermission().then(granted => {
          if (granted && !isLoaded) {
            // Permission granted, Webcam should now work
            setErrorMessage(null)
          } else if (!granted) {
            setShowPermissionPrompt(true)
          }
        })
      }
    }, [requestPermission, isLoaded, hasError, showPermissionPrompt, showHTTPSWarning])

    const handleRetry = React.useCallback(() => {
      setHasError(false)
      setIsLoaded(false)
      setErrorMessage(null)
      setShowPermissionPrompt(false)
      setShowHTTPSWarning(false)
      // Reset constraints to initial and try again
      resetConstraints()
      requestPermission()
    }, [requestPermission, resetConstraints])

    const handlePermissionClick = React.useCallback(() => {
      setShowPermissionPrompt(false)
      requestPermission()
    }, [requestPermission])

    // Show HTTPS warning
    if (showHTTPSWarning) {
      return (
        <div className={cn('relative flex items-center justify-center bg-surface-900/50 border border-border-subtle rounded-2xl', className)}>
          <div className="text-center p-8">
            <svg className="mx-auto h-12 w-12 text-status-warning" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            <h3 className="mt-4 text-heading-sm text-text-primary">HTTPS Required for Camera</h3>
            <p className="mt-2 text-body-sm text-text-muted max-w-xs mx-auto">
              {errorMessage}
            </p>
            <div className="mt-4 p-3 bg-surface-base/50 rounded-lg text-left text-xs text-text-muted">
              <p className="font-medium mb-1">Quick fixes:</p>
              <ul className="list-disc list-inside space-y-1">
                <li>Use <code>localhost:3000</code> instead of IP address</li>
                <li>Use <a href="https://ngrok.com" target="_blank" rel="noopener noreferrer" className="underline">ngrok</a> for HTTPS tunnel</li>
                <li>Use <a href="https://github.com/cloudflare/cloudflared" target="_blank" rel="noopener noreferrer" className="underline">cloudflared</a> tunnel</li>
                <li>Configure SSL certificates for your local IP</li>
              </ul>
            </div>
            <button
              onClick={handleRetry}
              className="mt-4 px-4 py-2 bg-surface-muted text-surface-strong rounded-lg hover:brightness-110"
              disabled={isRequestingPermission}
            >
              {isRequestingPermission ? 'Checking...' : 'Retry'}
            </button>
          </div>
        </div>
      )
    }

    if (hasError) {
      return (
        <div className={cn('relative flex items-center justify-center bg-surface-900/50 border border-border-subtle rounded-2xl', className)}>
          <div className="text-center p-8">
            <svg className="mx-auto h-12 w-12 text-text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
            </svg>
            <h3 className="mt-4 text-heading-sm text-text-primary">Camera Unavailable</h3>
            <p className="mt-2 text-body-sm text-text-muted">{errorMessage || 'Please grant camera permissions to use this feature'}</p>
            {hasMoreFallbacks && (
              <button
                onClick={() => {
                  tryNextFallback()
                  setHasError(false)
                  setIsLoaded(false)
                }}
                className="mt-4 px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:brightness-110"
                disabled={isRequestingPermission}
              >
                Try Fallback Settings
              </button>
            )}
            <button
              onClick={handleRetry}
              className="mt-4 px-4 py-2 bg-surface-muted text-surface-strong rounded-lg hover:brightness-110 ml-2"
              disabled={isRequestingPermission}
            >
              {isRequestingPermission ? 'Requesting...' : 'Retry'}
            </button>
          </div>
        </div>
      )
    }

    if (showPermissionPrompt) {
      return (
        <div className={cn('relative flex items-center justify-center bg-surface-900/50 border border-border-subtle rounded-2xl', className)}>
          <div className="text-center p-8">
            <svg className="mx-auto h-12 w-12 text-text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
            <h3 className="mt-4 text-heading-sm text-text-primary">Camera Permission Required</h3>
            <p className="mt-2 text-body-sm text-text-muted max-w-xs mx-auto">
              This app needs camera access to provide visual assistance. Please click "Allow" when prompted by your browser.
            </p>
            <button
              onClick={handlePermissionClick}
              className="mt-4 px-6 py-2 bg-primary text-primary-foreground rounded-lg hover:brightness-110 disabled:opacity-50"
              disabled={isRequestingPermission}
            >
              {isRequestingPermission ? 'Requesting Permission...' : 'Allow Camera Access'}
            </button>
            <p className="mt-3 text-xs text-text-muted">
              If you blocked camera access, check your browser's address bar for a camera icon
            </p>
          </div>
        </div>
      )
    }

    return (
      <div className={cn('relative overflow-hidden bg-black', className)}>
        <Webcam
          ref={webcamRef}
          videoConstraints={constraints}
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
              <div className="mx-auto h-8 w-8 animate-spin rounded-full border-2 border-border-subtle border-t-surface-muted" aria-hidden="true" />
              <p className="mt-3 text-body-sm text-text-muted">
                {errorMessage || 'Initializing camera...'}
              </p>
            </div>
          </div>
        )}
      </div>
    )
  }
)
CameraView.displayName = 'CameraView'

export default CameraView