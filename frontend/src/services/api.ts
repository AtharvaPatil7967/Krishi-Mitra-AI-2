import type { HealthResponse } from '../types/health'
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV ? 'http://127.0.0.1:8000' : '')).replace(/\/+$/, '')

let pending:Promise<HealthResponse>|undefined
export function getHealth(){
  pending??=readHealth().finally(()=>{pending=undefined})
  return pending
}

async function readHealth(): Promise<HealthResponse> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}/health`, { signal: AbortSignal.timeout(5000), cache: 'no-store' })
  } catch {
    throw new Error('Cannot reach the backend. Start the backend service, then retry. If it is running, check the API URL and CORS settings.')
  }
  if (!response.ok) throw new Error(`Backend returned HTTP ${response.status}. Please retry shortly.`)
  let data: HealthResponse
  try { data = await response.json() } catch { throw new Error('Backend returned an invalid health response.') }
  if (data?.status !== 'ok' || data?.application !== 'Krishi Mitra AI' || typeof data?.version !== 'string') {
    throw new Error('Backend returned an unexpected health response.')
  }
  return data
}
