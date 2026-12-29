const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '')

export class ApiError extends Error {
  constructor(
    message,
    { status = null, data = null, code = null, details = null } = {},
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
    this.code = code
    this.details = details
  }
}

export async function apiRequest(path, options = {}) {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  const url = `${API_BASE_URL}${normalizedPath}`

  let response
  try {
    response = await fetch(url, {
      ...options,
      headers: {
        Accept: 'application/json',
        ...options.headers,
      },
    })
  } catch (error) {
    if (error.name === 'AbortError') {
      throw error
    }
    throw new ApiError('Unable to reach the backend server.')
  }

  let data = null
  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    try {
      data = await response.json()
    } catch {
      data = null
    }
  }

  if (!response.ok) {
    const errorPayload = data?.error
    const message =
      typeof errorPayload?.message === 'string' && errorPayload.message.trim()
        ? errorPayload.message
        : `Request failed with status ${response.status}.`

    throw new ApiError(message, {
      status: response.status,
      data,
      code: typeof errorPayload?.code === 'string' ? errorPayload.code : null,
      details: errorPayload?.details ?? null,
    })
  }

  return data
}
