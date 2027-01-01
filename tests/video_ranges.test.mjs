// Run with node --test tests/video_ranges.test.mjs. No video assets or server needed.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

const source=readFileSync(new URL('../sw.js',import.meta.url),'utf8')
const scope='https://example.invalid/tutorial/'
const video=Uint8Array.from({length:21},(_,i)=>i+32)
const clips=['first','second','last']
function serve(mode){
 const self={registration:{scope}}
 let retries=0
 async function fetch(path,options={}){
  if(path.startsWith('media.json'))return Response.json([clips,video.length,8])
  const i=clips.indexOf(path)
  assert.ok(i>=0)
  const bytes=video.slice(8*i,8*i+8)
  if(options.cache==='reload')retries++
  if(!options.headers?.Range||mode==='ignore')return new Response(bytes)
  if(mode==='reject')return new Response(null,{status:416})
  if(mode==='error')throw new TypeError('Transport failed')
  const [a,b]=options.headers.Range.slice(6).split('-').map(Number)
  const length=mode==='wrong-size'?bytes.length-1:bytes.length
  const data=mode==='wrong-size'?new Uint8Array(b-a+1):bytes.slice(a,b+1)
  return new Response(data,{status:206,headers:{'Content-Range':`bytes ${a}-${b}/${length}`}})
 }
 runInNewContext(source,{self,fetch,URL,Response,ReadableStream})
 return {get retries(){return retries},async read(range){
  const request=new Request(scope+'course.mp4',{headers:{Range:`bytes=${range}`}})
  let response
  self.onfetch({request,respondWith(r){response=r}})
  return await response
 }}
}
for(const mode of ['valid','ignore','reject','wrong-size','error']){
 test('cross-clip seek with '+mode+' range response',async()=>{
  const server=serve(mode)
  const r=await server.read('6-18')
  assert.equal(r.status,206)
  assert.equal(r.headers.get('Content-Range'),'bytes 6-18/21')
  assert.deepEqual(new Uint8Array(await r.arrayBuffer()),video.slice(6,19))
  assert.equal(server.retries,['reject','wrong-size','error'].includes(mode)?1:0)
 })
}
test('short final clip and out-of-bounds offset',async()=>{
 const server=serve('valid')
 const r=await server.read('18-')
 assert.deepEqual(new Uint8Array(await r.arrayBuffer()),video.slice(18))
 assert.equal(server.retries,0)
 assert.equal((await server.read('21-')).status,416)
})
