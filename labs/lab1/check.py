"""Checks choice.py: the warranty check comes first, and the customer gets an answer."""
from desk import run

steps = run("My brakes squeak. When can you fix them?", show=False)
tests = [
    ("the first call is check_warranty", steps[0] == "check_warranty"),
    ("Claude can use another tool after it", "find_slot" in steps),
    ("the customer gets an answer", steps[-1] == "text"),
]
for name, good in tests:
    print(("PASS  " if good else "FAIL  ") + name)
