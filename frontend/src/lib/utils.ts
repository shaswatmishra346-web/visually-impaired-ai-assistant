import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDistance(meters: number): string {
  if (meters < 1) {
    return `${Math.round(meters * 100)} cm`
  }
  if (meters < 10) {
    return `${meters.toFixed(1)} m`
  }
  return `${Math.round(meters)} m`
}

export function formatConfidence(confidence: number): string {
  return `${Math.round(confidence * 100)}%`
}

export function getDistanceColor(distance: number): string {
  if (distance < 1.5) return 'danger'
  if (distance < 3) return 'warning'
  return 'success'
}

export function getDistanceLabel(distance: number): string {
  if (distance < 1.5) return 'Very Close'
  if (distance < 3) return 'Nearby'
  if (distance < 5) return 'Moderate'
  return 'Far'
}

// eslint-disable-next-line no-unused-vars
export function debounce<T extends (...args: unknown[]) => unknown>(
  fn: T,
  delay: number
  // eslint-disable-next-line no-unused-vars
): (...args: Parameters<T>) => void {
  let timeoutId: ReturnType<typeof setTimeout>
  return (...args: Parameters<T>) => {
    clearTimeout(timeoutId)
    timeoutId = setTimeout(() => fn(...args), delay)
  }
}

// eslint-disable-next-line no-unused-vars
export function throttle<T extends (...args: unknown[]) => unknown>(
  fn: T,
  limit: number
  // eslint-disable-next-line no-unused-vars
): (...args: Parameters<T>) => void {
  let inThrottle = false
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      fn(...args)
      inThrottle = true
      setTimeout(() => (inThrottle = false), limit)
    }
  }
}

export function generateId(prefix = 'id'): string {
  return `${prefix}_${Math.random().toString(36).substring(2, 11)}`
}

export function clamp(value: number, min: number, max: number): number {
  return Math.min(Math.max(value, min), max)
}

export function lerp(start: number, end: number, factor: number): number {
  return start + (end - start) * factor
}

export function formatTime(ms: number): string {
  if (ms < 1000) return `${ms}ms`
  return `${(ms / 1000).toFixed(1)}s`
}

export function formatFPS(fps: number): string {
  return fps.toFixed(1)
}

export function getInitials(name: string): string {
  return name
    .split(' ')
    .map((part) => part[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
}

export function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

export function randomBetween(min: number, max: number): number {
  return Math.random() * (max - min) + min
}