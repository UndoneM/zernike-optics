from pathlib import Path
from playwright.sync_api import sync_playwright
from hashlib import sha256
with sync_playwright() as playwright:
 b=playwright.chromium.launch(channel='msedge')
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:(errors.append(str(e)),print(e.stack)))
 p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri(),wait_until='domcontentloaded')
 p.wait_for_timeout(950)
 ev=p.evaluate
 assert ev("sign121.D(-10)===10 && sign121.z(-10)===10")
 for w in [320,360,390,480,510,600,720,900,1100,1280,1440]:
  p.set_viewport_size(dict(width=w,height=900));p.wait_for_timeout(180)
  bounds=ev("""()=>[toggle79,document.querySelector('#guide>a'),sign121===window.sign121?document.querySelector('#sign121'):null].map(e=>[Math.round(e.getBoundingClientRect().x),Math.round(e.getBoundingClientRect().right)])""")
  assert bounds[0][1]<=bounds[1][0] and bounds[1][1]<=bounds[2][0],bounds
 ev("plane.value=35;plane.oninput();plane16.value=-52;plane16.oninput();cfg68.elements.quality.value='quick';cfg68.elements.steps.value=4;joint78.click();mode120.value='auto';run68.click()")
 p.wait_for_function("status68.innerText.includes('已完成') && !!inspect68.querySelector('table')",timeout=60000)
 ev("scrub68.value=1;scrub68.dispatchEvent(new Event('input'))");p.wait_for_timeout(1300)
 import numpy as np
 from io import BytesIO
 with p.expect_download() as d:ev("save100.click()")
 ar=np.loadtxt(d.value.path(),delimiter=',',skiprows=1)
 ar[:,2]=1e-6+5*(ar[:,2]-1e-6)
 assert abs(np.ptp(ar[:,2])*1e9-1000)<1e-6
 stream=BytesIO()
 np.savetxt(stream,ar,delimiter=',',header='X_m,Y_m,Z_m',comments='')
 ev('openXYZ98.click()')
 p.locator('#xyz98').set_input_files(dict(name='PV1000.csv',mimeType='text/csv',buffer=stream.getvalue()))
 ev('fit98.click()')
 p.wait_for_function("notice98.textContent.includes('PV 1000.000')")
 print(ev('notice98.textContent'))
 ev(r"""extent90.value='custom';customShots90.value='-104,0\n0,0\n104,0';mesh90.value=19;comp90.value='compare';loop10490.value='servo';metric90.value='focus';start90.click()""")
 p.wait_for_function("!start90.disabled",timeout=90000)
 print(ev("state90.textContent"))
 def dump(id):
  with p.expect_download(timeout=5000) as d:ev(id+'.click()')
  return sha256(d.value.path().read_bytes()).hexdigest()
 def outputs():
  return [dump(x) for x in ['traj90','exportPath90','save90','allCsv106','save68']]+[sha256(ev("[images68,all16,one16,six67,old67,now67,real10,flat21,thick21,base63,new63].map(c=>c.toDataURL()).join('')").encode()).hexdigest()]
 assert '741' in ev('state90.textContent')
 a=outputs()
 original=ev("document.querySelector('.values90').innerText")
 def cell():
  return ev("""()=>Number([...document.querySelectorAll('.values90>div')].find(e=>e.textContent.startsWith('离焦 D')).querySelector('b').textContent)""")
 value=cell()
 assert abs(value)>0

 for id in ['def121','pos121','def121','pos121']:
  ev(id+'.click()');p.wait_for_timeout(200)
  assert ev("wafer124.textContent===sign121.fmt(sign121.z(+wafer124.dataset.wafer124))+' nm'")
  print(ev("[read121_browse119.innerText,read121_three.innerText,document.querySelector('.values90').innerText.match(/离焦.{0,12}/s)?.[0]]"))
  assert cell()==ev("sign121.D("+str(-value)+")")
  other=outputs()
  print('invariant', [v==w for v,w in zip(a,other)])
  assert a==other
 ev("def121.click();start90.click()")
 p.wait_for_function("!start90.disabled",timeout=90000)
 assert outputs()==a
 print('Recomputed with reversed signs: matching data')
 assert not errors
 b.close()
