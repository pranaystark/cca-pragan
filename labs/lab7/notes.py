"""Four delivery notes, and a pretend Claude that reads them. Nothing here costs money.

The readings were written for this lab. They show the four things that really happen.
"""

NOTES = {
    "note-1": "Farm eggs 6 x 4.00 = 24.00 | Milk 10 x 1.50 = 15.00 | TOTAL 39.00 | Driver: Sam | Order no. 7001",
    "note-2": "Flour 3 x 12.00 = 36.00 | Yeast 2 x 5.00 = 10.00 | TOTAL 46.00 | Driver: Ali | Order no. 7002",
    "note-3": "Butter 5 x 8.00 = 40.00 | Cream 4 x 3.00 = 12.00 | TOTAL 62.00 | Driver: Sam | Order no. 7003",
    "note-4": "Apples 9 x 2.00 = 18.00 | TOTAL 18.00 | Driver: Kim | Order no.: see attached sheet",
}

_FIRST = {
    "note-1": {"lines": [24.00, 15.00], "stated_total": 39.00, "order_number": "7001"},
    "note-2": {"lines": [36.00, 1.00], "stated_total": 46.00, "order_number": "7002"},     # misread 10.00
    "note-3": {"lines": [40.00, 12.00], "stated_total": 62.00, "order_number": "7003"},    # the note itself is wrong
    "note-4": {"lines": [18.00], "stated_total": 18.00, "order_number": None},             # it isn't on the page
}


def read_note(note_id, order_number_required=False, error=None):
    record = dict(_FIRST[note_id])
    if note_id == "note-2" and error:                          # told exactly what is wrong, it reads again
        record["lines"] = [36.00, 10.00]
    if order_number_required and record["order_number"] is None:
        record["order_number"] = "7004"                        # forced to fill the field, it makes one up
    return record


def fits_schema(record, order_number_required=False):
    """What a JSON schema can check: the fields are there, and they have the right type."""
    number_ok = isinstance(record["order_number"], str) or (record["order_number"] is None and not order_number_required)
    return number_ok and isinstance(record["stated_total"], float) and all(isinstance(x, float) for x in record["lines"])
