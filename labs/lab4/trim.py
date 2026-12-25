"""An order lookup returns far more than Claude needs. keep.py says which fields to pass on."""
import json

from keep import KEEP

ORDER = {f"internal_field_{n:02}": f"system value {n}" for n in range(1, 36)}
ORDER.update({"order": "R-2114", "item": "bookshelf", "status": "resent", "arrives_by": "2027-01-19", "note": "ring the bell"})

trimmed = {k: v for k, v in ORDER.items() if k in KEEP}
before, after = len(json.dumps(ORDER)), len(json.dumps(trimmed))
print(f"fields: {len(ORDER)} -> {len(trimmed)}")
print(f"characters in the context: {before} -> {after}, for every lookup, on every later request")
print(json.dumps(trimmed))
