"""Local delivery and reporting simulation; no third-party calls."""
import time
from datetime import datetime, timedelta, timezone

class DeliveryError(Exception):
    def __init__(self, status):
        self.status = status
        super().__init__(f'HTTP {status}')

def deliver_with_retry(send, attempts=3, sleep=time.sleep):
    for i in range(attempts):
        try:
            return {'delivery':'delivered','attempts':i+1,'result':send()}
        except DeliveryError as exc:
            retryable = exc.status == 429 or 500 <= exc.status <= 599
            if not retryable or i+1 == attempts:
                return {'delivery':'failed','attempts':i+1,'alert':f'Manual review: HTTP {exc.status}'}
            sleep(2**i)
    raise ValueError('attempts must be positive')

def weekly_report(rows, now=None):
    now = now or datetime.now(timezone.utc)
    start = now - timedelta(days=7)
    totals = {'lead_count':0,'review_count':0,'teams':{}}
    for row in rows:
        timestamp = datetime.fromisoformat(row['timestamp'])
        if not start <= timestamp <= now:
            continue
        totals['lead_count'] += 1
        totals['review_count'] += row['status'] == 'review'
        team = row['team']
        totals['teams'][team] = totals['teams'].get(team,0)+1
    return totals
