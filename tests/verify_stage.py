"""Check RPY direction, sign conventions, scan defocus and actual six-axis commands."""
from pathlib import Path
import csv,sys,json
import numpy as np
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1] / 'index.html').as_uri(),wait_until='domcontentloaded',timeout=90000)
 ev=p.evaluate
 p.wait_for_function("!!window.stage125",timeout=12000)
 for i,z in [(5,1),(6,0)]:
  ev(f'cases122.children[{i}].click()')
  v=json.loads(ev('answer122.dataset.values'))
  print('mask +16 nm',v)
  assert abs(v[3]-z)<1e-8
 for ws in [False,True]:
  for a in [[100,0,0,0,1,0],[10,20,.002,40,-57,12],[1,-2,.04,30000,-20000,10000]]:
   xyz,back=ev('([q,ws])=>[stage125.origin(q),stage125.encode(stage125.decode(q,ws),ws)]',[a,ws])
   x,y,z,P,R,H=a
   u,v,w=-x,-y,z
   for i,j,k in [(2,0,R),(1,2,P),(0,1,H)]:
    t=k*1e-6;c=np.cos(t);s=np.sin(t);r=[u,v,w]
    r[i],r[j]=c*r[i]-s*r[j],s*r[i]+c*r[j]
    u,v,w=r
   np.testing.assert_allclose([u,v,w],xyz,atol=1e-11)
   np.testing.assert_allclose(back,a,atol=1e-11)
 def download(id):
  with p.expect_download(timeout=10000) as d:ev(id+'.click()')
  with open(d.value.path(),encoding='utf-8-sig') as f:return list(csv.DictReader(f))
 ev("input10490.value='six';input10490.dispatchEvent(new Event('input',{bubbles:true}));multi10690.value='0,0,0,0,0,0,0,0,0,0,0,0,0\\n120,1,5,.001,10,-5,2,4,20,.016,40,-20,2';run104.click()")
 rows=download('allCsv106')
 for key,ref in [('WS',[1,5,.001,.010,-.005,.002]),('RS',[4,20,.016,.04,-.02,.002])]:
  v=[float(rows[-1][k+'_'+key+'_ref_'+('mm' if i<3 else 'mrad')]) for i,k in enumerate(['xs','ys','zs','P_X','R_Y','Yaw_Z'])]
  print(key,v)
  np.testing.assert_allclose(v,ref,atol=1e-11)
 ev("extent90.value='slit';comp90.value='off';loop10490.value='off';zMask90.value=0;zBias90.value=0")
 def scan(m,w):
  ev(f"zMask90.value={m};zBias90.value={w};start90.click()")
  p.wait_for_function("!start90.disabled",timeout=90000)
  print(ev('state90.textContent'),ev('err104.textContent'))
  return np.array([float(row['focus_nm']) for row in download('save90')])
 a=scan(0,0);c=scan(16,0);d=scan(16,1)
 print('optical axis shift',np.mean(c-a),np.mean(d-a))
 np.testing.assert_allclose(c-a,1,atol=1e-6)
 np.testing.assert_allclose(d-a,0,atol=1e-6)
 assert not errors,errors
 b.close()
