// Local-only rehearsal adapter. No public listener or dynamic upstream.
import {createGzip} from 'node:zlib'
import http from 'node:http'
import https from 'node:https'
import {readFileSync} from 'node:fs'
import {X509Certificate,createHash} from 'node:crypto'
const host='127.0.0.1', origin='https://127.0.0.1:18443'
const cert=readFileSync(process.argv[2]),key=readFileSync(process.argv[3])
const pin=createHash('sha256').update(new X509Certificate(cert).publicKey.export({format:'der',type:'spki'})).digest('base64')
const redirect=http.createServer((req,res)=>{
  if(req.headers.host!==host+':18080')return res.writeHead(421).end()
  res.writeHead(308,{location:origin+req.url}).end()
})
const proxy=https.createServer({cert,key,minVersion:'TLSv1.2'},(req,res)=>{
  if(req.headers.host!==host+':18443')return res.writeHead(421).end()
  if(!/^\/(?:$|assets\/|health$|api\/v1\/)/.test(req.url))return res.writeHead(404).end()
  if(req.url.startsWith('/api/v1/farm/') && req.method!=='GET' && req.headers.origin!==origin)
    return res.writeHead(403).end()
  const headers={'x-forwarded-proto':'https'}
  for(const name of ['accept','cookie','content-length','content-type','origin','x-km-farm'])
    if(req.headers[name]!==undefined) headers[name]=req.headers[name]
  const upstream=http.request({host,port:18130,method:req.method,path:req.url,headers},reply=>{
    const gzip=req.url.startsWith('/assets/') && reply.statusCode===200 &&
        /\bgzip\b/.test(req.headers['accept-encoding']||'') && /javascript|text\/css/.test(reply.headers['content-type']||'')
    if(gzip){
      delete reply.headers['content-length']
      reply.headers['content-encoding']='gzip'
      reply.headers.vary='Accept-Encoding'
    }
    res.writeHead(reply.statusCode,reply.headers)
    reply.on('error',()=>res.destroy())
    if(gzip) reply.pipe(createGzip()).pipe(res)
    else reply.pipe(res)
  })
  upstream.setTimeout(90000,()=>upstream.destroy())
  upstream.on('error',()=>res.headersSent?res.destroy():res.writeHead(502).end())
  res.on('close',()=>upstream.destroy())
  req.on('error',()=>upstream.destroy())
  req.pipe(upstream)
})
redirect.listen(18080,host,()=>proxy.listen(18443,host,()=>console.log(pin)))
process.stdin.resume()
process.stdin.on('end',()=>process.exit())

