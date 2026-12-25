"""A small MCP server for Lab 2: the catalog of a town library. It needs nothing but Python.

Claude Code starts it and talks to it over standard input and output, one JSON message a line.
Real projects use an MCP library for this part. Here you can read all of it.
"""
import json
import os
import sys

import answers
from descriptions import DESCRIPTIONS

BOOKS = {"dune": 2, "emma": 1, "ulysses": 0}
LOANS = {"M-100": 3, "M-200": 5}                 # M-200 already has the most loans allowed

TOOLS = [
    {"name": "find_book", "description": DESCRIPTIONS["find_book"],
     "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"]}},
    {"name": "borrow_book", "description": DESCRIPTIONS["borrow_book"],
     "inputSchema": {"type": "object", "required": ["title", "member_id"],
                     "properties": {"title": {"type": "string"}, "member_id": {"type": "string", "description": "Looks like M-100"}}}},
]


def call(name, args):
    if os.environ.get("CATALOG", "up") == "down":
        return answers.catalog_is_down()
    title = args.get("title", "").strip().lower()
    if name == "find_book":
        if title not in BOOKS:
            return answers.nothing_found(args.get("title"))
        return answers.found({"title": title.title(), "copies_on_shelf": BOOKS[title]})
    if name == "borrow_book":
        if LOANS.get(args.get("member_id"), 0) >= 5:
            return answers.too_many_loans(args.get("member_id"))
        return answers.found({"title": title.title(), "borrowed_by": args.get("member_id")})
    raise KeyError(name)


def handle(message):
    method = message.get("method")
    if method == "initialize":
        return {"protocolVersion": message["params"]["protocolVersion"], "capabilities": {"tools": {}},
                "serverInfo": {"name": "library", "version": "1.0"}}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        return call(message["params"]["name"], message["params"].get("arguments", {}))
    return {}


if __name__ == "__main__":
    for line in sys.stdin:
        message = json.loads(line)
        if "id" in message:                       # a message with no id is only a notice
            print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "result": handle(message)}), flush=True)
