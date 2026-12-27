import { defineConfig } from '@playwright/test'
const python = process.env.KM_STAGE13_CANDIDATE === '1' ? String.raw`..\.local\stage13-final\Scripts\python.exe` : String.raw`..\.venv\Scripts\python.exe`
const rehearsal = process.env.KM_STAGE13_PACKAGE
if (rehearsal && !/^[0-9a-f]{32}$/.test(rehearsal)) throw new Error('Invalid rehearsal identifier')
const backend = rehearsal ? '../.local/staging/' + rehearsal + '/package/backend' : '../backend'
const apiCommand=rehearsal || process.env.KM_STAGE13_WEATHER_REPLAY === '1'
  ? python + ` ../deploy/rehearsal_weather.py browser ${backend}`
  : python + ` ../deploy/rehearsal_weather.py browser-disabled ${backend}`
export default defineConfig({
  testDir: './tests', fullyParallel: false, workers: 1,
  use: { baseURL: 'http://127.0.0.1:5173', channel: 'msedge', headless: true,
    proxy:{server:'http://127.0.0.1:1',bypass:'127.0.0.1,localhost'}, serviceWorkers:'block' },
  webServer: [
    { command: apiCommand, url: 'http://127.0.0.1:8000/health', reuseExistingServer: false, env: { LLM_PROVIDER: 'disabled', LLM_DAILY_REQUESTS: '0', KM_WEATHER_PROVIDER:'disabled' } },
    { command: process.env.KM_BROWSER_BUILD === '1' ? 'npm run preview -- --host 127.0.0.1 --port 5173 --strictPort' : 'npm run dev', url: 'http://127.0.0.1:5173', reuseExistingServer: false, env:{npm_config_update_notifier:'false'} },
  ],
})
