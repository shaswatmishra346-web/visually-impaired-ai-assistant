'use client'

import * as React from 'react'
import * as SwitchPrimitive from '@radix-ui/react-switch'
import { cn } from '@/lib/utils'

const Switch = React.forwardRef<
  React.ElementRef<typeof SwitchPrimitive.Root>,
  React.ComponentPropsWithoutRef<typeof SwitchPrimitive.Root> & {
    label?: string
    description?: string
  }
>(({ className, label, description, ...props }, ref) => {
  return (
    <label className={cn('flex items-start gap-3 cursor-pointer', className)}>
      <SwitchPrimitive.Root
        ref={ref}
        className={cn(
          'relative h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 transition-colors',
          'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 focus-visible:ring-offset-2 focus-visible:ring-offset-bg-primary',
          'data-[state=checked]:bg-brand-500 data-[state=checked]:border-brand-500',
          'data-[state=unchecked]:bg-surface-700 data-[state=unchecked]:border-border-default',
          'data-[state=unchecked]:hover:bg-surface-600 data-[state=unchecked]:hover:border-border-strong',
          'disabled:cursor-not-allowed disabled:opacity-50'
        )}
        {...props}
      >
        <SwitchPrimitive.Thumb
          className={cn(
            'pointer-events-none block h-5 w-5 rounded-full bg-white shadow-lg',
            'transition-transform duration-200 ease-spring',
            'data-[state=checked]:translate-x-5 data-[state=unchecked]:translate-x-0',
            'data-[state=checked]:scale-100 data-[state=unchecked]:scale-100'
          )}
        />
      </SwitchPrimitive.Root>
      {(label || description) && (
        <div className="pt-1">
          {label && <span className="text-body-sm font-medium text-text-primary">{label}</span>}
          {description && (
            <p className="mt-0.5 text-body-xs text-text-muted">{description}</p>
          )}
        </div>
      )}
    </label>
  )
})
Switch.displayName = SwitchPrimitive.Root.displayName

export { Switch }