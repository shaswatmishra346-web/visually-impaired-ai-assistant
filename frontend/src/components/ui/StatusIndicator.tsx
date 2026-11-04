'use client'

import * as React from 'react'
import { cn } from '@/lib/utils'

export interface StatusIndicatorProps extends React.HTMLAttributes<HTMLSpanElement> {
  status: 'online' | 'offline' | 'connecting' | 'warning'
  size?: 'sm' | 'md' | 'lg'
  label?: string
  showPulse?: boolean
}

const StatusIndicator = React.forwardRef<HTMLSpanElement, StatusIndicatorProps>(
  ({ className, status, size = 'md', label, showPulse = true, children, ...props }, ref) => {
    const sizeClasses = {
      sm: 'h-1.5 w-1.5',
      md: 'h-2 w-2',
      lg: 'h-3 w-3',
    }

    const labelSizes = {
      sm: 'text-caption',
      md: 'text-body-xs',
      lg: 'text-body-sm',
    }

    const statusClasses = {
      online: 'bg-success-500',
      offline: 'bg-danger-500',
      connecting: 'bg-warning-500',
      warning: 'bg-warning-500',
    }

    const pulseClasses = {
      online: showPulse ? 'animate-pulse-soft' : '',
      offline: '',
      connecting: 'animate-pulse-soft',
      warning: 'animate-bounce-soft',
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
            statusClasses[status],
            pulseClasses[status]
          )}
          aria-hidden="true"
        >
          {showPulse && status !== 'offline' && (
            <span
              className={cn(
                'absolute inset-0 rounded-full opacity-30 animate-ping',
                status === 'online' && 'bg-success-500',
                status === 'connecting' && 'bg-warning-500',
                status === 'warning' && 'bg-warning-500'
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