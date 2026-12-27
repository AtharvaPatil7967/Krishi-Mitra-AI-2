import { defineConfig, loadEnv, type Plugin } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

function browserPolicy(): Plugin {
  let apiOrigin = ''
  return {
    name: 'farmer-dashboard-content-policy',
    apply: 'build',
    configResolved(config) {
      const base = config.env.VITE_API_BASE_URL || '/'
      if (loadEnv(config.mode, config.root, "VERCEL").VERCEL && !/^https:\/\/[a-z0-9.-]+\/?$/.test(base)) {
        throw new Error('Set VITE_API_BASE_URL to the HTTPS API origin for Vercel.')
      }
      if (/[\\\s]/.test(base)) throw new Error('Invalid API base URL.')
      if (base.startsWith('/') && !base.startsWith('//')) return
      const url = new URL(base)
      if (url.protocol === 'http:' && !['localhost', '127.0.0.1'].includes(url.hostname)) {
        throw new Error('Remote APIs require HTTPS.')
      }
      if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.search || url.hash) {
        throw new Error('Configure a credential-free HTTP(S) API base URL.')
      }
      apiOrigin = url.origin
    },
    transformIndexHtml() {
      const policy = [
        "default-src 'none'", "base-uri 'none'", "object-src 'none'", "form-action 'self'",
        "script-src 'self'", "style-src 'self'", "font-src 'self'", "img-src 'self' blob: data:",
        "connect-src 'self' " + apiOrigin,
      ].join('; ')
      return [{ tag: 'meta', attrs: { 'http-equiv': 'Content-Security-Policy', content: policy }, injectTo: 'head-prepend' }]
    },
  }
}

export default defineConfig({
  plugins: [react(), tailwindcss(), browserPolicy()],
  server: { fs: { deny: ['.env', '.env.*', '*.{crt,pem,key,p12,pfx,cer,der}', '.npmrc', '.yarnrc.yml', '**/.git/**', '**/.local/**'] }, host: '127.0.0.1', port: 5173, strictPort: true },
})
