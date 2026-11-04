import Link from 'next/link'
import { Inter } from 'next/font/google'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-sans',
  display: 'swap',
})

export default function Home() {
  return (
    <div className={`${inter.variable} min-h-screen bg-bg-primary text-text-primary antialiased`}>
      {/* Background decorative elements */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none" aria-hidden="true">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full bg-brand-500/5 blur-3xl" />
        <div className="absolute bottom-0 right-0 -translate-x-1/4 translate-y-1/4 w-[500px] h-[500px] rounded-full bg-purple-500/5 blur-3xl" />
        <div className="absolute top-1/3 left-0 -translate-x-1/2 w-[400px] h-[400px] rounded-full bg-cyan-500/5 blur-3xl" />
      </div>

      {/* Navigation */}
      <header className="relative z-10 sticky top-0 backdrop-blur-xl bg-bg-primary/80 border-b border-border-subtle">
        <nav className="container-custom flex items-center justify-between h-16 lg:h-20" aria-label="Main navigation">
          <Link href="/" className="flex items-center gap-2 text-text-primary font-semibold text-body-lg" aria-label="Assistive AI Platform Home">
            <svg className="h-8 w-8 text-brand-500" fill="none" stroke="currentColor" viewBox="0 0 32 32" aria-hidden="true">
              <circle cx="16" cy="16" r="14" stroke="currentColor" strokeWidth="2.5" />
              <path d="M16 10V22M10 16H22" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
            </svg>
            <span>Assistive AI</span>
          </Link>

          <div className="hidden lg:flex items-center gap-8">
            <Link href="/app" className="text-body-sm font-medium text-text-secondary hover:text-text-primary transition-colors">
              Launch App
            </Link>
            <Link href="/docs" className="text-body-sm font-medium text-text-secondary hover:text-text-primary transition-colors">
              Documentation
            </Link>
            <Link href="/about" className="text-body-sm font-medium text-text-secondary hover:text-text-primary transition-colors">
              About
            </Link>
          </div>

          <div className="flex items-center gap-3">
            <Link href="/app" className="hidden sm:inline-flex btn-primary">
              Start Using the App
            </Link>
            <Link href="/app" className="btn-primary lg:hidden px-4 py-2">
              Launch App
            </Link>
          </div>
        </nav>
      </header>

      <main className="relative z-10">
        {/* Hero Section */}
        <section className="relative py-20 lg:py-32" aria-labelledby="hero-title">
          <div className="container-custom">
            <div className="grid lg:grid-cols-2 gap-12 lg:gap-16 items-center">
              {/* Hero Content */}
              <div className="text-center lg:text-left animate-in slide-up stagger-1">
                <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-400 text-caption font-medium mb-6">
                  <span className="relative flex h-1.5 w-1.5 rounded-full bg-brand-500 animate-ping" aria-hidden="true" />
                  Real-time AI for visual independence
                </div>

                <h1 id="hero-title" className="text-display-lg lg:text-display-xl font-display text-text-primary leading-tight mb-6">
                  AI assistance for
                  <span className="gradient-text"> visual independence</span>
                </h1>

                <p className="text-body-lg lg:text-body-lg text-text-secondary max-w-xl mx-auto lg:mx-0 mb-8 leading-relaxed">
                  Real-time object detection, text recognition, and scene description —
                  designed for people who are blind or visually impaired.
                </p>

                <div className="flex flex-col sm:flex-row items-center justify-center lg:justify-start gap-4 mb-12">
                  <Link href="/app" className="btn-primary btn-lg w-full sm:w-auto">
                    <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                    Start Using the App
                  </Link>
                  <Link href="/docs" className="btn-outline btn-lg w-full sm:w-auto">
                    <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 19.5A2.5 2.5 0 016.5 17H20" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z" />
                    </svg>
                    Read the Docs
                  </Link>
                </div>

                <p className="text-body-sm text-text-muted flex items-center justify-center lg:justify-start gap-2">
                  <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  Runs in your browser. No installation required. Camera access needed.
                </p>
              </div>

              {/* Hero Visual */}
              <div className="relative animate-in slide-up stagger-2">
                <div className="relative aspect-video max-w-xl mx-auto lg:mx-0">
                  {/* Camera frame mockup */}
                  <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-surface-900 to-surface-800 border border-border-default shadow-elevation-4 overflow-hidden">
                    {/* Mock camera feed */}
                    <div className="absolute inset-0 bg-gradient-to-br from-surface-800 via-surface-900 to-surface-950">
                      {/* Simulated objects */}
                      <div className="absolute top-1/4 left-1/6 w-28 h-28 rounded-lg bg-surface-700/50 border border-brand-500/30 flex items-center justify-center">
                        <span className="text-4xl">👤</span>
                      </div>
                      <div className="absolute top-1/3 right-1/5 w-32 h-20 rounded-lg bg-surface-700/50 border border-warning-500/30 flex items-center justify-center">
                        <span className="text-3xl">🚪</span>
                      </div>
                      <div className="absolute bottom-1/4 left-1/3 w-36 h-16 rounded-lg bg-surface-700/50 border border-success-500/30 flex items-center justify-center">
                        <span className="text-3xl">🛑</span>
                      </div>
                      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-20 h-20 rounded-lg bg-surface-700/50 border border-brand-500/30 flex items-center justify-center">
                        <span className="text-3xl">🪑</span>
                      </div>
                    </div>

                    {/* Detection overlays */}
                    <div className="absolute inset-0 pointer-events-none">
                      <div className="absolute top-1/4 left-1/6 -translate-x-1/2 -translate-y-1/2">
                        <div className="bg-brand-500/90 backdrop-blur-sm text-white text-xs font-medium px-2.5 py-1.5 rounded-lg shadow-lg whitespace-nowrap">
                          Person • 2.3m • Center
                        </div>
                      </div>
                      <div className="absolute top-1/3 right-1/5 -translate-x-1/2 -translate-y-1/2">
                        <div className="bg-warning-500/90 backdrop-blur-sm text-white text-xs font-medium px-2.5 py-1.5 rounded-lg shadow-lg whitespace-nowrap">
                          Door • 1.8m • Right
                        </div>
                      </div>
                      <div className="absolute bottom-1/4 left-1/3 -translate-x-1/2 translate-y-1/2">
                        <div className="bg-success-500/90 backdrop-blur-sm text-white text-xs font-medium px-2.5 py-1.5 rounded-lg shadow-lg whitespace-nowrap">
                          Stop Sign • 4.1m • Left
                        </div>
                      </div>
                      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2">
                        <div className="bg-brand-500/90 backdrop-blur-sm text-white text-xs font-medium px-2.5 py-1.5 rounded-lg shadow-lg whitespace-nowrap">
                          Chair • 1.2m • Center
                        </div>
                      </div>
                    </div>

                    {/* Recording indicator */}
                    <div className="absolute top-4 right-4 flex items-center gap-2">
                      <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-black/60 backdrop-blur-sm border border-white/10">
                        <span className="relative flex h-2 w-2 rounded-full bg-danger-500 animate-ping" aria-hidden="true" />
                        <span className="text-caption font-mono text-white">LIVE</span>
                      </div>
                    </div>

                    {/* Stats overlay */}
                    <div className="absolute bottom-4 left-4 right-4 flex items-center justify-between flex-wrap gap-2">
                      <div className="flex items-center gap-4">
                        <div className="bg-black/60 backdrop-blur-sm border border-white/10 rounded-xl px-4 py-2">
                          <div className="flex items-center gap-1.5 text-white">
                            <svg className="h-4 w-4 text-success-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                            </svg>
                            <span className="font-mono text-body-sm">24.5</span>
                            <span className="text-caption text-text-muted">FPS</span>
                          </div>
                        </div>
                        <div className="bg-black/60 backdrop-blur-sm border border-white/10 rounded-xl px-4 py-2">
                          <div className="flex items-center gap-1.5 text-white">
                            <svg className="h-4 w-4 text-brand-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                            </svg>
                            <span className="font-mono text-body-sm">42</span>
                            <span className="text-caption text-text-muted">ms</span>
                          </div>
                        </div>
                      </div>
                      <div className="bg-black/60 backdrop-blur-sm border border-white/10 rounded-xl px-4 py-2">
                        <div className="flex items-center gap-1.5 text-white">
                          <span className="text-text-muted" aria-hidden="true">👁️</span>
                          <span className="font-mono text-body-sm">3</span>
                          <span className="text-caption text-text-muted">objects</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Glow effect */}
                  <div className="absolute -inset-4 bg-gradient-to-r from-brand-500/20 via-transparent to-purple-500/20 rounded-3xl blur-2xl opacity-50" aria-hidden="true" />
                </div>

                <figcaption className="sr-only">Live camera view with real-time detection overlays showing person at 2.3m, door at 1.8m, stop sign at 4.1m, and chair at 1.2m</figcaption>
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-20 lg:py-28 border-y border-border-subtle" aria-labelledby="features-title">
          <div className="container-custom">
            <div className="text-center max-w-3xl mx-auto mb-16 animate-in slide-up">
              <h2 id="features-title" className="text-display-md font-display text-text-primary mb-4">
                How it works
              </h2>
              <p className="text-body-lg text-text-secondary">
                Four core capabilities work together to provide comprehensive visual assistance
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {[
                {
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                  ),
                  title: 'Object Detection',
                  description: 'Identifies people, vehicles, furniture, doors, and 75+ object categories with distance and direction announced in real time.',
                  color: 'brand',
                },
                {
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 19.5A2.5 2.5 0 016.5 17H20" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z" />
                    </svg>
                  ),
                  title: 'Text Recognition (OCR)',
                  description: 'Reads signs, labels, documents, and screens in 50+ languages. Text is highlighted on-screen and read aloud instantly.',
                  color: 'cyan',
                },
                {
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth={2} />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6l4 2" />
                    </svg>
                  ),
                  title: 'Scene Description',
                  description: 'Natural-language summaries of what\'s in view — layout, activities, notable objects, and spatial relationships.',
                  color: 'purple',
                },
                {
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5a18.2 18.2 0 000 14" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M22.2 9.2c-5 5-7.8 11.5-12 13.3a3.2 3.2 0 01-4.4 0C3.8 20.7.8 14.2.8 9.2" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5a18.2 18.2 0 010 14" />
                    </svg>
                  ),
                  title: 'Audio Feedback',
                  description: 'All information spoken via high-quality TTS. Adjustable voice, rate, and volume. Works with screen readers.',
                  color: 'emerald',
                },
              ].map((feature, index) => (
                <article
                  key={feature.title}
                  className="group card-hover p-6 text-center animate-in slide-up"
                  style={{ animationDelay: `${index * 100}ms` }}
                >
                  <div className={`mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-${feature.color}-500/10 text-${feature.color}-500 group-hover:bg-${feature.color}-500/20 group-hover:text-${feature.color}-400 transition-colors`}>
                    {feature.icon}
                  </div>
                  <h3 className="text-heading-sm text-text-primary mb-2">{feature.title}</h3>
                  <p className="text-body-md text-text-secondary">{feature.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* Tech/Philosophy Section */}
        <section className="py-20 lg:py-28" aria-labelledby="tech-title">
          <div className="container-custom">
            <div className="text-center max-w-3xl mx-auto mb-16 animate-in slide-up">
              <h2 id="tech-title" className="text-display-md font-display text-text-primary mb-4">
                Built for reliability
              </h2>
              <p className="text-body-lg text-text-secondary">
                Design decisions that prioritize privacy, accessibility, and offline capability
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {[
                {
                  title: 'On-device processing',
                  description: 'Run models locally for privacy and zero-latency operation. Cloud fallback available for heavier workloads.',
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <rect x="2" y="3" width="20" height="14" rx="2" stroke="currentColor" strokeWidth={2} />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 21h8M12 17v4" />
                    </svg>
                  ),
                },
                {
                  title: 'Offline-capable',
                  description: 'Core detection and OCR work without internet. Syncs when connection restores.',
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                    </svg>
                  ),
                },
                {
                  title: 'Screen reader compatible',
                  description: 'Full ARIA support, keyboard navigation, and live regions for dynamic content updates.',
                  icon: (
                    <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                  ),
                },
                {
                  title: 'Open source',
                  description: 'MIT licensed. Community-driven. Extensible model registry for custom detection classes.',
                  icon: (
                    <svg className="h-6 w-6" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                      <path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0112 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z" />
                    </svg>
                  ),
                },
              ].map((item, index) => (
                <div
                  key={item.title}
                  className="card-interactive p-6 animate-in slide-up"
                  style={{ animationDelay: `${index * 100}ms` }}
                >
                  <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-brand-500/10 text-brand-500">
                    {item.icon}
                  </div>
                  <h3 className="text-heading-sm text-text-primary mb-2">{item.title}</h3>
                  <p className="text-body-md text-text-secondary">{item.description}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 lg:py-28 relative overflow-hidden" aria-labelledby="cta-title">
          <div className="absolute inset-0 bg-gradient-to-r from-brand-500/10 via-transparent to-purple-500/10" aria-hidden="true" />
          <div className="absolute inset-0 bg-[url('data:image/svg+xml,%3Csvg viewBox=\'0 0 256 256\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cfilter id=\'noise\'%3E%3CfeTurbulence type=\'fractalNoise\' baseFrequency=\'0.9\' numOctaves=\'4\' stitchTiles=\'stitch\'/%3E%3C/filter%3E%3Crect width=\'100%25\' height=\'100%25\' filter=\'url(%23noise)\' opacity=\'0.03\'/%3E%3C/svg%3E')]" aria-hidden="true" />

          <div className="container-custom relative">
            <div className="max-w-3xl mx-auto text-center animate-in slide-up">
              <h2 id="cta-title" className="text-display-md lg:text-display-lg font-display text-text-primary mb-6">
                Ready to try it?
              </h2>
              <p className="text-body-lg text-text-secondary mb-8 max-w-xl mx-auto">
                Open the app, grant camera permission, and point your device at anything.
              </p>
              <Link href="/app" className="btn-primary btn-lg inline-flex">
                <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                Launch Assistive AI
              </Link>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-border-subtle py-12 lg:py-16">
        <div className="container-custom">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <p className="text-body-sm text-text-muted text-center md:text-left">
              © {new Date().getFullYear()} Assistive AI Platform. Open source under MIT license.
            </p>
            <nav className="flex flex-wrap items-center justify-center gap-6" aria-label="Footer links">
              <a href="/github" className="text-body-sm text-text-muted hover:text-brand-400 transition-colors">GitHub</a>
              <a href="/issues" className="text-body-sm text-text-muted hover:text-brand-400 transition-colors">Report Issue</a>
              <a href="/privacy" className="text-body-sm text-text-muted hover:text-brand-400 transition-colors">Privacy</a>
              <a href="/accessibility" className="text-body-sm text-text-muted hover:text-brand-400 transition-colors">Accessibility</a>
            </nav>
          </div>
        </div>
      </footer>
    </div>
  )
}