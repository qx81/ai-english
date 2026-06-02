import request from './request'

export function getWordBooks() {
  return request.get('/api/word-books')
}
