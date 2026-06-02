import request from './request'

export function generatePracticeSentence(payload) {
  return request.post('/api/practice/generate', payload)
}

export function submitPracticeAnswer(payload) {
  return request.post('/api/practice/submit', payload)
}
