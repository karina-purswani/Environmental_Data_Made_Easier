import { apiRequest } from './api.js'

export function fetchHealthStatus(options = {}) {
  return apiRequest('/api/v1/health/', {
    method: 'GET',
    ...options,
  })
}
