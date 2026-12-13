'use client'

import * as React from 'react'
import * as SeparatorPrimitive from '@radix-ui/react-separator'
import { cn } from '@/lib/utils'

const Separator = React.forwardRef<
  React.ElementRef<typeof SeparatorPrimitive.Root>,
  React.ComponentPropsWithoutRef<typeof SeparatorPrimitive.Root> & {
    variant?: 'subtle' | 'default' | 'strong' | 'dashed'
  }
>(({ className, variant = 'subtle', orientation = 'horizontal', decorative = true, ...props }, ref) => {
  const variantClasses = {
    subtle: 'bg-border-subtle',
    default: 'bg-border-default',
    strong: 'bg-border-strong',
    dashed: 'bg-border-subtle border-t-[1px] border-dashed',
  }

  return (
    <SeparatorPrimitive.Root
      ref={ref}
      decorative={decorative}
      orientation={orientation}
      className={cn(
        'shrink-0',
        orientation === 'horizontal' ? 'w-full h-[1px]' : 'h-full w-[1px]',
        variantClasses[variant],
        className
      )}
      {...props}
    />
  )
})
Separator.displayName = SeparatorPrimitive.Root.displayName

export { Separator }