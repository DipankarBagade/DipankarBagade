"""Independent synthetic dispatch model; intentionally retains known defects."""
from dataclasses import dataclass, field

@dataclass
class Load:
    driver: str = 'D-17'
    status: str = 'ASSIGNED'
    last_ts: int = -1
    seen: set = field(default_factory=set)
    history: list = field(default_factory=list)
    notifications: int = 0
    manual_lock: bool = False

    def event(self, event_id, driver, ts, stop, inside=True):
        if event_id in self.seen: return 'duplicate'
        if driver != self.driver: return 'wrong_driver'
        if ts <= self.last_ts: return 'stale'
        if self.manual_lock: return 'manual_review'
        if not inside: return 'outside'
        new = {('ASSIGNED','pickup'):'AT_PICKUP', ('IN_TRANSIT','delivery'):'AT_DELIVERY'}.get((self.status,stop))
        if new is None: return 'invalid_transition'
        self.seen.add(event_id)
        self.last_ts = ts
        self.status = new
        self.history.append((event_id,new))
        self.notifications += 1
        return 'accepted'


def probe(case, load, args, expected, before=None):
    result = load.event(*args)
    actual = (result,load.status,len(load.history),load.notifications)
    ok = actual == expected
    print(f'{case}: {"PASS" if ok else "FAIL"} | expected={expected!r} | actual={actual!r}')
    return ok


def run():
    replay = Load(); replay.event('E1','D-17',100,'pickup')
    collision = Load(); collision.event('E1','D-17',100,'pickup')
    return [
        probe('A01',Load(),('E1','D-17',100,'pickup'),('accepted','AT_PICKUP',1,1)),
        probe('A02',replay,('E1','D-17',100,'pickup'),('duplicate','AT_PICKUP',1,1)),
        probe('A03',Load(status='IN_TRANSIT',last_ts=200),('E2','D-17',100,'delivery'),('stale','IN_TRANSIT',0,0)),
        probe('A04',Load(),('E1','D-99',100,'pickup'),('wrong_driver','ASSIGNED',0,0)),
        probe('A05',Load(),('E1','D-17',100,'pickup',False),('outside','ASSIGNED',0,0)),
        probe('A06',Load(),('E1','D-17',100,'delivery'),('invalid_transition','ASSIGNED',0,0)),
        probe('A07',Load(status='IN_TRANSIT'),('E1','D-17',100,'delivery'),('accepted','AT_DELIVERY',1,1)),
        probe('A08',Load(manual_lock=True),('E1','D-17',100,'pickup'),('manual_review','ASSIGNED',0,0)),
        probe('A09',Load(),('','D-17',100,'pickup'),('invalid_event_id','ASSIGNED',0,0)),
        probe('A10',Load(),('E2','D-17',float('nan'),'pickup'),('invalid_timestamp','ASSIGNED',0,0)),
        probe('A11',collision,('E1','D-99',101,'delivery'),('event_conflict','AT_PICKUP',1,1)),
    ]

if __name__ == '__main__':
    results=run(); print(f'{sum(results)} passed, {len(results)-sum(results)} failed')
    raise SystemExit(0 if all(results) else 1)
