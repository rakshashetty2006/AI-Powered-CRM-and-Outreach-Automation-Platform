
// Sample data for development and testing only

const mockScraperLogs = {
  'website-a': [
    {
      id: 'a1',
      executionDate: '2026-12-09T10:30:00',
      status: 'Success',
      duration: 12,
      recordsIngested: 150,
      errorDetails: null,
    },
    {
      id: 'a2',
      executionDate: '2026-12-08T15:45:00',
      status: 'Failed',
      duration: 8,
      recordsIngested: 0,
      errorDetails: 'Connection timeout. Unable to connect to the website.',
    },
  ],

  'website-b': [
    {
      id: 'b1',
      executionDate: '2026-12-10T09:20:00',
      status: 'Success',
      duration: 20,
      recordsIngested: 300,
      errorDetails: null,
    },
    {
      id: 'b2',
      executionDate: '2026-12-09T14:10:00',
      status: 'Success',
      duration: 15,
      recordsIngested: 180,
      errorDetails: null,
    },
  ],

  'website-c': [
    {
      id: 'c1',
      executionDate: '2026-12-11T11:00:00',
      status: 'Failed',
      duration: 5,
      recordsIngested: 0,
      errorDetails: 'Unable to connect to the website.',
    },
  ],
}

function normalizeName(name = '') {
  return String(name)
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '')
}

export async function loadScraperLogs({
  scraperId,
  scraperName = 'Example Scraper',
  simulateError = false,
  simulateEmpty = false,
} = {}) {
  const isDevelopment = import.meta.env.DEV

  // Test error and empty scenarios in development only
  if (isDevelopment && simulateError) {
    throw new Error('Unable to load scraper execution history.')
  }

  if (isDevelopment && simulateEmpty) {
    return []
  }

  const apiUrl = import.meta.env.VITE_SCRAPER_LOGS_API_URL

  // Use the real backend API when an endpoint is configured
  if (apiUrl) {
    const url = new URL(apiUrl, window.location.origin)

    if (scraperId) {
      url.searchParams.set('scraperId', scraperId)
    } else {
      url.searchParams.set('scraperName', scraperName)
    }

    const response = await fetch(url.toString(), {
      headers: {
        Accept: 'application/json',
      },
    })

    if (!response.ok) {
      throw new Error(`API request failed with status ${response.status}.`)
    }

    const result = await response.json()
    const records = Array.isArray(result) ? result : result.logs

    if (!Array.isArray(records)) {
      throw new Error('Invalid scraper logs response from the server.')
    }

    return records.map((log, index) => ({
      id: log.id ?? `${scraperId || scraperName}-${index}`,
      executionDate:
        log.executionDate ??
        log.execution_date ??
        log.createdAt ??
        log.created_at,
      status: log.status ?? 'Unknown',
      duration: Number(
        log.duration ?? log.durationSeconds ?? log.duration_seconds ?? 0
      ),
      recordsIngested: Number(
        log.recordsIngested ?? log.records_ingested ?? 0
      ),
      errorDetails: log.errorDetails ?? log.error_details ?? null,
    }))
  }

  // Mock data is allowed only in development
  if (!isDevelopment) {
    throw new Error(
      'Scraper logs API is not configured. Please configure the API endpoint.'
    )
  }

  // Simulate loading time for development
  await new Promise((resolve) => setTimeout(resolve, 600))

  // Return logs belonging to the selected scraper
  const selectedScraper = normalizeName(scraperName || scraperId)

  return mockScraperLogs[selectedScraper] || []
}
