"""Run python tests/test_optics.py from the repository root. Requires Node.js and NumPy."""
import json
import subprocess
import unittest
from pathlib import Path

import numpy as np

# Compile complete declaration candidates so both destructured and named
# input parameters work. No DOM scripts or copied worker implementation.
NODE = r"""
const fs = require('fs');
const html = fs.readFileSync(process.argv[1], 'utf8');
const start = html.search(/function\s+compute73\s*\(/);
if(start < 0) throw Error('compute73 missing');
const src = html.slice(start).split(/<\/script\s*>/i)[0];
let compute;
for(const end of src.matchAll(/}/g)){
  try {
    compute = new Function('"use strict";return ('+src.slice(0,end.index+1)+'\n)')();
    break;
  } catch(e) { if(!(e instanceof SyntaxError)) throw e }
}
if(!compute) throw Error('cannot extract compute73');
for(const input of JSON.parse(fs.readFileSync(0,'utf8'))){
  const r = compute(input);
  if(r.N!==128 || r.D!==384 || r.before.length!==128**2 ||
     !r.before.every(Number.isFinite) || !r.after.every(Number.isFinite) ||
     r.before.some((x,i)=>x!==r.after[i])) throw Error('invalid preview');
  process.stdout.write(JSON.stringify([Array.from(r.before),r.weights,r.final,r.theta])+'\n');
}
"""
BOX = [0, 0, 66, 42]
A, B = [.31, -.17, 2], [-.47, .23, 5]
CASES = {}


def case(name, rects=None, source=None, radius=0, **changes):
    c = dict(na=.35, modes=[[2, 0]], fields=[dict(w=1, pos=0, a=[0])],
             threshold=.36, E=1.2, edge=100, mag=4, pol='scalar')
    c['lambda'] = 13.5
    for key in 'focus tilt driftX driftY flare wing halo halo2 oob sens ghost blur diff jx jy height alpha beta'.split():
        c[key] = 0
    c.update(changes)
    CASES[name] = dict(c=c, rects=rects or [BOX], source=source or [[0, 0, 1]],
                       mode='preview', opts=dict(radius=radius))


case('base')
case('shift', [[15, -9, 66, 42]])
case('union', [[-12, 0, 42, 42], [12, 0, 42, 42]])
case('open', [[0, 0, 384, 384]], [A, B], pol='unpol')
case('a', source=[A])
case('b', source=[B])
case('mix', source=[A, B])
case('scale', source=[A[:2]+[20], B[:2]+[50]])
case('radius', radius=.2)
case('quad', source=[[x, y, 1] for x, y in [(2**.5/10, 0), (-2**.5/10, 0),
                                            (0, 2**.5/10), (0, -2**.5/10)]])
for shape in ['ellipse', 'triangle']:
    case(shape, [[6, -3, 72, 54, shape]])
for pol in ['x', 'y', 'unpol']:
    case(pol, source=[A], pol=pol)
case('phase', source=[B], focus=55, fields=[dict(w=1, pos=0, a=[.71])])
case('fields', source=[B], fields=[dict(w=3, pos=0, a=[0]), dict(w=1, pos=1, a=[.71])], tilt=55)
case('diff', diff=4)


