import { expect, test } from '@playwright/test'
import { scanAccessibility } from './accessibility'

test('synthetic published official prices show exact identity, chronology and attribution', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 780 })
  await page.route('**/api/v1/markets/latest-reported?*', route => route.fulfill({
    json: { next_offset: null, items: [{
      state: 'Maharashtra', district: 'Pune', market: 'Synthetic fixture yard ', commodity: 'Tomato',
      variety: 'Fixture variety', grade: 'Local', minimum: '100.0000', modal: '120.1250', maximum: '150.0000',
      unit: 'INR_PER_QUINTAL', observed_on: '2026-11-24', retrieved_at: '2026-11-24T12:10:00Z',
      published_at: '2026-11-24T12:12:00Z', publication_id: '236d1733-3e82-4bbe-b39a-485662afcaf9',
      source_url: 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070',
      attribution: 'Synthetic attribution fixture', license_url: 'https://www.data.gov.in/Godl',
      observation_age_days: 1, freshness: 'previously_reported', cadence: 'unverified',
    }] },
  }))
  await page.goto('/#market')
  const section = page.getByRole('region', { name: 'Latest reported mandi prices' })
  await expect(section.getByRole('rowheader')).toContainText('Tomato · Synthetic fixture yard')
  await expect(section.getByText('Fixture variety · Local')).toBeVisible()
  await expect(section.getByText(/100 \/ 120\.125 \/ 150 INR\/quintal/)).toBeVisible()
  await expect(section.getByText('2026-11-24')).toBeVisible()
  await expect(section.getByText(/Previously reported/)).toBeVisible()
  await expect(section.getByRole('link', { name: 'Government price source' })).toHaveAttribute('href', /^https:\/\/api\.data\.gov\.in/)
  await expect(section).toContainText('Synthetic attribution fixture')
  await scanAccessibility(page, 'Published official price fixture')
})
