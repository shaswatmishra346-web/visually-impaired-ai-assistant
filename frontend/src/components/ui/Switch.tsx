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
    <label className={cn('flex items-center gap-3 cursor-pointer', className)}>
      <SwitchPrimitive.Root
        ref={ref}
        className={cn(
          'switch',
          'data-[state=checked]:switch-on',
          'data-[state=unchecked]:switch-off',
          'data-[disabled]:switch-disabled'
        )}
        {...props}
      >
        <SwitchPrimitive.Thumb className="switch-thumb" />
      </SwitchPrimitive.Root>
      {(label || description) && (
        <div className="pt-0.5">
          {label && <span className="text-sm font-medium text-text-primary">{label}</span>}
          {description && (
            <p className="mt-0.5 text-xs text-text-secondary">{description}</p>
          )}
        </div>
      )}
    </label>
  )
})
Switch.displayName = SwitchPrimitive.Root.displayName

export { Switch }