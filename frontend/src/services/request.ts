import { API_BASE_URL } from './api'

export class ApiError extends Error {
  constructor(readonly status: number, message: string, readonly fields: string[] = []) {
    super(message)
  }
}

type RequestOptions = {
  body?: unknown
  method?: 'GET' | 'POST' | 'PUT'
  credentials?: RequestCredentials
  headers?: Record<string, string>
  signal?: AbortSignal
  timeout?: number
  label?: string
}

export async function requestJson<T>(path: string, { body, method, credentials, headers, signal, timeout = 10_000, label = 'Request' }: RequestOptions = {}): Promise<T> {
  const control = new AbortController()
  const deadline = control.signal
  const timer = window.setTimeout(() => control.abort(), timeout)
  let response: Response
  let payload
  try {
    response = await fetch(API_BASE_URL + path, {
      signal: signal ? AbortSignal.any([signal, deadline]) : deadline,
      cache: 'no-store',
      ...(credentials ? { credentials } : {}),
      ...(method || body !== undefined ? { method: method ?? 'POST' } : {}),
      headers: body === undefined || body instanceof FormData ? headers : { ...headers, 'Content-Type': 'application/json' },
      ...(body === undefined ? {} : { body: body instanceof FormData ? body : JSON.stringify(body) }),
    })
    payload = await response.json().catch(error => {
      if (deadline.aborted || signal?.aborted) throw error
      return null
    })
  } catch (error) {
    if (signal?.aborted) throw error
    if (deadline.aborted) throw new Error(label + ' timed out. Please try again.')
    if (!navigator.onLine) throw new Error('Your browser is offline. Reconnect and try again.')
    throw new Error(label + ' could not reach the application. Check your connection and try again.')
  } finally {
    window.clearTimeout(timer)
  }

  if (!response.ok) {
    if(response.status===401&&path.startsWith('/api/v1/farm/')&&!['/api/v1/farm/overview','/api/v1/farm/auth/login','/api/v1/farm/auth/register'].includes(path))
      window.dispatchEvent(new Event('km:session-expired'))
    const detail = payload?.error
    const fields = Array.isArray(detail?.fields) ? detail.fields.filter((field: unknown) => typeof field === 'string') : []
    throw new ApiError(response.status, typeof detail?.message === 'string' ? detail.message : label + ' unavailable (HTTP ' + response.status + ').', fields)
  }
  if (payload === null) throw new Error(label + ' returned an invalid response. Please try again.')
  return payload as T
}
