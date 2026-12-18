import { useState } from 'react'
import { languages,useLocale } from '../locales'
import { voiceProvider } from '../services/voice'

export default function VoiceInput(){
  const {t,locale}=useLocale()
  const [state,setState]=useState('')
  return <details className="voice-status">
    <summary>{t('Voice input')}</summary>
    <p>{t('Your question stays in the text box until you send it.')}</p>
    <p>{t('Selected language')} <span lang={locale}>{languages[locale]}</span></p>
    <button type="button" onClick={()=>void voiceProvider.availability(locale).then(result=>setState(result.reason))}>{t('Check voice availability')}</button>
    {state&&<p role="status">{t(state)}</p>}
  </details>
}
