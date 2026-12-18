export type ReplayOption = {
  commodity: string
  market: string
  variety: string
  grade: string | null
  commodity_id: string
  market_id: string
  variety_id: string | null
  horizon_days: number
  origins: string[]
}

export type Provenance = {
  source_id: string
  source_url: string
  collected_at: string
  freshness: string
}

export const seriesKey = (option: ReplayOption) =>
  JSON.stringify([option.commodity_id, option.market_id, option.variety_id, option.grade])

export type OfficialPrice = {
  market: string; state: string; district: string; commodity: string; variety: string; grade: string
  minimum: string; modal: string; maximum: string; unit: 'INR_PER_QUINTAL' | 'INR_PER_KG'
  observed_on: string; retrieved_at: string; publication_id: string; source_url: string
  attribution: string; license_url: string; observation_age_days: number
  freshness: 'reported_today' | 'previously_reported' | 'delayed'
  cadence: 'unverified' | 'reviewed_age_threshold'
}
export type OfficialPage = { items: OfficialPrice[]; next_offset: number | null }
