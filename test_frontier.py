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

    def test_pooled_peak(self):
        from robust import robust, adversary_lp
        for cbar in (.6248888888888888,.35333333333333333):
            args=[np.array([.5,.5]),np.array([1/3,2/3]),.05,.5,.4,.98,cbar,.02]
            value,d,j=robust(*args)
            self.assertAlmostEqual(value,adversary_lp(*args),places=9)
            np.testing.assert_allclose(j,.05/(cbar+.02))
            np.testing.assert_allclose(d,0.,atol=1e-10)

    def test_randomised_tails(self):
        from joint_audit import I, K, GRID, band, evaluate
        from scipy.special import ndtr
        p,q=ndtr(1-GRID),ndtr(-GRID)
        for k in (0.,.25,2.0):
            lower,upper=band(p,q,.02,(.75,.95),(.08,.14),k)
            actual=evaluate(p,q,.9,.1,k)
            self.assertTrue(np.all(lower<=actual+1e-12))
            self.assertTrue(np.all(upper>=actual-1e-12))
            self.assertTrue(np.all(upper[2:,I==K]==0.))

    def test_permutation_cost(self):
        from paired import evaluate, product
        joint=np.array([[[.2,.1],[.1,.2],[.1,.3]],[[.05,.2],[.1,.25],[.3,.1]]])
        dec=np.array([.1,.0,.1,.0,.1,.4,.2,.6,.0])
        r=evaluate(joint,dec,.02)
        independent=evaluate(product(joint),dec,.02)
        q=joint[1].sum(axis=1)
        w=dec[6:]-dec[3:6]
        c=joint[1,:,1]/q
        np.testing.assert_allclose(r[2:4],independent[2:4])
        self.assertAlmostEqual(r[4]-independent[4],q@((w-q@w)*(c-q@c)),places=12)

if __name__=='__main__':
    unittest.main()
