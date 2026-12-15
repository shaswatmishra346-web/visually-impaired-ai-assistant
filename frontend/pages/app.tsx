'use client'

import { useEffect, useRef, useState, useCallback } from 'react'
import { AppShell } from '@/components/app/AppShell'
import { type CameraViewRef } from '@/components/app/CameraView'
import { cn } from '@/lib/utils'

// Emergency alert type
interface EmergencyAlert {
  type: 'proximity' | 'approaching'
  label: string
  distance: number
  direction: string
  message: string
  approach_rate?: number
}

interface WSMessage {
  detections?: Array<{
    bbox: [number, number, number, number]
    label: string
    confidence: number
    distance: number
    direction: 'left' | 'center' | 'right'
  }>
  ocr_results?: Array<{
    text: string
    confidence: number
    bbox?: [number, number, number, number]
  }>
  scene_description?: string
  vlm_source?: string
  vlm_fallback?: boolean
  offline_mode?: boolean
  emergency_alerts?: EmergencyAlert[]
  latency_ms?: number
  fps?: number
  error?: string
  type?: string
  message?: string
  timestamp?: number
}

export default function AssistiveApp() {
  console.log('[AssistiveApp] Component mounting on client')
  const webcamRef = useRef<CameraViewRef>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const lastFrameTime = useRef(0)
  const lastEmergencyAlertRef = useRef<string>('')
  const emergencyDebounceRef = useRef<number>(0)

  const [isConnected, setIsConnected] = useState(false)
  const [detections, setDetections] = useState<Array<{
    bbox: [number, number, number, number]
    label: string
    confidence: number
    distance: number
    direction: 'left' | 'center' | 'right'
  }>>([])
  const [ocrResults, setOcrResults] = useState<Array<{
    text: string
    confidence: number
    bbox?: [number, number, number, number]
  }>>([])
  const [sceneDescription, setSceneDescription] = useState('')
  const [error, setError] = useState('')
  const [fps, setFps] = useState(0)
  const [latency, setLatency] = useState(0)
  const [isLoading, setIsLoading] = useState(false)
  const [clientId] = useState(() => 'client_' + Math.random().toString(36).substr(2, 9))
  const [isClient, setIsClient] = useState(false)
  const [autoDescribe, setAutoDescribe] = useState(false)
  const [highContrast, setHighContrast] = useState(false)
  const [lastDescription, setLastDescription] = useState('')
  const [offlineMode, setOfflineMode] = useState(false)
  const [vlmSource, setVlmSource] = useState<string>('unknown')
  const [vlmFallback, setVlmFallback] = useState(false)
  const [emergencyAlerts, setEmergencyAlerts] = useState<EmergencyAlert[]>([])

  // Speak text using browser TTS with emergency priority
  const speakText = useCallback((text: string, isEmergency = false) => {
    if (!isClient) return
    if ('speechSynthesis' in window && text) {
      const synth = window.speechSynthesis

      // For emergency, cancel everything and speak immediately
      if (isEmergency) {
        synth.cancel()
      }

      const utterance = new SpeechSynthesisUtterance(text)
      utterance.rate = isEmergency ? 1.2 : 1.1
      utterance.volume = 1
      utterance.pitch = isEmergency ? 1.1 : 1

      // Add visual indicator for emergency
      if (isEmergency) {
        document.body.classList.add('emergency-speaking')
        setTimeout(() => document.body.classList.remove('emergency-speaking'), 3000)
      }

      synth.speak(utterance)
    }
  }, [isClient])

  // Initialize
  useEffect(() => {
    setIsClient(true)

    // Load saved preferences
    if (typeof window !== 'undefined') {
      const savedAutoDescribe = localStorage.getItem('autoDescribe')
      const savedHighContrast = localStorage.getItem('highContrast')
      if (savedAutoDescribe !== null) setAutoDescribe(savedAutoDescribe === 'true')
      if (savedHighContrast !== null) {
        setHighContrast(savedHighContrast === 'true')
        document.documentElement.classList.toggle('high-contrast', savedHighContrast === 'true')
      }
    }
  }, [])

  // Capture frame from webcam and send via WebSocket
  const captureAndSend = useCallback(() => {
    if (!webcamRef.current || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      return
    }

    const now = performance.now()
    if (now - lastFrameTime.current < 66) { // ~15 FPS max
      return
    }
    lastFrameTime.current = now

    try {
      const imageSrc = webcamRef.current.getScreenshot('image/jpeg', 0.7)
      if (imageSrc) {
        // Remove data URL prefix to get pure base64
        const base64 = imageSrc.replace(/^data:image\/jpeg;base64,/, '')

        // Validate frame size (~500KB limit)
        if (base64.length > 1000000) { // ~1MB base64 = ~750KB decoded
          console.warn('Frame too large, skipping')
          return
        }

        wsRef.current.send(JSON.stringify({ frame: base64 }))
      }
    } catch (err) {
      console.error('Capture error:', err)
    }
  }, [])

  // Message handler extracted for reuse during reconnection
  const handleWSMessage = useCallback((event: MessageEvent) => {
    try {
      const data: WSMessage = JSON.parse(event.data)

      // Handle mode change notifications
      if (data.type === 'mode_change') {
        setOfflineMode(data.offline_mode || false)
        if (data.message) {
          setError(data.message)
          setTimeout(() => setError(''), 5000)
        }
        return
      }

      // Handle ping/pong - respond to server heartbeats
      if (data.type === 'ping') {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(JSON.stringify({ type: 'pong', timestamp: data.timestamp }))
        }
        return
      }
      if (data.type === 'pong') {
        return
      }

      if (data.error) {
        console.error('Server error:', data.error)
        setError(data.error)
        return
      }

      // Update detections with bounding boxes for canvas overlay
      if (data.detections) {
        setDetections(data.detections)
      }

      // Update OCR results
      if (data.ocr_results) {
        setOcrResults(data.ocr_results)
      }

      // Update scene description
      if (data.scene_description && data.scene_description !== sceneDescription) {
        setSceneDescription(data.scene_description)
        setLastDescription(data.scene_description)
      }

      // Update VLM metadata
      if (data.vlm_source) {
        setVlmSource(data.vlm_source)
      }
      if (data.vlm_fallback !== undefined) {
        setVlmFallback(data.vlm_fallback)
      }

      // Handle emergency alerts from backend
      if (data.emergency_alerts && data.emergency_alerts.length > 0) {
        setEmergencyAlerts(data.emergency_alerts)

        // Speak emergency alerts immediately (highest priority)
        for (const alert of data.emergency_alerts) {
          const alertKey = `${alert.type}_${alert.label}_${alert.direction}`
          const now = Date.now()

          // Debounce: don't repeat same alert within 3 seconds
          if (alertKey !== lastEmergencyAlertRef.current || now - emergencyDebounceRef.current > 3000) {
            speakText(alert.message, true)
            lastEmergencyAlertRef.current = alertKey
            emergencyDebounceRef.current = now
          }
        }

        // Clear emergency alerts after 5 seconds
        setTimeout(() => setEmergencyAlerts([]), 5000)
      }

      // Update offline mode
      if (data.offline_mode !== undefined) {
        setOfflineMode(data.offline_mode)
      }

      setLatency(data.latency_ms || 0)
      setFps(data.fps || 0)
      setIsLoading(false)
    } catch (err) {
      console.error('Message parse error:', err)
    }
  }, [sceneDescription, speakText])

  // Create WebSocket connection (reusable for initial connect and reconnect)
  const createWSConnection = useCallback(() => {
    let wsUrl: string

    // Allow override via NEXT_PUBLIC_BACKEND_URL env var (e.g., http://192.168.1.50:8000)
    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL

    if (backendUrl) {
      // Parse host from URL (e.g., "http://192.168.1.50:8000" -> "192.168.1.50:8000")
      try {
        const url = new URL(backendUrl)
        const backendHost = url.host
        // Use correct protocol for WebSocket
        const wsProtocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
        wsUrl = `${wsProtocol}//${backendHost}/ws/${clientId}`
        console.log('Connecting to (from NEXT_PUBLIC_BACKEND_URL):', wsUrl)
      } catch {
        // Fallback to auto-detection
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
        const backendHost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
          ? 'localhost:8000'
          : `${window.location.hostname}:8000`
        wsUrl = `${protocol}//${backendHost}/ws/${clientId}`
        console.log('Connecting to (fallback):', wsUrl)
      }
    } else {
      // Auto-detect: same host as frontend, port 8000
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const backendHost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
        ? 'localhost:8000'
        : `${window.location.hostname}:8000`
      wsUrl = `${protocol}//${backendHost}/ws/${clientId}`
      console.log('Connecting to (auto-detect):', wsUrl)
    }

    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      console.log('WebSocket connected')
      setIsConnected(true)
      setError('')
      setOfflineMode(false)
    }

    ws.onmessage = handleWSMessage

    ws.onclose = (event) => {
      console.log(`WebSocket disconnected (code: ${event.code}, reason: ${event.reason || 'none'})`)
      setIsConnected(false)
      setOfflineMode(true)
      setError('Connection lost. Reconnecting...')

      // Exponential backoff reconnection (max 30 seconds)
      const attemptReconnect = (attempt = 1) => {
        // Check if we should stop reconnecting (component unmounted or manually closed)
        if (wsRef.current && wsRef.current.readyState !== WebSocket.CLOSED) {
          console.log('WebSocket no longer closed, stopping reconnect')
          return
        }

        const delay = Math.min(1000 * Math.pow(2, attempt - 1), 30000)
        console.log(`Reconnection attempt ${attempt} in ${delay}ms`)

        setTimeout(() => {
          // Double-check we still need to reconnect
          if (wsRef.current && wsRef.current.readyState !== WebSocket.CLOSED) {
            return
          }

          const newWs = createWSConnection()

          // Properly set up event handlers for the new connection
          newWs.onclose = (closeEvent) => {
            console.log(`WebSocket disconnected again (code: ${closeEvent.code}, reason: ${closeEvent.reason || 'none'})`)
            setIsConnected(false)
            setOfflineMode(true)
            setError('Connection lost. Reconnecting...')
            attemptReconnect(attempt + 1)
          }
          newWs.onerror = (err) => {
            console.error('WebSocket error:', err)
            setError('Connection error. Check if backend is running on port 8000.')
            // Error will be followed by onclose, which handles reconnection
          }
        }, delay)
      }

      attemptReconnect(1)
    }

    ws.onerror = (err) => {
      console.error('WebSocket error:', err)
      setError('Connection error. Check if backend is running on port 8000.')
      // onclose will fire after this and handle reconnection
    }

    return ws
  }, [clientId, handleWSMessage])

  // WebSocket connection
  useEffect(() => {
    const ws = createWSConnection()

    return () => {
      ws.close()
    }
  }, [createWSConnection])

  // Frame capture loop - captures and sends frames at ~15 FPS when connected
  useEffect(() => {
    let animationFrameId: number
    let lastCaptureTime = 0

    const captureLoop = (timestamp: number) => {
      // Only capture if connected and enough time has passed (~66ms = 15 FPS)
      if (wsRef.current?.readyState === WebSocket.OPEN && timestamp - lastCaptureTime >= 66) {
        lastCaptureTime = timestamp
        captureAndSend()
      }
      animationFrameId = requestAnimationFrame(captureLoop)
    }

    if (wsRef.current?.readyState === WebSocket.OPEN) {
      animationFrameId = requestAnimationFrame(captureLoop)
    }

    return () => {
      if (animationFrameId) {
        cancelAnimationFrame(animationFrameId)
      }
    }
  }, [captureAndSend, isConnected])

  // Auto-describe scene when description changes
  useEffect(() => {
    if (autoDescribe && sceneDescription && sceneDescription !== lastDescription) {
      speakText(sceneDescription)
    }
  }, [sceneDescription, autoDescribe, lastDescription, speakText])

  // Local emergency detection (works offline too)
  useEffect(() => {
    const closeObjects = detections.filter(d => d.distance < 1.0) // Stricter threshold for local
    if (closeObjects.length > 0) {
      const closest = closeObjects.reduce((min, d) => d.distance < min.distance ? d : min)
      const alertKey = `local_${closest.label}_${closest.direction}`
      const now = Date.now()

      if (alertKey !== lastEmergencyAlertRef.current || now - emergencyDebounceRef.current > 3000) {
        speakText(`Warning: ${closest.label} at ${closest.distance.toFixed(1)} meters, ${closest.direction}`, true)
        lastEmergencyAlertRef.current = alertKey
        emergencyDebounceRef.current = now
      }
    }
  }, [detections, speakText])

  // Handler functions
  const handleDescribeScene = useCallback(() => {
    setIsLoading(true)
    // The backend will respond with a new scene description via WebSocket
  }, [])

  const handleAnnounceObjects = useCallback(() => {
    const text = detections.length > 0
      ? detections.map(d => `${d.label} at ${d.distance.toFixed(1)} meters, ${d.direction}`).join('. ')
      : 'No objects detected'
    speakText(text)
  }, [detections, speakText])

  const handleReadText = useCallback(() => {
    const text = ocrResults.length > 0
      ? ocrResults.map(o => o.text).join('. ')
      : 'No text detected'
    speakText(text)
  }, [ocrResults, speakText])

  const handleToggleAutoDescribe = useCallback(() => {
    const newValue = !autoDescribe
    setAutoDescribe(newValue)
    localStorage.setItem('autoDescribe', String(newValue))
  }, [autoDescribe])

  const handleToggleHighContrast = useCallback(() => {
    const newValue = !highContrast
    setHighContrast(newValue)
    localStorage.setItem('highContrast', String(newValue))
    document.documentElement.classList.toggle('high-contrast', newValue)
  }, [highContrast])

  return (
    <div className={cn(`min-h-screen bg-bg-primary flex flex-col`, highContrast && 'high-contrast', offlineMode && 'offline-mode')}>
      <AppShell
        isConnected={isConnected}
        detections={detections}
        ocrResults={ocrResults}
        sceneDescription={sceneDescription}
        isLoading={isLoading}
        fps={fps}
        latency={latency}
        error={error}
        onSpeak={speakText}
        onDescribeScene={handleDescribeScene}
        onAnnounceObjects={handleAnnounceObjects}
        onReadText={handleReadText}
        onToggleAutoDescribe={handleToggleAutoDescribe}
        onToggleHighContrast={handleToggleHighContrast}
        autoDescribe={autoDescribe}
        highContrast={highContrast}
        offlineMode={offlineMode}
        vlmSource={vlmSource}
        vlmFallback={vlmFallback}
        emergencyAlerts={emergencyAlerts}
        cameraRef={webcamRef as React.RefObject<CameraViewRef>}
      />
    </div>
  )
}