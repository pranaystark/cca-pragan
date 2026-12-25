"""Sends six requests as a batch, and matches the results with match.py."""
from batch import REQUESTS, send
from match import match, to_resend

results = send(REQUESTS)
matched = match(REQUESTS, results)
again = to_resend(REQUESTS, results)
if again:
    matched.update(match(again, send(again, second_time=True)))

right = 0
for r in REQUESTS:
    answer = matched.get(r["custom_id"])
    good = answer == f"answer for {r['text'].lower()}"
    right += good
    print(f"{'ok   ' if good else 'WRONG'} {r['custom_id']}  {answer or 'no answer'}")
print(f"{right} of {len(REQUESTS)} right. Requests sent again: {len(again)}")
