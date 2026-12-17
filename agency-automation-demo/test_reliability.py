import unittest
from datetime import datetime,timedelta,timezone
from reliability import DeliveryError, deliver_with_retry, weekly_report
class ReliabilityTests(unittest.TestCase):
    def test_retry_429(self):
        calls=[]; waits=[]
        def send():
            calls.append(1)
            if len(calls)==1: raise DeliveryError(429)
            return 'ok'
        self.assertEqual(deliver_with_retry(send,sleep=waits.append)['attempts'],2)
        self.assertEqual(waits,[1])
    def test_retry_exhaustion(self):
        def send(): raise DeliveryError(503)
        result=deliver_with_retry(send,sleep=lambda _:None)
        self.assertEqual(result['attempts'],3); self.assertIn('alert',result)
    def test_no_retry_400(self):
        def send(): raise DeliveryError(400)
        self.assertEqual(deliver_with_retry(send,sleep=lambda _:None)['attempts'],1)
    def test_weekly_report(self):
        now=datetime.now(timezone.utc)
        rows=[{'timestamp':(now-timedelta(days=d)).isoformat(),'team':t,'status':s} for d,t,s in [(1,'SEO','queued'),(2,'Review','review'),(8,'SEO','queued')]]
        self.assertEqual(weekly_report(rows,now),{'lead_count':2,'review_count':1,'teams':{'SEO':1,'Review':1}})
