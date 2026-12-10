
const mockScraperLogs = [
  {
    id: 1,
    executionDate: '2026-12-09T10:30:00',
    status: 'Success',
    duration: 12,
    recordsIngested: 150,
    errorDetails: null,
  },
  {
    id: 2,
    executionDate: '2026-12-08T15:45:00',
    status: 'Failed',
    duration: 8,
    recordsIngested: 0,
    errorDetails: 'Connection timeout. Unable to connect to the website.',
  },
  {
    id: 3,
    executionDate: '2026-12-07T11:20:00',
    status: 'Success',
    duration: 18,
    recordsIngested: 230,
    errorDetails: null,
  },
]

export async function loadMockScraperLogs({
  simulateError = false,
  simulateEmpty = false,
} = {}) {
  // Simulate API loading time
  await new Promise((resolve) => setTimeout(resolve, 1000))

  if (simulateError) {
    throw new Error('Unable to load scraper execution history.')
  }

  if (simulateEmpty) {
    return []
  }

  return mockScraperLogs
}
