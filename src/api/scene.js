import request from './request'

export function getScenes() {
  return request.get('/api/scenes')
}
