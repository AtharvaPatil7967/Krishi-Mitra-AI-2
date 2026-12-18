import { build } from 'vite'
import { fileURLToPath } from 'node:url'
const local = fileURLToPath(new URL('../../.local/evaluations', import.meta.url))
await build({
  configFile: false,
  define: { 'process.env.NODE_ENV': JSON.stringify('production') },
  esbuild: { jsx: 'automatic' },
  build: {
    outDir: process.argv.includes('--l0') ? local+'/phase-l0' : process.argv.includes('--k6') ? local+'/phase-k6' : local, emptyOutDir: false, minify: true,
    lib: { entry: fileURLToPath(new URL('./report.tsx', import.meta.url)), name: 'OperatorReport', formats: ['iife'], fileName: () => 'viewer.js' }
  }
})
