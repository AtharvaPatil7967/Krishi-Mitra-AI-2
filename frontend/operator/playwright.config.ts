import { defineConfig } from '@playwright/test'
export default defineConfig({ testDir: '.', testMatch: 'report.spec.ts', workers: 1,
  use: {channel:'msedge',headless:true,proxy:{server:'http://127.0.0.1:1',bypass:'127.0.0.1,localhost'},serviceWorkers:'block'}, outputDir:'../test-results/evaluation' })
