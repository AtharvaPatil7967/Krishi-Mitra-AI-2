// Public certificate readback only, confined to a current disposable K5 release.
import fs from 'node:fs'
import path from 'node:path'
import {X509Certificate,createHash} from 'node:crypto'
const id=process.argv[2]
if(!/^[0-9a-f]{32}$/.test(id))throw Error('Invalid release')
const root=path.resolve('.local/staging',id)
const dirs=fs.readdirSync(root,{withFileTypes:true}).filter(x=>x.isDirectory()&&/^tmp[a-zA-Z0-9_-]+$/.test(x.name))
if(dirs.length!==1)throw Error('Active HTTPS rehearsal required')
const cert=new X509Certificate(fs.readFileSync(path.join(root,dirs[0].name,'server.pem')))
if(!cert.checkIP('127.0.0.1'))throw Error('Wrong test address')
process.argv[2]=createHash('sha256').update(cert.publicKey.export({format:'der',type:'spki'})).digest('base64')
await import('./browser.mjs')

