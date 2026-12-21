import unittest
from detect import plan
from score import norm, intersection, area
from recognize import warp
import numpy as np
class DenseTests(unittest.TestCase):
 def test_short(self): self.assertEqual(plan(800),[(0,800,0,800)])
 def test_partition(self):
  p=plan(5656);self.assertEqual(len(p),8);self.assertEqual(p[0][2],0);self.assertEqual(p[-1][3],5656)
  for a,b in zip(p,p[1:]):self.assertEqual(a[3],b[2]);self.assertGreaterEqual(a[1]-b[0],192)
  for x0,x1,lo,hi in p:self.assertTrue(x0<=lo<hi<=x1)
 def test_ownership(self):
  p=plan(5656)
  for x in range(5656):self.assertEqual(sum(lo<=x<hi for _,_,lo,hi in p),1)
 def test_unicode(self):self.assertEqual(norm(' E\u0301\t Test '),'é test')
 def test_geometry(self):
  self.assertEqual(intersection([0,0,3,3],[2,2,6,6]),1)
  self.assertEqual(intersection([0,0,3,3],[4,4,6,6]),0)
  self.assertEqual(area([5,2,3,6]),0)
 def test_crop_shape(self):
  x=np.full((10,20,3),17,dtype=np.uint8);y=warp(x,[[0,0],[12,0],[12,6],[0,6]])
  self.assertEqual(y.shape,(6,12,3));self.assertTrue(np.all(y==17))
if __name__=='__main__':unittest.main()
