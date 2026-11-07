import '@/styles/globals.css'
import type { AppProps } from 'next/app'
import { TooltipProvider } from '@/components/ui/Tooltip'

export default function App({ Component, pageProps }: AppProps) {
  return (
    <TooltipProvider>
      <main className="font-sans antialiased">
        <Component {...pageProps} />
      </main>
    </TooltipProvider>
  )
}