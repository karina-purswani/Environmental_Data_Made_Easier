import { ApiError, apiRequest } from './api.js'

function parseCoordinate(value, name, minimum, maximum) {
  if (
    value === null ||
    value === undefined ||
    typeof value === 'boolean' ||
    (typeof value === 'string' && value.trim() === '')
  ) {
    return {
      value: null,
      error: `${name} is required.`,
    }
  }

  const numeric = Number(value)
  if (!Number.isFinite(numeric)) {
    return {
      value: null,
      error: `${name} must be a finite number.`,
    }
  }

  if (numeric < minimum || numeric > maximum) {
    return {
      value: null,
      error: `${name} must be between ${minimum} and ${maximum}.`,
    }
  }

  return { value: numeric, error: null }
}

function buildCoordinateQuery(latitude, longitude) {
  const details = {}
  const latResult = parseCoordinate(latitude, 'latitude', -90, 90)
  if (latResult.error) {
    details.latitude = latResult.error
  }

  const lonResult = parseCoordinate(longitude, 'longitude', -180, 180)
  if (lonResult.error) {
    details.longitude = lonResult.error
  }

  if (Object.keys(details).length > 0) {
    throw new ApiError('Invalid latitude or longitude values.', {
      status: 400,
      code: 'INVALID_COORDINATES',
      details,
    })
  }

  return new URLSearchParams({
    latitude: String(latResult.value),
    longitude: String(lonResult.value),
  }).toString()
}

export async function fetchCurrentWeather(latitude, longitude, options = {}) {
  const query = buildCoordinateQuery(latitude, longitude)
  return apiRequest(`/api/v1/environment/weather/?${query}`, {
    method: 'GET',
    ...options,
  })
}

export async function fetchCurrentAirQuality(
  latitude,
  longitude,
  options = {},
) {
  const query = buildCoordinateQuery(latitude, longitude)
  return apiRequest(`/api/v1/environment/air-quality/?${query}`, {
    method: 'GET',
    ...options,
  })
}

// Rebuild page URLs locally so pagination stays on the configured API host.
export async function pages(path, filters, signal) {
  const records = []
  for (let page = 1; ; page++) {
    const query = new URLSearchParams({ ...filters, page })
    const data = await apiRequest('/api/v1/' + path + '/?' + query, { signal })
    if (!Array.isArray(data?.results))
      throw new Error('Unexpected response from the server.')
    records.push(...data.results)
    if (!data.next) return records
  }
}
export const locations = (signal) => pages('locations', {}, signal)
export const latest = (location, signal) =>
  apiRequest('/api/v1/readings/latest/?location=' + location, { signal }).then(
    (data) => data.results,
  )
