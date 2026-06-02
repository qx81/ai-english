import axios from 'axios'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  timeout: 75000,
})

request.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const isNetworkError = !error.response
    const isTimeout = error.code === 'ECONNABORTED'
    const message =
      error.response?.data?.message ||
      error.response?.data?.detail ||
      (isTimeout ? '请求等待超时，AI 生成可能较慢' : isNetworkError ? '后端服务未连接' : '接口请求失败')

    return Promise.reject({
      message,
      status: error.response?.status,
      original: error,
    })
  },
)

export default request
