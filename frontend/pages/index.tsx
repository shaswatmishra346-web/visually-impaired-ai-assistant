import Link from 'next/link'

export default function Home() {
  return (
    <div className="min-h-screen bg-bg-primary text-text-primary antialiased">
      {/* Navigation */}
      <header className="sticky top-0 z-50 backdrop-blur-xl bg-bg-primary/80 border-b border-border-on-dark">
        <nav className="container-custom flex items-center justify-between h-16 lg:h-20" aria-label="Main navigation">
          <Link href="/" className="flex items-center gap-2 text-text-primary font-semibold text-lg" aria-label="Assistive AI Platform Home">
            <svg className="h-8 w-8 text-surface-muted" fill="none" stroke="currentColor" viewBox="0 0 32 32" aria-hidden="true">
              <circle cx="16" cy="16" r="14" stroke="currentColor" strokeWidth="2.5" />
              <path d="M16 10V22M10 16H22" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
            </svg>
            <span>Assistive AI</span>
          </Link>

          <div className="hidden lg:flex items-center gap-8">
            <Link href="/app" className="text-sm font-medium text-text-secondary hover:text-text-primary transition-colors duration-instant">
              Launch App
            </Link>
            <Link href="/docs" className="text-sm font-medium text-text-secondary hover:text-text-primary transition-colors duration-instant">
              Documentation
            </Link>
            <Link href="/about" className="text-sm font-medium text-text-secondary hover:text-text-primary transition-colors duration-instant">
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

      <main>
        {/* Hero Section - Clean and Purposeful */}
        <section className="relative py-20 lg:py-28" aria-labelledby="hero-title">
          <div className="container-custom">
            <div className="max-w-3xl mx-auto text-center">
              <h1 id="hero-title" className="text-3xl sm:text-4xl lg:text-5xl font-bold text-text-primary tracking-tight animate-fade-in">
                Real-time AI for
                <br />
                <span className="text-surface-muted">Visual Independence</span>
              </h1>
              <p className="mt-6 text-lg sm:text-xl text-text-secondary max-w-2xl mx-auto animate-slide-up stagger-1">
                An open-source assistive platform combining object detection, scene description, OCR, and text-to-speech to help visually impaired users navigate their environment with confidence.
              </p>
              <div className="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4 animate-slide-up stagger-2">
                <Link href="/app" className="btn-primary w-full sm:w-auto">
                  Launch Application
                </Link>
                <Link href="/docs" className="btn-secondary w-full sm:w-auto">
                  View Documentation
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-16 lg:py-24 bg-bg-secondary" aria-labelledby="features-title">
          <div className="container-custom">
            <header className="text-center max-w-2xl mx-auto mb-16">
              <h2 id="features-title" className="text-2xl sm:text-3xl font-bold text-text-primary tracking-tight">
                Core Capabilities
              </h2>
              <p className="mt-4 text-text-secondary">
                Multiple AI models running in parallel for comprehensive environmental awareness
              </p>
            </header>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <article className="card-elevated p-6 hover:shadow-3 transition-shadow duration-fast">
                <div className="w-12 h-12 rounded-lg bg-surface-muted/10 flex items-center justify-center mb-4">
                  <svg className="h-6 w-6 text-surface-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">Object Detection</h3>
                <p className="text-text-secondary text-sm">Real-time YOLOv8 detection of 80+ object classes with distance and direction estimation</p>
              </article>
              <article className="card-elevated p-6 hover:shadow-3 transition-shadow duration-fast">
                <div className="w-12 h-12 rounded-lg bg-surface-muted/10 flex items-center justify-center mb-4">
                  <svg className="h-6 w-6 text-surface-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">Scene Description</h3>
                <p className="text-text-secondary text-sm">BLIP & LLaVA vision-language models for natural language scene summaries</p>
              </article>
              <article className="card-elevated p-6 hover:shadow-3 transition-shadow duration-fast">
                <div className="w-12 h-12 rounded-lg bg-surface-muted/10 flex items-center justify-center mb-4">
                  <svg className="h-6 w-6 text-surface-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 19.5A2.5 2.5 0 016.5 17H20" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">Text Recognition (OCR)</h3>
                <p className="text-text-secondary text-sm">EasyOCR with language model post-correction for 50+ languages</p>
              </article>
              <article className="card-elevated p-6 hover:shadow-3 transition-shadow duration-fast">
                <div className="w-12 h-12 rounded-lg bg-surface-muted/10 flex items-center justify-center mb-4">
                  <svg className="h-6 w-6 text-surface-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1a1 1 0 011 1v3.343l1.293-1.293a1 1 0 011.414 0l2.007 2.007a1 1 0 010 1.414z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">Audio Feedback</h3>
                <p className="text-text-secondary text-sm">High-quality TTS with adjustable voice, rate, and volume for all outputs</p>
              </article>
            </div>
          </div>
        </section>

        {/* Accessibility Features */}
        <section className="py-16 lg:py-24" aria-labelledby="a11y-title">
          <div className="container-custom">
            <header className="text-center max-w-2xl mx-auto mb-16">
              <h2 id="a11y-title" className="text-2xl sm:text-3xl font-bold text-text-primary tracking-tight">
                Built for Accessibility
              </h2>
              <p className="mt-4 text-text-secondary">
                WCAG 2.2 AA compliant with screen reader optimization and keyboard-first design
              </p>
            </header>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <article className="card-elevated p-6">
                <div className="w-10 h-10 rounded-lg bg-status-success/10 flex items-center justify-center mb-4">
                  <svg className="h-5 w-5 text-status-success" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">Screen Reader Optimized</h3>
                <p className="text-text-secondary text-sm">ARIA live regions, semantic HTML, tested with NVDA, JAWS, and VoiceOver</p>
              </article>
              <article className="card-elevated p-6">
                <div className="w-10 h-10 rounded-lg bg-surface-muted/10 flex items-center justify-center mb-4">
                  <svg className="h-5 w-5 text-surface-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">High Contrast & Reduced Motion</h3>
                <p className="text-text-secondary text-sm">Respects prefers-contrast and prefers-reduced-motion system settings</p>
              </article>
              <article className="card-elevated p-6">
                <div className="w-10 h-10 rounded-lg bg-status-warning/10 flex items-center justify-center mb-4">
                  <svg className="h-5 w-5 text-status-warning" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold text-text-primary mb-2">Keyboard-First Navigation</h3>
                <p className="text-text-secondary text-sm">Full keyboard operability with visible focus indicators and logical tab order</p>
              </article>
            </div>
          </div>
        </section>

        {/* Tech Stack */}
        <section className="py-16 lg:py-24 bg-bg-secondary" aria-labelledby="tech-title">
          <div className="container-custom">
            <header className="text-center max-w-2xl mx-auto mb-12">
              <h2 id="tech-title" className="text-2xl sm:text-3xl font-bold text-text-primary tracking-tight">
                Technology Stack
              </h2>
            </header>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
              <div className="card-outlined p-4 text-center">
                <span className="text-2xl font-bold text-surface-muted">FastAPI</span>
                <p className="mt-1 text-sm text-text-secondary">Backend API</p>
              </div>
              <div className="card-outlined p-4 text-center">
                <span className="text-2xl font-bold text-surface-muted">Next.js 14</span>
                <p className="mt-1 text-sm text-text-secondary">Frontend Framework</p>
              </div>
              <div className="card-outlined p-4 text-center">
                <span className="text-2xl font-bold text-surface-muted">ONNX Runtime</span>
                <p className="mt-1 text-sm text-text-secondary">Edge ML Inference</p>
              </div>
              <div className="card-outlined p-4 text-center">
                <span className="text-2xl font-bold text-surface-muted">Transformers</span>
                <p className="mt-1 text-sm text-text-secondary">Vision-Language Models</p>
              </div>
              <div className="card-outlined p-4 text-center">
                <span className="text-2xl font-bold text-surface-muted">EasyOCR</span>
                <p className="mt-1 text-sm text-text-secondary">Text Recognition</p>
              </div>
              <div className="card-outlined p-4 text-center">
                <span className="text-2xl font-bold text-surface-muted">Redis</span>
                <p className="mt-1 text-sm text-text-secondary">Caching & State</p>
              </div>
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="py-16 lg:py-24" aria-labelledby="cta-title">
          <div className="container-custom">
            <div className="card-elevated p-8 lg:p-12 max-w-3xl mx-auto text-center">
              <h2 id="cta-title" className="text-2xl sm:text-3xl font-bold text-text-primary tracking-tight">
                Ready to Get Started?
              </h2>
              <p className="mt-4 text-text-secondary">
                Deploy with Docker or run locally. Full documentation and guides available.
              </p>
              <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
                <Link href="/app" className="btn-primary w-full sm:w-auto">
                  Launch App
                </Link>
                <Link href="/docs" className="btn-secondary w-full sm:w-auto">
                  Read Docs
                </Link>
              </div>
            </div>
          </div>
        </section>
      </main>

      <footer className="py-12 bg-bg-secondary border-t border-border-on-dark" role="contentinfo">
        <div className="container-custom">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-sm text-text-secondary">
              © 2024 Assistive AI Platform. Open source under MIT License.
            </p>
            <div className="flex items-center gap-6">
              <Link href="https://github.com" className="text-sm text-text-secondary hover:text-text-primary transition-colors duration-instant" target="_blank" rel="noopener noreferrer">
                GitHub
              </Link>
              <Link href="/docs" className="text-sm text-text-secondary hover:text-text-primary transition-colors duration-instant">
                Documentation
              </Link>
              <Link href="/about" className="text-sm text-text-secondary hover:text-text-primary transition-colors duration-instant">
                About
              </Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}