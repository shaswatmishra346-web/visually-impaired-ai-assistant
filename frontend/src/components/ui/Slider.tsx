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
            <span className="text-body-sm font-mono text-brand-400">{valueLabel}</span>
          )}
        </div>
      )}
      <SliderPrimitive.Root
        ref={ref}
        className={cn(
          'relative flex h-4 w-full grow select-none items-center',
          'disabled:opacity-50 disabled:cursor-not-allowed'
        )}
        {...props}
      >
        <SliderPrimitive.Track className="relative h-1.5 grow rounded-full bg-surface-700">
          <SliderPrimitive.Range
            className={cn(
              'absolute h-full rounded-full bg-brand-500',
              'transition-all duration-200 ease-out'
            )}
          />
        </SliderPrimitive.Track>
        <SliderPrimitive.Thumb
          className={cn(
            'block h-5 w-5 rounded-full bg-white border-2 border-brand-500',
            'transition-all duration-200 ease-spring',
            'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 focus-visible:ring-offset-2 focus-visible:ring-offset-bg-primary',
            'hover:scale-110 hover:border-brand-400',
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