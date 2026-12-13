import '@/styles/globals.css'
import type { AppProps } from 'next/app'
import { TooltipProvider } from '@/components/ui/Tooltip'

export default function App({ Component, pageProps }: AppProps) {
  return (
    <TooltipProvider>
      <main className="min-h-screen bg-bg-primary text-text-primary antialiased">
        <Component {...pageProps} />
      </main>
    </TooltipProvider>
  )
}