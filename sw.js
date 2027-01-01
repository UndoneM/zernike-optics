self.oninstall=()=>self.skipWaiting()
self.onactivate=e=>e.waitUntil(clients.claim())
// Pages cached before the move still request root-level clips.
const scope=new URL(self.registration.scope)
function clipPath(path){
 return /^clip-[0-9a-f]{20}\.bin$/.test(path)?'media/clips/'+path:path
}
self.onfetch=e=>{
 const u=new URL(e.request.url)
 if(u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return
 const path=u.pathname.slice(scope.pathname.length)
 if(path==='course.mp4'){
  e.respondWith(streamVideo(e.request,u.search))
  return
 }
 const mapped=clipPath(path)
 if(mapped!==path&&['GET','HEAD'].includes(e.request.method)){
  e.respondWith(fetch(mapped+u.search,{method:e.request.method,headers:e.request.headers}))
 }
}
async function streamVideo(req,q){
 const [parts,size,step]=await (await fetch('media.json'+q)).json()
 const range=req.headers.get('Range')?.match(/bytes=(\d+)-(\d*)/)
 let pos=range?+range[1]:0,end=Math.min(size-1,range?.[2]?+range[2]:size-1)
 if(pos>end)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+size}})
 const headers={'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':end-pos+1}
 if(range)headers['Content-Range']='bytes '+pos+'-'+end+'/'+size
 let reader,skip=0,remaining=0,stopped=false
 const body=new ReadableStream({async pull(c){
 while(!stopped){
 if(!reader){
 const i=Math.floor(pos/step),offset=pos%step
 remaining=Math.min(step-offset,end-pos+1)
 // A cached media.json may still contain bare filenames.
 const r=await fetch(clipPath(parts[i]),offset?{headers:{Range:'bytes='+offset+'-'+(offset+remaining-1)}}:{})
 if(!r.ok)throw Error('Video unavailable')
 skip=r.status===206?0:offset
 reader=r.body.getReader()
 if(stopped){reader.cancel();return}
 }
 const {done,value}=await reader.read()
 if(stopped)return
 if(done)throw Error('Incomplete video')
 if(skip>=value.length){skip-=value.length;continue}
 const chunk=value.subarray(skip,skip+remaining)
 skip=0;pos+=chunk.length;remaining-=chunk.length
 c.enqueue(chunk)
 if(!remaining){reader.cancel();reader=null}
 if(pos>end)c.close()
 return
 }
 },cancel(){stopped=true;return reader?.cancel()}})
 return new Response(body,{status:range?206:200,headers})
}
