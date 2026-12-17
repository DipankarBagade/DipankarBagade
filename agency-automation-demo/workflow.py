"""Offline agency lead intake reference prototype. No external requests."""
import json, re, sqlite3
from datetime import datetime, timezone

ROUTES = {'google ads':'Paid Media','seo':'SEO','shopify':'Web Development','wordpress':'Web Development','amazon':'Marketplace'}
def classify_mock(message):
    """Deterministic stand-in for a structured-output LLM; replace via injection."""
    matched = [team for term, team in ROUTES.items() if term in message.lower()]
    teams = sorted(set(matched))
    return {'team': teams[0] if len(teams)==1 else 'Review', 'confidence': .95 if len(teams)==1 else .4}

def connect(path=':memory:'):
    db=sqlite3.connect(path)
    db.execute('CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, status TEXT, payload TEXT)')
    return db

def process(db, event, classifier=classify_mock):
    event_id = str(event.get('id','')).strip()
    if not event_id: return {'status':'invalid','reason':'missing event ID'}
    old=db.execute('SELECT payload FROM events WHERE id=?',(event_id,)).fetchone()
    if old: return {'status':'duplicate','original':json.loads(old[0])}
    email=str(event.get('email','')).strip().lower()
    message=str(event.get('message','')).strip()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or not message:
        return {'status':'invalid','reason':'invalid email or empty message'}
    try:
        response=classifier(message)
        team=response['team']; confidence=float(response['confidence'])
        if team not in set(ROUTES.values())|{'Review'} or not 0<=confidence<=1: raise ValueError('invalid classifier schema')
        if confidence < .8: team='Review'
    except Exception:
        team='Review'; confidence=0
    status='review' if team=='Review' else 'queued'
    result={'id':event_id,'status':status,'team':team,'confidence':confidence,'action':'human review' if status=='review' else 'create CRM task (simulated)','follow_up':'approval required','timestamp':datetime.now(timezone.utc).isoformat()}
    # Store only routing metadata, not email/message. Unique event ID blocks replay.
    with db:
        inserted=db.execute('INSERT OR IGNORE INTO events VALUES (?,?,?)',(event_id,status,json.dumps(result))).rowcount
        if not inserted:
            return {'status':'duplicate','original':json.loads(db.execute('SELECT payload FROM events WHERE id=?',(event_id,)).fetchone()[0])}
    return result

if __name__=='__main__':
    db=connect()
    events=[{'id':'lead-001','email':'demo@example.com','message':'Need Google Ads management'}, {'id':'lead-002','email':'demo2@example.com','message':'Need help with marketing'}, {'id':'lead-001','email':'demo@example.com','message':'Need Google Ads management'}]
    for event in events: print(json.dumps(process(db,event)))
