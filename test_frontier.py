"""Small regression suite for the observable-decision model."""
import unittest
import numpy as np
from frontier import solve, lp, band_value, audit_radius
from verify import SENSORS, gaussian
from intersection import corner


class Frontier(unittest.TestCase):
    def test_singular(self):
        self.assertEqual(solve([1,0],[0,1],0,0,0)[0],1)
        self.assertAlmostEqual(solve([1],[1],.05,.2,.3)[0],.25)

    def test_noisy_switches(self):
        for cap in (19/128,19/72):
            values = [solve(p,q,.05,.5,cap,.9,.1)[0] for p,q in SENSORS.values()]
            self.assertAlmostEqual(*values)

    def test_sight(self):
        w,z = corner(10.,39.)
        self.assertAlmostEqual(6*w/(6-z),10.)
        self.assertAlmostEqual(5*w/(5-z),39.)

    def test_signal_dependent(self):
        u,j0,j1,f=lp([.5,.5],[1/3,2/3],.05,.5,.4,.98,[.98-.94/15,.98-.94*29/30],.02)
        self.assertAlmostEqual(u,.3142)
        self.assertAlmostEqual(f+.02*j1,.05)

    def test_charge(self):
        self.assertAlmostEqual(float(band_value(gaussian,.05,.5,.3,.9,.1,.8)),gaussian(.05))
        self.assertLess(audit_radius(877),.05)
        self.assertGreater(audit_radius(876),.05)

    def test_full_lp(self):
        rng=np.random.default_rng(42)
        for n in (2,4,8):
            for _ in range(10):
                p,q=rng.dirichlet(np.ones(n),2)
                c,a=sorted(rng.random(2))
                args=p,q,*rng.random(3),a,c,rng.random()/3
                self.assertAlmostEqual(solve(*args)[0],lp(*args)[0],places=8)

if __name__=='__main__':
    unittest.main()
