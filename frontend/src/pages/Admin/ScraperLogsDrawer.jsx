
import React, { useState } from 'react'
import { loadMockScraperLogs } from './scraperLogsMockData'

export default function ScraperLogsDrawer({
  scraperName = 'Example Scraper',
  simulateError = false,
  simulateEmpty = false,
}) {
  const [isOpen, setIsOpen] = useState(false)
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function refreshLogs() {
    setLoading(true)
    setError('')

    try {
      const data = await loadMockScraperLogs({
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

  return (
    <div style={{ padding: '24px' }}>
      <button
        onClick={openDrawer}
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
            onClick={() => setIsOpen(false)}
            style={{
              position: 'fixed',
              inset: 0,
              background: 'rgba(0,0,0,0.4)',
              zIndex: 1000,
            }}
          />

          <div
            role="dialog"
            aria-modal="true"
            aria-label="Scraper execution logs"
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
                <h2 style={{ margin: 0 }}>Scraper Logs</h2>
                <p style={{ color: 'var(--color-text-muted)' }}>
                  {scraperName}
                </p>
              </div>

              <button onClick={() => setIsOpen(false)}>
                ✕
              </button>
            </div>

            <button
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
              <p>Loading scraper execution history...</p>
            )}

            {!loading && error && (
              <div style={{ padding: '16px', background: '#FEE2E2', color: '#991B1B', borderRadius: '8px' }}>
                <h3>Unable to load logs</h3>
                <p>{error}</p>
                <button onClick={refreshLogs}>Try Again</button>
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
                {logs.map((log) => (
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
                        {new Date(log.executionDate).toLocaleString()}
                      </strong>

                      <span
                        style={{
                          color: log.status === 'Success' ? '#15803D' : '#DC2626',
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
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}
