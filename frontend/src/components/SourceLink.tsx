import type { ReactNode } from 'react'

export default function SourceLink({ url, children }: { url: string; children: ReactNode }) {
  return /^https:\/\//i.test(url)
    ? <a href={url} target="_blank" rel="noreferrer">{children}</a>
    : <span>{children}</span>
}
