self.oninstall=()=>self.skipWaiting()
self.onactivate=e=>e.waitUntil(clients.claim())
self.onfetch=e=>{
 const u=new URL(e.request.url)
 if(u.href.split('?')[0]!==new URL('course.mp4',registration.scope).href)return
 e.respondWith(streamVideo(e.request,u.search))
}
async function streamVideo(req,q){
 const [parts,size,step]=await (await fetch('media.json'+q)).json()
 const range=req.headers.get('Range')?.match(/bytes=(\d+)-(\d*)/)
 let pos=range?+range[1]:0,end=Math.min(size-1,range?.[2]?+range[2]:size-1)
 if(pos>end)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+size}})
 const headers={'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':end-pos+1}
 if(range)headers['Content-Range']='bytes '+pos+'-'+end+'/'+size
 const body=new ReadableStream({async pull(c){
 const i=Math.floor(pos/step),r=await fetch(parts[i])
 if(!r.ok)throw Error()
 const b=new Uint8Array(await r.arrayBuffer()).subarray(pos%step,end-i*step+1)
 if(!b.length)throw Error()
 pos+=b.length;c.enqueue(b)
 if(pos>end)c.close()
 }})
 return new Response(body,{status:range?206:200,headers})
}
