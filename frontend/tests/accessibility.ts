import { expect, test, type Page } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'

export async function scanAccessibility(page: Page, state: string) {
  await test.step(`Axe · ${state}`, async () => {
    const { violations } = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
      .analyze()
    expect(violations.map(({ id, nodes }) => ({ id, targets: nodes.map(node => node.target) })), state).toEqual([])
  })
}
