import request from './request'

export function getHistory(params = {}) {
  const cleanedParams = Object.fromEntries(
    Object.entries({
      page: 1,
      page_size: 10,
      ...params,
    }).filter(([, value]) => value !== '' && value !== null && value !== undefined),
  )

  return request.get('/api/history', { params: cleanedParams })
}

export function deleteHistory(recordId) {
  return request.delete(`/api/history/${recordId}`)
}
