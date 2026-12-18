import { useEffect, useState } from 'react'
import { useLocale } from '../locales'
import { getHealth } from '../services/api'

export default function ConnectionStatus() {
  const {t}=useLocale()
  const [state, setState] = useState<'loading' | 'online' | 'error'>('loading')
  const [detail, setDetail] = useState('')
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    let active = true
    setState('loading')
    getHealth().then(data => {
      if (active) { setDetail(`Version ${data.version} · Health check passed`); setState('online') }
    }).catch((error: Error) => {
      if (active) { setDetail(error.message); setState('error') }
    })
    return () => { active = false }
  }, [attempt])
  return <section className="connection" aria-label="Backend connection">
    <div role="status" aria-live="polite">
      
      <p className={`connection-title ${state}`}><span aria-hidden="true" className="status-dot" />{t(state === 'loading' ? 'Checking backend…' : state === 'online' ? 'Backend connected' : 'Backend unavailable')}</p>
      <p className="connection-detail">{state === 'loading' ? t('Contacting the local service.') : detail}</p>
    </div>
    <button className="retry" disabled={state === 'loading'} onClick={() => setAttempt(value => value + 1)}>{t(state === 'loading' ? 'Checking…' : 'Check again')} <span aria-hidden="true">↻</span></button>
  </section>
}
