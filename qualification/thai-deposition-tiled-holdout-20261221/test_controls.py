import unittest
from infer import merge
from score import score, edit
def polygon(x1,y1,x2,y2):
 return [[x1,y1],[x2,y1],[x2,y2],[x1,y2]]
def proposal(quad,origin):
 return {'quad':quad,'origin':origin,'score':.8}
def textrow(id,quad,text,state='REVIEW_TEXT'):
 return dict(id=id,quad=quad,candidate={'text':text},orientations=[{'text':text}],state=state)
class Controls(unittest.TestCase):
 def test_containment(self):
  r=merge([proposal(polygon(1,1,6,6),'tile'),proposal(polygon(0,0,9,9),'full')])
  self.assertEqual(len(r),1);self.assertEqual(r[0]['merged_origins'],['full','tile'])
 def test_distinct_and_order_invariant(self):
  a=[proposal(polygon(0,0,10,5),'full'),proposal(polygon(11,0,22,5),'tile')]
  self.assertEqual(merge(a),merge(list(reversed(a))));self.assertEqual(len(merge(a)),2)
 def test_approx_oracle_one_to_one(self):
  truth=[{'box':[0,0,10,10],'id':'one','text':'ก','certain':True}]
  m=score([textrow(1,polygon(0,0,10,10),'ก'),textrow(2,polygon(0,0,10,10),'ก')],truth)
  self.assertEqual(m['certain_exact'],1);self.assertEqual(m['unmatched_proposals'],1)
 def test_hold_and_missing_penalty(self):
  truth=[{'box':[0,0,10,10],'id':'one','text':'กก','certain':True},{'box':[20,20,30,30],'id':'two','text':'ข','certain':True}]
  m=score([textrow(1,polygon(0,0,10,10),'กก','HOLD')],truth)
  self.assertEqual(m['certain_exact'],0);self.assertEqual(m['certain_edits'],3);self.assertEqual(m['certain_localized'],1)
 def test_unicode_edit(self):
  self.assertEqual(edit('ก้','ก'),1)
if __name__=='__main__':unittest.main()
