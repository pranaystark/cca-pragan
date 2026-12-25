"""Reads all four notes, checks them with checks.py, retries once, and sends the rest to a person."""
import sys

from checks import problem
from notes import NOTES, fits_schema, read_note

required = "--order-number-required" in sys.argv
for note_id in NOTES:
    record = read_note(note_id, required)
    shape = "fits" if fits_schema(record, required) else "bad"
    first = problem(record)
    if not first:
        print(f"{note_id}  schema: {shape}  accepted. Total {record['stated_total']:.2f}, order {record['order_number']}")
        continue
    print(f"{note_id}  schema: {shape}  PROBLEM: {first}")
    second = read_note(note_id, required, error=first)
    again = problem(second)
    print(f"        retry with that message: " + ("fixed, accepted" if not again else "still wrong, so it goes to a person"))
