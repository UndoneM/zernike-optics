"""Run python tests/verify_exposure.py with NumPy, Playwright and Edge. BROWSER_CHANNEL can select chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import numpy as np
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL','msedge'))
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 # Instrument only the in-memory test page.
 html=(Path(__file__).resolve().parents[1] / 'index.html').read_text('utf8').replace('function engine68(c){','window.run119=engine68;window.params119=params;window.grid119=()=>({cfg,grid,optimal78,result,measure,aimed78});function engine68(c){')
 html=html.replace("function render16(){","window.inspect119=()=>({curve:curve16,sets:sets16.map(s=>s.w),flat:flatK21,thick:thickK21,norm:norm17,pitch:pitch17});function render16(){")
 p.route('http://localhost:19119/',lambda route:route.fulfill(body=html,content_type='text/html'))
 p.goto('http://localhost:19119/',wait_until='domcontentloaded')
 p.wait_for_timeout(1100)
 ev=p.evaluate
 ev("flareCD119.value=37;flareCD119.onchange()")
 data=ev('fields68(0).prev')
 assert [data[x] for x in ['flare','oob','sens','ghost']]==[20,15,1.5,80],data
 print('flare bridge OK')
 c=ev('params119()')
 print('inputs',c['lambda'],c['na'],c['mag'],c['width'],c['length'],c['modes'][:5])
 def run(**kw):
  return ev("""c=>{let r=run119(c);return [r.D,r.N,r.all.map(f=>f.data.map(d=>[Array.from(d.line),Array.from(d.air),d.dose&&Array.from(d.dose),d.parts&&Array.from(d.parts)]))]}""",dict(c,**kw))
 a=[0]*64
 clean=dict(steps=1,source='axis',fields=[dict(w=1,pos=0,a=a)],pol='scalar',height=0,edge=100,jx=0,jy=0,flare=0,oob=0,diff=0,focus=0,dz=47,orders='all')
 D,n,frames=run(**clean)
 for z,frame in zip([-47,0,47],frames):
  # Direct Rayleigh plane-wave sum for a rectangular mask array.
  F=D*c['na']/c['lambda']
  i,j=np.mgrid[-int(F):int(F)+1,-int(F):int(F)+1];keep=i*i+j*j<=F*F
  i,j=i[keep],j[keep]
  centers=(np.arange(c['count'])-(c['count']-1)/2)*c['pitch']
  coeff=c['length']*c['width']/D**2*np.sinc(i*c['length']/D)*np.sinc(j*c['width']/D)*np.exp(2j*np.pi*j[:,None]*centers/D).sum(1)
  phase=np.exp(2j*np.pi*z/c['lambda']*(np.sqrt(1-(i*i+j*j)*(c['lambda']/D)**2)-1))
  exp=np.abs((coeff*phase)@np.exp(2j*np.pi*j[:,None]*(np.arange(n)/n-.5)))**2
  for d in frame:np.testing.assert_allclose(exp,d[0],atol=1e-11)
  print('independent direct sum H/V z',z,'max error',np.max(abs(exp-frame[0][0])))
 shifted=[0,.3,-.2,.55,1.2]+[0]*59
 k=dict(clean,source='disk',samples=2,height=32,flare=4,oob=5,sens=1.5,jx=1,jy=2,diff=3,driftX=2,fields=[dict(w=1,pos=-1,a=a),dict(w=3,pos=1,a=shifted)])
 _,n,s=run(**k)
 for ii in [0,2]:
  _,_,t=run(**dict(k,steps=0,focus=(ii-1)*47))
  for d in range(2):np.testing.assert_allclose(s[ii][d][0],t[0][d][0],atol=1e-11)
 for d in range(2):
  line,air,dose,parts=s[1][d]
  assert np.isfinite(dose).all()
  assert np.isclose(sum(parts),run(**dict(k,steps=0,jx=0,jy=0,flare=0,oob=0,diff=0))[2][0][d][0][n//2])
  assert np.isclose(np.mean(dose),np.mean(run(**dict(k,steps=0,oob=0))[2][0][d][2])*1.075)
 print('slice/2D equality, field contributions, dose conservation OK')
 for shape in ['H','V','dot']:
  for w in [4,4.1,8,20,100]:
   ev("""([v,w])=>{target17.value=v;wide17.value=w;wide17.onchange()}""",[shape,w])
   p.wait_for_timeout(100)
   assert ev('[all16,one16,old67,now67,six67,flat21,thick21].every(e=>e.map71[0].every(x=>Number.isFinite(x)&&x>=0))')
   assert ev("document.querySelector('#box_arcTarget67 input').value")==str(w)
   if w in [4,4.1]:print(shape,w,ev("all16.map71[0][8256]"))
 for shape in ['H','V','dot']:
  for thick in [False,True]:
   ev("""([shape,thick])=>{target17.value=shape;wide17.value=20;out21.value=3;az21.selectedIndex=1;wide17.onchange();if(toggleB21.checked!==thick)toggleB21.click()}""",[shape,thick])
   q=ev('inspect119()')
   if shape!='dot':
    assert abs(sum(w for x,y,w in q['flat'])*q['pitch']**2/441-3600)<1e-7
   for z in [-120,0,120]:
    a,bv=ev("""z=>{plane16.value=z;plane16.dispatchEvent(new Event('input'));return [all16.map71[0][8256],inspect119().curve[300+z/2]]}""",z)
    assert abs(a-bv)<1e-8,(shape,thick,z,a,bv)
 ev("gap65.value=12;gap65.oninput()");p.wait_for_timeout(200)
 print(ev('lineRead65.innerText'))
 assert '连通' in ev('lineRead65.innerText')
 ev("run68.click()")
 p.wait_for_function("status68.innerText.includes('已完成')",timeout=120000)
 assert ev('doseRow119.hidden && !scrub68.disabled')
 print('focus-only OK',errors)
 ev("joint78.click();lo78.value=30;hi78.value=60;step78.value=5;run68.click()")
 p.wait_for_function("!doseRow119.hidden && !back78.hidden && !!inspect68.querySelector('table')",timeout=120000)
 def snapshot():
  return ev("[scrub68.value,doseScrub119.value,kpi68.innerText,images68.toDataURL()]")
 optimum=snapshot()
 ev("doseScrub119.value=0;doseScrub119.dispatchEvent(new Event('input'))")
 p.wait_for_function("doseRead119.textContent.includes('30 mJ')")
 after=snapshot()
 assert after[0]==optimum[0] and after[2]!=optimum[2] and after[3]!=optimum[3]
 ev("scrub68.value=0;scrub68.dispatchEvent(new Event('input'))")
 p.wait_for_function("scrub68.value==='0' && focus68.textContent.includes('-80') && !!inspect68.querySelector('table')")
 ev("back78.click()")
 p.wait_for_function("!!inspect68.querySelector('table')")
 assert snapshot()==optimum
 print('Joint sweep and return to optimum OK')
 ev("lo78.value=1;hi78.value=2;step78.value=.1;mode120.value='auto';mode120.dispatchEvent(new Event('input',{bubbles:true}));run68.click()")
 p.wait_for_function("status68.innerText.includes('已完成') && grid119().cfg.auto120",timeout=120000)
 assert ev("manual120.hidden && !help120.hidden")
 for aim in ['HV','H','V']:
  p.select_option('#target78',aim,force=True)
  answer=ev("""()=>{
   const {cfg,result,optimal78:o,aimed78,measure}=grid119()
   let min=Infinity
   for(const f of result.all){
    const lines=aimed78(f.data)
    for(let k=200;k<=800;k++){
     const m=lines.map(d=>measure(d.line,k/10))
     if(m.every(d=>d.pass))min=Math.min(min,Math.max(...m.map(d=>d.worst)))
    }
   }
   return [cfg.doses78[o.j],o.cd,min,o.ok,result.all[o.i].z,cfg.aim78]
  }""")
  print(aim,answer,flush=True)
  E,cd,dense,ok,z,selected=answer
  assert selected==aim and E>2 and ok and cd<=dense+1e-7
 assert not errors,errors
 b.close()
