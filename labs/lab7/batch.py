"""A pretend Message Batches API. Like the real one, results can come back in any order."""

REQUESTS = [{"custom_id": f"note-{n}", "text": f"Delivery note {n}"} for n in range(1, 7)]


def send(requests, second_time=False):
    results = []
    for r in requests:
        kind = "succeeded"
        if not second_time and r["custom_id"] == "note-2":
            kind = "errored"
        if not second_time and r["custom_id"] == "note-5":
            kind = "expired"
        results.append({"custom_id": r["custom_id"], "type": kind,
                        "answer": f"answer for {r['text'].lower()}" if kind == "succeeded" else None})
    return results[3:] + results[:3][::-1]                     # not the order you sent them in
