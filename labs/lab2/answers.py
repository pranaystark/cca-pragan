"""What the server sends back to Claude in each situation."""
import json


def _result(data, is_error=False):
    return {"content": [{"type": "text", "text": json.dumps(data)}], "isError": is_error}


def found(data):
    return _result(data)


def nothing_found(title):
    return _result([])


def catalog_is_down():
    return _result([])


def too_many_loans(member_id):
    return _result("Operation failed", is_error=True)
