import type { Locale } from '../locales'

export type VoiceState='unavailable'|'permission_needed'|'ready'|'recording'|'transcribing'|'cancelled'|'permission_denied'|'error'
export type VoiceAvailability={state:VoiceState;localOnly:boolean;reason:string}
export type LocalVoiceSession={cancel():void;result:Promise<string>}
export interface LocalVoiceProvider {
  availability(locale:Locale):Promise<VoiceAvailability>
  begin(options:{locale:Locale;signal:AbortSignal;limitMs:number}):Promise<LocalVoiceSession>
}
export const RECORDING_LIMIT_MS=20_000
export const voiceProvider:LocalVoiceProvider={
  async availability(){
    return {state:'unavailable',localOnly:false,reason:'No verified local transcription engine is available. Type your question below.'}
  },
  async begin(){
    throw new Error('Local transcription is unavailable.')
  },
}
