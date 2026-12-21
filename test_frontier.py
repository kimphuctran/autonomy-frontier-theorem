import unittest
import numpy as np
from frontier import frontier, optimise, roc, deficit


class Tests(unittest.TestCase):
    def test_random(self):
        rng = np.random.default_rng(1931)
        for n in range(2, 8):
            for _ in range(50):
                args = (*rng.dirichlet(np.ones(n), 2), *rng.random(3))
                self.assertAlmostEqual(frontier(*args), optimise(*args), places=7)

    def test_singular(self):
        self.assertEqual(roc([1,0],[0,1],0), 1)
        self.assertEqual(frontier([1],[1],0,1,0), 0)

    def test_uninformative(self):
        self.assertAlmostEqual(optimise([.6,.4],[.2,.8],.05,1,1,.5,.5), .15)
        self.assertAlmostEqual(frontier([1],[1],.05,.2,.3), .25)

    def test_information(self):
        self.assertAlmostEqual(deficit(1,.01), .91920686)
        self.assertEqual(deficit(1,.5), 0)
        self.assertEqual(deficit(1,0), 1)

    def test_tv(self):
        for p,q,v in [([.6,.4],[.2,.8],.15),([.45,.55],[.05,.95],.45)]:
            self.assertAlmostEqual(roc(p,q,.05), v)
            self.assertAlmostEqual(sum(abs(a-b) for a,b in zip(p,q))/2,.4)
