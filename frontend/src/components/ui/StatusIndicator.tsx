'use client'

import * as React from 'react'
import { cn } from '@/lib/utils'

export interface StatusIndicatorProps extends React.HTMLAttributes<HTMLSpanElement> {
  status: 'online' | 'offline' | 'connecting' | 'warning' | 'emergency'
  size?: 'sm' | 'md' | 'lg'
  label?: string
  showPulse?: boolean
}

const StatusIndicator = React.forwardRef<HTMLSpanElement, StatusIndicatorProps>(
  ({ className, status, size = 'md', label, showPulse = true, children, ...props }, ref) => {
    const sizeClasses = {
      sm: 'status-dot',
      md: 'status-dot-md',
      lg: 'status-dot-lg',
    }

    const labelSizes = {
      sm: 'text-xs',
      md: 'text-xs',
      lg: 'text-sm',
    }

    const statusClasses = {
      online: 'status-online',
      offline: 'status-offline',
      connecting: 'status-connecting',
      warning: 'status-warning',
      emergency: 'status-emergency',
    }

    return (
      <span
        ref={ref}
        className={cn('inline-flex items-center gap-2', className)}
        {...props}
      >
        <span
          className={cn(
            'relative flex-shrink-0 rounded-full',
            sizeClasses[size],
            statusClasses[status]
          )}
          aria-hidden="true"
        >
          {showPulse && status !== 'offline' && (
            <span
              className={cn(
                'absolute inset-0 rounded-full opacity-30 animate-ping',
                status === 'online' && 'bg-status-success',
                status === 'connecting' && 'bg-status-warning',
                status === 'warning' && 'bg-status-warning',
                status === 'emergency' && 'bg-status-danger'
              )}
              aria-hidden="true"
            />
          )}
        </span>
        {(label || children) && (
          <span className={cn('font-medium', labelSizes[size])}>
            {label || children}
          </span>
        )}
      </span>
    )
  }
)
StatusIndicator.displayName = 'StatusIndicator'

export { StatusIndicator }