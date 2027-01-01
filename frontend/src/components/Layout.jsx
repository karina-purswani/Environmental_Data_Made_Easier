function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col bg-background text-text">
      <header className="border-b border-muted/20 bg-surface">
        <div className="mx-auto flex w-full max-w-4xl items-center justify-between px-4 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            <span
              aria-hidden="true"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary text-sm font-semibold text-surface"
            >
              EA
            </span>
            <div>
              <p className="text-base font-semibold leading-tight text-primary sm:text-lg">
                Environmental Awareness
              </p>
              <p className="text-xs text-muted">Data &rarr; Understanding &rarr; Action</p>
            </div>
          </div>
          <span className="rounded-md bg-background px-2.5 py-1 text-xs font-medium text-muted ring-1 ring-inset ring-muted/20">
            Phase 01
          </span>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col justify-center px-4 py-10 sm:px-6 sm:py-14">
        {children}
      </main>

      <footer className="border-t border-muted/20 bg-surface">
        <div className="mx-auto flex w-full max-w-4xl flex-col gap-1 px-4 py-4 text-xs text-muted sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <span>Environmental Awareness Web App</span>
          <span>
            Informational awareness tool only; does not replace official authorities.
          </span>
        </div>
      </footer>
    </div>
  )
}

export default Layout
