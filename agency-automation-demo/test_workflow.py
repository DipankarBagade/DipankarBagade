import unittest
from workflow import connect, process
class WorkflowTests(unittest.TestCase):
    def setUp(self): self.db=connect(); self.e={'id':'x','email':'lead@example.com','message':'Need SEO'}
    def tearDown(self): self.db.close()
    def test_route(self): self.assertEqual(process(self.db,self.e)['team'],'SEO')
    def test_duplicate(self):
        process(self.db,self.e); self.assertEqual(process(self.db,self.e)['status'],'duplicate')
    def test_invalid_email(self): self.assertEqual(process(self.db,{**self.e,'email':'wrong'})['status'],'invalid')
    def test_ambiguous(self): self.assertEqual(process(self.db,{**self.e,'message':'SEO and Google Ads'})['status'],'review')
    def test_classifier_failure(self):
        def fail(_): raise TimeoutError()
        self.assertEqual(process(self.db,self.e,fail)['status'],'review')
    def test_bad_schema(self): self.assertEqual(process(self.db,self.e,lambda _: {'team':'UNKNOWN','confidence':2})['status'],'review')
    def test_low_confidence(self): self.assertEqual(process(self.db,self.e,lambda _: {'team':'SEO','confidence':.3})['status'],'review')
    def test_no_id(self): self.assertEqual(process(self.db,{**self.e,'id':''})['status'],'invalid')
    def test_pii_not_stored(self):
        process(self.db,self.e); self.assertNotIn('lead@example.com',self.db.execute('SELECT payload FROM events').fetchone()[0])
if __name__=='__main__': unittest.main()
