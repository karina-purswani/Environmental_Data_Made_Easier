import { useCallback, useEffect, useRef, useState } from 'react'
import Layout from './components/Layout.jsx'
import StatusBadge from './components/StatusBadge.jsx'
import { fetchHealthStatus } from './services/healthService.js'

function formatTimestamp(isoString) {
  if (!isoString) return null
  const date = new Date(isoString)
  if (Number.isNaN(date.getTime())) return null
  return date.toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'medium',
  })
}

function App() {
  const [connectionState, setConnectionState] = useState('loading')
  const [healthInfo, setHealthInfo] = useState({
    backendConnected: false,
    databaseConnected: false,
    timestamp: null,
    errorMessage: '',
  })
  const abortControllerRef = useRef(null)

  const checkHealth = useCallback(async () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort()
    }

    const controller = new AbortController()
    abortControllerRef.current = controller

    setConnectionState('loading')
    setHealthInfo({
      backendConnected: false,
      databaseConnected: false,
      timestamp: null,
      errorMessage: '',
    })

    try {
      const data = await fetchHealthStatus({ signal: controller.signal })
      if (controller.signal.aborted) return

      const isHealthy = data?.status === 'healthy' && data?.database === 'connected'
      if (isHealthy) {
        setConnectionState('success')
        setHealthInfo({
          backendConnected: true,
          databaseConnected: true,
          timestamp: data.timestamp ?? null,
          errorMessage: '',
        })
      } else {
        setConnectionState('error')
        setHealthInfo({
          backendConnected: true,
          databaseConnected: data?.database === 'connected',
          timestamp: data?.timestamp ?? null,
          errorMessage: 'The database is currently unavailable.',
        })
      }
    } catch (error) {
      if (error.name === 'AbortError' || controller.signal.aborted) {
        return
      }

      if (error.status === 503 && error.data) {
        setConnectionState('error')
        setHealthInfo({
          backendConnected: true,
          databaseConnected: error.data.database === 'connected',
          timestamp: error.data.timestamp ?? null,
          errorMessage:
            'The backend API responded, but the PostgreSQL database is disconnected.',
        })
        return
      }

      setConnectionState('error')
      setHealthInfo({
        backendConnected: false,
        databaseConnected: false,
        timestamp: null,
        errorMessage:
          error.message || 'Unable to connect to the backend service.',
      })
    }
  }, [])

  useEffect(() => {
    checkHealth()
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort()
      }
    }
  }, [checkHealth])

  const formattedTimestamp = formatTimestamp(healthInfo.timestamp)

  const overallBadge =
    connectionState === 'loading'
      ? { variant: 'checking', label: 'Checking connection' }
      : connectionState === 'success'
        ? { variant: 'connected', label: 'Connected' }
        : { variant: 'disconnected', label: 'Unavailable' }

  const backendBadge =
    connectionState === 'loading'
      ? { variant: 'checking', label: 'Checking' }
      : healthInfo.backendConnected
        ? { variant: 'connected', label: 'Connected' }
        : { variant: 'disconnected', label: 'Disconnected' }

  const databaseBadge =
    connectionState === 'loading'
      ? { variant: 'checking', label: 'Checking' }
      : healthInfo.databaseConnected
        ? { variant: 'connected', label: 'Connected' }
        : { variant: 'disconnected', label: 'Disconnected' }

  return (
    <Layout>
      <section className="space-y-6">
        <div className="space-y-2">
          <h1 className="text-3xl font-semibold tracking-tight text-primary sm:text-4xl">
            Environmental Awareness
          </h1>
          <p className="max-w-2xl text-base leading-relaxed text-muted">
            A public-information web application designed to make environmental
            readings and citizen observations clear, understandable, and
            actionable.
          </p>
        </div>

        <article
          aria-live="polite"
          className="rounded-xl border border-muted/20 bg-surface p-6 shadow-sm sm:p-8"
        >
          <div className="flex flex-col gap-3 border-b border-muted/15 pb-5 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-lg font-semibold text-text">
                System Connection Status
              </h2>
              <p className="mt-1 text-sm text-muted">
                Verifies communication between the frontend, backend API, and
                PostgreSQL database.
              </p>
            </div>
            <StatusBadge
              variant={overallBadge.variant}
              label={overallBadge.label}
            />
          </div>

          <div className="mt-6">
            {connectionState === 'loading' && (
              <p className="text-sm font-medium text-warning">
                Checking system connection...
              </p>
            )}

            {connectionState === 'success' && (
              <p className="text-sm font-medium text-primary">
                Backend connected and PostgreSQL connected.
              </p>
            )}

            {connectionState === 'error' && (
              <div className="flex flex-col gap-4 rounded-lg border border-danger/25 bg-danger/5 p-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="space-y-1">
                  <p className="text-sm font-semibold text-danger">
                    Connection unavailable
                  </p>
                  <p className="text-sm text-text/85">
                    {healthInfo.errorMessage}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={checkHealth}
                  className="inline-flex shrink-0 items-center justify-center rounded-lg bg-primary px-4 py-2 text-sm font-medium text-surface transition-colors hover:bg-primary/90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
                >
                  Retry connection
                </button>
              </div>
            )}
          </div>

          <dl className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="flex items-center justify-between rounded-lg border border-muted/15 bg-background px-4 py-3">
              <dt className="text-sm font-medium text-text">Backend API</dt>
              <dd>
                <StatusBadge
                  variant={backendBadge.variant}
                  label={backendBadge.label}
                />
              </dd>
            </div>

            <div className="flex items-center justify-between rounded-lg border border-muted/15 bg-background px-4 py-3">
              <dt className="text-sm font-medium text-text">PostgreSQL</dt>
              <dd>
                <StatusBadge
                  variant={databaseBadge.variant}
                  label={databaseBadge.label}
                />
              </dd>
            </div>
          </dl>

          {formattedTimestamp && (
            <p className="mt-5 text-xs text-muted">
              Last checked at {formattedTimestamp}
            </p>
          )}
        </article>
      </section>
    </Layout>
  )
}

export default App
