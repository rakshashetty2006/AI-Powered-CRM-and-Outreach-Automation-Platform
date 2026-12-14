
import React, { useEffect, useRef, useState } from 'react'
import { loadScraperLogs } from './scraperLogsMockData'

export default function ScraperLogsDrawer({
  scraperId,
  scraperName = 'Example Scraper',
  simulateError = false,
  simulateEmpty = false,
}) {
  const [isOpen, setIsOpen] = useState(false)
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const triggerButtonRef = useRef(null)
  const drawerRef = useRef(null)
  const closeButtonRef = useRef(null)

  async function refreshLogs() {
    setLoading(true)
    setError('')

    try {
      const data = await loadScraperLogs({
        scraperId,
        scraperName,
        simulateError,
        simulateEmpty,
      })

      setLogs(data)
    } catch (err) {
      setError(err.message || 'Something went wrong.')
      setLogs([])
    } finally {
      setLoading(false)
    }
  }

  function openDrawer() {
    setIsOpen(true)
    refreshLogs()
  }

  function closeDrawer() {
    setIsOpen(false)
  }

  // Keyboard support and focus management
  useEffect(() => {
    if (!isOpen) return

    closeButtonRef.current?.focus()

    function handleKeyDown(event) {
      // Escape closes the drawer
      if (event.key === 'Escape') {
        event.preventDefault()
        setIsOpen(false)
        return
      }

      // Keep keyboard focus inside the drawer
      if (event.key === 'Tab') {
        const drawer = drawerRef.current

        if (!drawer) return

        const focusableElements = drawer.querySelectorAll(
          'button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
        )

        const firstElement = focusableElements[0]
        const lastElement = focusableElements[focusableElements.length - 1]

        if (!firstElement) {
          event.preventDefault()
          drawer.focus()
          return
        }

        if (
          event.shiftKey &&
          (document.activeElement === firstElement ||
            !drawer.contains(document.activeElement))
        ) {
          event.preventDefault()
          lastElement.focus()
        } else if (
          !event.shiftKey &&
          (document.activeElement === lastElement ||
            !drawer.contains(document.activeElement))
        ) {
          event.preventDefault()
          firstElement.focus()
        }
      }
    }

    document.addEventListener('keydown', handleKeyDown)

    return () => {
      document.removeEventListener('keydown', handleKeyDown)

      // Return focus to the View Logs button
      triggerButtonRef.current?.focus()
    }
  }, [isOpen])

  return (
    <div style={{ padding: '24px' }}>
      <button
        ref={triggerButtonRef}
        type="button"
        onClick={openDrawer}
        aria-haspopup="dialog"
        aria-expanded={isOpen}
        style={{
          padding: '10px 18px',
          background: 'var(--color-primary)',
          color: '#fff',
          border: 'none',
          borderRadius: '6px',
          cursor: 'pointer',
        }}
      >
        View Logs
      </button>

      {isOpen && (
        <>
          <div
            onClick={closeDrawer}
            aria-hidden="true"
            style={{
              position: 'fixed',
              inset: 0,
              background: 'rgba(0,0,0,0.4)',
              zIndex: 1000,
            }}
          />

          <div
            ref={drawerRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="scraper-logs-heading"
            tabIndex={-1}
            style={{
              position: 'fixed',
              top: 0,
              right: 0,
              width: 'min(500px, 100%)',
              height: '100vh',
              background: 'var(--color-bg-surface, #fff)',
              color: 'var(--color-text, #222)',
              zIndex: 1001,
              padding: '24px',
              overflowY: 'auto',
              boxShadow: '-4px 0 15px rgba(0,0,0,0.15)',
              boxSizing: 'border-box',
            }}
          >
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '20px',
              }}
            >
              <div>
                <h2 id="scraper-logs-heading" style={{ margin: 0 }}>
                  Scraper Logs
                </h2>

                <p style={{ color: 'var(--color-text-muted)' }}>
                  {scraperName}
                </p>
              </div>

              <button
                ref={closeButtonRef}
                type="button"
                onClick={closeDrawer}
                aria-label="Close scraper logs"
              >
                ✕
              </button>
            </div>

            <button
              type="button"
              onClick={refreshLogs}
              disabled={loading}
              style={{
                padding: '9px 15px',
                marginBottom: '20px',
                cursor: loading ? 'not-allowed' : 'pointer',
              }}
            >
              {loading ? 'Refreshing...' : '↻ Refresh'}
            </button>

            {loading && (
              <p role="status" aria-live="polite">
                Loading scraper execution history...
              </p>
            )}

            {!loading && error && (
              <div
                role="alert"
                style={{
                  padding: '16px',
                  background: '#FEE2E2',
                  color: '#991B1B',
                  borderRadius: '8px',
                }}
              >
                <h3>Unable to load logs</h3>
                <p>{error}</p>

                <button type="button" onClick={refreshLogs}>
                  Try Again
                </button>
              </div>
            )}

            {!loading && !error && logs.length === 0 && (
              <div style={{ padding: '20px', textAlign: 'center' }}>
                <h3>No Run History Found</h3>
                <p>No scraper executions are available yet.</p>
              </div>
            )}

            {!loading && !error && logs.length > 0 && (
              <div>
                {logs.map((log) => {
                  const date = new Date(log.executionDate)

                  return (
                    <div
                      key={log.id}
                      style={{
                        padding: '16px',
                        marginBottom: '14px',
                        border: '1px solid var(--color-border, #ddd)',
                        borderRadius: '8px',
                      }}
                    >
                      <div
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          gap: '8px',
                        }}
                      >
                        <strong>
                          {Number.isNaN(date.getTime())
                            ? 'Date unavailable'
                            : date.toLocaleString()}
                        </strong>

                        <span
                          style={{
                            color:
                              log.status === 'Success'
                                ? '#15803D'
                                : log.status === 'Failed'
                                  ? '#DC2626'
                                  : '#666',
                            fontWeight: 600,
                          }}
                        >
                          {log.status}
                        </span>
                      </div>

                      <p>Duration: {log.duration} seconds</p>
                      <p>Records Ingested: {log.recordsIngested}</p>

                      {log.errorDetails && (
                        <div
                          style={{
                            padding: '10px',
                            background: '#FEE2E2',
                            color: '#991B1B',
                            borderRadius: '6px',
                          }}
                        >
                          <strong>Error Details</strong>
                          <p>{log.errorDetails}</p>
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}
