from pathlib import Path
import json
import sys

p = Path(__file__).resolve().parent / 'datasets' / sys.argv[1]
state = json.loads((p / 'progress.json').read_text())
rows = state['completed']
out = dict(passed=sum(r['success'] for r in rows), attempted=len(rows), planned=state['total'],
           current=state['current'], failures=[dict(id=r['id'], reason=r['failure']) for r in rows if not r['success']])
if state['current'] and (p / state['current'] / 'progress.json').exists():
    r = json.loads((p / state['current'] / 'progress.json').read_text())
    out['live'] = {k: r[k] for k in ['phase', 'sim_s', 'support_N', 'handle_height_m', 'hold_s']}
print(json.dumps(out))
