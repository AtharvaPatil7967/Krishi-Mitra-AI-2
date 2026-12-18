import type { Page } from '@playwright/test'
const labels={overview:'Overview',farm:'My Farm',market:'Market',assistant:'Ask AI',
  disease:'Leaf screening',selling:'Selling simulator',weather:'Weather and crop risk',knowledge:'Research and schemes'} as const
export async function mobileNavigate(page:Page,id:keyof typeof labels){
  const navigation=page.getByRole('navigation',{name:'Main navigation'})
  if(['disease','selling','weather','knowledge'].includes(id)){
    await navigation.locator('summary').click()
  }
  await navigation.getByRole('link',{name:labels[id],exact:true}).click()
}
