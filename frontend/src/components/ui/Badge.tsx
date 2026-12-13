'use client'

import * as React from 'react'
import { cn } from '@/lib/utils'

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'primary' | 'success' | 'warning' | 'danger' | 'neutral'
  size?: 'sm' | 'md' | 'lg'
  dot?: boolean
  dotColor?: string
}

const Badge = React.forwardRef<HTMLSpanElement, BadgeProps>(
  ({ className, variant = 'neutral', size = 'md', dot = false, dotColor, children, ...props }, ref) => {
    const variantClasses = {
      primary: 'badge-primary',
      success: 'badge-success',
      warning: 'badge-warning',
      danger: 'badge-danger',
      neutral: 'badge-neutral',
    }

    const sizeClasses = {
      sm: 'px-2 py-0.5 text-xs gap-1',
      md: 'px-2 py-0.5 text-xs gap-1.5',
      lg: 'px-3 py-1 text-sm gap-2',
    }

    const dotClasses = cn(
      dot && 'badge-dot',
      dot && variant === 'primary' && 'badge-dot-primary',
      dot && variant === 'success' && 'badge-dot-success',
      dot && variant === 'warning' && 'badge-dot-warning',
      dot && variant === 'danger' && 'badge-dot-danger',
      dot && variant === 'neutral' && 'badge-dot-neutral'
    )

    return (
      <span
        ref={ref}
        className={cn('inline-flex items-center font-medium rounded-full transition-colors', variantClasses[variant], sizeClasses[size], dotClasses, className)}
        {...props}
      >
        {dot && (
          <span
            className={cn('relative flex h-1.5 w-1.5 rounded-full', size === 'sm' && 'h-1 w-1', size === 'lg' && 'h-2 w-2')}
            style={{ backgroundColor: dotColor || 'currentColor' }}
            aria-hidden="true"
          />
        )}
        {children}
      </span>
    )
  }
)
Badge.displayName = 'Badge'

export { Badge }