def reference(name):
    """Continuous aperture quadrature and direct plane waves at 289 probes."""
    data = CASES[name]
    c = data['c']
    cx, cy, w, h, *kind = data['rects'][0]
    sx, sy, _ = data['source'][0]
    na, wl = c['na'], c['lambda']
    f = 384*na/wl
    orders = np.arange(-int(np.ceil(2*f)), int(np.ceil(2*f))+1)
    i, j = np.meshgrid(orders, orders)
    x, y = i/f+sx, j/f+sy
    valid = x*x+y*y <= 1
    i, j, x, y = [a[valid] for a in (i, j, x, y)]
    # Integrate horizontal chords exactly and vertical coordinate by Gauss.
    t, weights = np.polynomial.legendre.leggauss(64)
    width = np.full_like(t, w)
    if kind == ['ellipse']:
        weights *= np.pi/2*np.cos(t*np.pi/2)
        width *= np.cos(t*np.pi/2)
        t = np.sin(t*np.pi/2)
    elif kind == ['triangle']:
        width *= (1-t)/2
    k = 2j*np.pi/384
    coeff = (np.sinc(np.outer(i, width)/384)*width *
             np.exp(k*np.outer(j, h*t/2))) @ weights * (h/2/384**2)
    r2 = x*x+y*y
    z = np.sqrt(1-na**2*r2)
    opd = c['focus']*(z-1)+c['fields'][0]['a'][0]*np.sqrt(3)*(2*r2-1)
    coeff *= np.exp(2j*np.pi*opd/wl)
    vec = np.ones((len(i), 1))
    if c['pol'] in ('x', 'y'):
        # Resolve incident polarization onto radial and azimuthal unit vectors.
        angle = np.arctan2(y, x)
        a, b = np.cos(angle), np.sin(angle)
        radial, tangent = (a, -b) if c['pol']=='x' else (b, a)
        vec = np.column_stack((a*z*radial-b*tangent, b*z*radial+a*tangent,
                               -na*np.sqrt(r2)*radial))
    u, v = np.meshgrid(np.arange(-72, 73, 9), np.arange(-72, 73, 9))
    waves = np.exp(-k*(np.outer(u-cx, i)+np.outer(v-cy, j)))
    return (abs(waves @ (coeff[:, None]*vec))**2).sum(axis=1).reshape(u.shape)


class Physics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run = subprocess.run(['node', '-e', NODE, str(Path(__file__).resolve().parents[1] / 'index.html')],
                             input=json.dumps(list(CASES.values())), text=True,
                             stdout=subprocess.PIPE, check=True, timeout=60)
        cls.images, cls.meta = {}, {}
        for name, line in zip(CASES, run.stdout.splitlines(), strict=True):
            pixels, *meta = json.loads(line)
            cls.images[name] = np.array(pixels).reshape(128, 128)
            cls.meta[name] = meta

    def same(self, a, b):
        np.testing.assert_allclose(a, b, atol=2e-12, rtol=0)

    def test_symmetry(self):
        img = self.images['base']
        for axis in (0, 1):
            self.same(img, np.roll(np.flip(img, axis), 1, axis))

    def test_translation(self):
        self.same(self.images['shift'], np.roll(self.images['base'], (-3, 5), (0, 1)))

    def test_union(self):
        self.same(self.images['union'], self.images['base'])

    def test_source(self):
        p = self.images
        self.same(self.meta['mix'][0], [2/7, 5/7])
        self.same(p['mix'], (2*p['a']+5*p['b'])/7)
        self.same(p['scale'], p['mix'])
        self.same(p['open'], 1)
        self.same(p['radius'], p['quad'])

    def test_fields(self):
        p = self.images
        self.same(p['fields'], (3*p['b']+p['phase'])/4)

    def test_polarization(self):
        p = self.images
        self.same(p['unpol'], (p['x']+p['y'])/2)
        self.assertGreater(abs(p['x']-p['y']).max(), 1e-4)

    def test_diffusion(self):
        p = self.images
        self.same(p['diff'].mean(), p['base'].mean())
        self.assertLess(p['diff'].std(), p['base'].std())

    def test_direct(self):
        for name in ['base', 'a', 'b', 'phase', 'x', 'y', 'ellipse', 'triangle']:
            with self.subTest(name=name):
                err = abs(self.images[name][40:89:3, 40:89:3]-reference(name)).max()
                print(f'{name:10} max abs error {err:.6g}')
                # Curved and sloping boundaries use finite strips in the worker.
                self.assertLess(err, .003 if name in ('ellipse', 'triangle') else 2e-12)

    def test_metrics(self):
        x, y = np.meshgrid(np.arange(-126, 127, 3), np.arange(-126, 127, 3))
        for name in ['base', 'ellipse', 'triangle']:
            _, stats, theta = self.meta[name]
            self.same(theta, .3)
            u, v = (x-6)/36, (y+3)/27
            goal = {'base': (abs(x)<=33)&(abs(y)<=21),
                    'ellipse': u*u+v*v<=1+1e-15,
                    'triangle': (abs(v)<=1)&(2*abs(u)+v<=1+1e-15)}[name]
            hit = self.images[name][22:107, 22:107]>=.3
            for key, mask in [('area', goal), ('over', hit & ~goal),
                              ('under', goal & ~hit), ('error', hit ^ goal)]:
                self.assertEqual(stats[key], 9*mask.sum(), (name, key))


if __name__ == '__main__':
    unittest.main(verbosity=2)
