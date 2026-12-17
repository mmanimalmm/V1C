"""Print SQL for registering new lineup IDs in V1C. Run in the project's SQL editor."""
from pathlib import Path
import json
import re
rows = json.loads((Path(__file__).resolve().parents[1] / 'data/lineups.json').read_text(encoding='utf8'))['lineups']
ids = [x['id'] for x in rows]
if not ids or len(set(ids)) != len(ids) or 'visit' in ids or not all(re.fullmatch(r'[a-zA-Z0-9_-]+', x) for x in ids):
    raise ValueError('Invalid lineup IDs')
print("insert into v1c_private.counts(event_id) values")
print(",\n".join("('"+x+"')" for x in ids))
print("on conflict (event_id) do nothing;")
