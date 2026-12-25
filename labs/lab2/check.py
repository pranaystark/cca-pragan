"""Checks answers.py: can Claude tell the four situations apart?"""
import json

import answers

down, none, loans = answers.catalog_is_down(), answers.nothing_found("Holes"), answers.too_many_loans("M-200")


def body(result):
    try:
        data = json.loads(result["content"][0]["text"])
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


tests = [
    ("an outage is an error", down["isError"] is True),
    ("an outage says that a retry can help", body(down).get("isRetryable") is True),
    ("a search that found nothing is NOT an error", none["isError"] is False),
    ("a broken rule is an error", loans["isError"] is True),
    ("a broken rule says that a retry can't help", body(loans).get("isRetryable") is False),
    ("a broken rule gives a reason to pass on", len(body(loans).get("message", "")) > 20),
]
for name, good in tests:
    print(("PASS  " if good else "FAIL  ") + name)
