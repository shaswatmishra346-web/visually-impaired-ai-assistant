'use client'

import { useEffect, useRef, useState, useCallback } from 'react'
import { AppShell } from '@/components/app/AppShell'
import { CameraView, type CameraViewRef } from '@/components/app/CameraView'
import { Inter, JetBrains_Mono } from 'next/font/google'
import { cn } from '@/lib/utils'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-sans',
  display: 'swap',
})

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-mono',
  display: 'swap',
})

export default function AssistiveApp() {
  const webcamRef = useRef<CameraViewRef>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const animationRef = useRef<number>()
  const lastFrameTime = useRef(0)
  const audioRef = useRef<HTMLAudioElement | null>(null)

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
  const [isProcessing, setIsProcessing] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [clientId] = useState(() => 'client_' + Math.random().toString(36).substr(2, 9))
  const [isClient, setIsClient] = useState(false)
  const [autoDescribe, setAutoDescribe] = useState(false)
  const [highContrast, setHighContrast] = useState(false)
  const [lastDescription, setLastDescription] = useState('')

  // Speak text using browser TTS
  const speakText = useCallback((text: string) => {
    if (!isClient) return
    if ('speechSynthesis' in window && text) {
      // Cancel any ongoing speech
      window.speechSynthesis.cancel()
      const utterance = new SpeechSynthesisUtterance(text)
      utterance.rate = 1.1
      utterance.volume = 1
      utterance.pitch = 1
      window.speechSynthesis.speak(utterance)
    }
  }, [isClient])

  // Initialize audio context
  useEffect(() => {
    setIsClient(true)
    if (!audioRef.current) {
      audioRef.current = new Audio()
    }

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
        setIsProcessing(true)
      }
    } catch (err) {
      console.error('Capture error:', err)
    }
  }, [])

  // WebSocket connection
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    // Use the same host but port 8000 for backend
    const backendHost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
      ? 'localhost:8000'
      : `${window.location.hostname}:8000`
    const wsUrl = `${protocol}//${backendHost}/ws/${clientId}`

    console.log('Connecting to:', wsUrl)

    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      console.log('WebSocket connected')
      setIsConnected(true)
      setError('')
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)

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

        // Update scene description and play TTS if new
        if (data.scene_description && data.scene_description !== sceneDescription) {
          setSceneDescription(data.scene_description)
          setLastDescription(data.scene_description)
        }

        setLatency(data.latency_ms || 0)
        setFps(data.fps || 0)
        setIsProcessing(false)
        setIsLoading(false)
      } catch (err) {
        console.error('Message parse error:', err)
      }
    }

    ws.onclose = () => {
      console.log('WebSocket disconnected')
      setIsConnected(false)
      setError('Connection lost. Reconnecting...')
      // Attempt reconnect after 3 seconds
      setTimeout(() => {
        if (wsRef.current?.readyState === WebSocket.CLOSED) {
          window.location.reload()
        }
      }, 3000)
    }

    ws.onerror = (err) => {
      console.error('WebSocket error:', err)
      setError('Connection error. Check if backend is running on port 8000.')
    }

    return () => {
      ws.close()
    }
  }, [clientId, sceneDescription])

  // Auto-describe scene when description changes
  useEffect(() => {
    if (autoDescribe && sceneDescription && sceneDescription !== lastDescription) {
      speakText(sceneDescription)
    }
  }, [sceneDescription, autoDescribe, lastDescription, speakText])

  // Handle emergency alerts (close objects)
  useEffect(() => {
    const closeObjects = detections.filter(d => d.distance < 1.5)
    if (closeObjects.length > 0) {
      const closest = closeObjects.reduce((min, d) => d.distance < min.distance ? d : min)
      speakText(`Warning: ${closest.label} at ${closest.distance.toFixed(1)} meters, ${closest.direction}`)
    }
  }, [detections, speakText])

  const videoConstraints = {
    facingMode: 'environment', // Use back camera on mobile
    width: { ideal: 1280 },
    height: { ideal: 720 },
    frameRate: { ideal: 30, max: 30 }
  }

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

  const handleSpeakDescription = useCallback(() => {
    speakText(sceneDescription || 'No scene description available')
  }, [sceneDescription, speakText])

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
    <div className={cn(`${inter.variable} ${jetbrainsMono.variable} min-h-screen bg-bg-primary flex flex-col`, highContrast && 'high-contrast')}>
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
      />
    </div>
  )
}