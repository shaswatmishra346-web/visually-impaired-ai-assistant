'use client'

import * as React from 'react'
import * as SliderPrimitive from '@radix-ui/react-slider'
import { cn } from '@/lib/utils'

interface SliderProps
  extends React.ComponentPropsWithoutRef<typeof SliderPrimitive.Root> {
  label?: string
  valueLabel?: string
  showValue?: boolean
}

const Slider = React.forwardRef<
  React.ElementRef<typeof SliderPrimitive.Root>,
  SliderProps
>(({ className, label, valueLabel, showValue = false, max = 100, min = 0, step = 1, ...props }, ref) => {
  return (
    <div className={cn('w-full', className)}>
      {label && (
        <div className="flex items-center justify-between mb-2">
          <span className="label mb-0">{label}</span>
          {showValue && valueLabel && (
            <span className="text-sm font-mono text-surface-muted">{valueLabel}</span>
          )}
        </div>
      )}
      <SliderPrimitive.Root
        ref={ref}
        className={cn(
          'relative flex h-4 w-full grow select-none items-center',
          'disabled:opacity-40 disabled:cursor-not-allowed'
        )}
        max={max}
        min={min}
        step={step}
        {...props}
      >
        <SliderPrimitive.Track className="relative h-1.5 grow rounded-full bg-border-on-dark">
          <SliderPrimitive.Range
            className={cn(
              'absolute h-full rounded-full bg-surface-muted',
              'transition-all duration-instant ease-standard'
            )}
          />
        </SliderPrimitive.Track>
        <SliderPrimitive.Thumb
          className={cn(
            'block h-5 w-5 rounded-full bg-surface-strong border-2 border-surface-muted',
            'transition-all duration-instant ease-standard',
            'focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-focus-ring focus-visible:ring-offset-2 focus-visible:ring-offset-surface-base',
            'hover:scale-110 hover:border-surface-muted',
            'active:scale-125',
            'disabled:cursor-not-allowed disabled:hover:scale-100'
          )}
        />
      </SliderPrimitive.Root>
    </div>
  )
})
Slider.displayName = SliderPrimitive.Root.displayName

export { Slider }