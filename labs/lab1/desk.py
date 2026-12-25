"""The bike shop's assistant. It asks choice.py which tool_choice to send with each request."""
import os
import sys

import pretend_claude as claude
from choice import choose

MODEL = os.environ.get("MODEL", "claude-sonnet-5")
TOOLS = [
    {"name": "check_warranty", "description": "Says whether this customer's bike is under warranty."},
    {"name": "find_slot", "description": "Finds the next free time in the workshop."},
    {"name": "quote_price", "description": "Gives the price of a repair that isn't under warranty."},
]


def run(question, limit=6, show=True):
    messages = [{"role": "user", "content": question}]
    steps = []
    for number in range(1, limit + 1):
        choice = choose(number)
        response = claude.create(model=MODEL, tools=TOOLS, tool_choice=choice, messages=messages)
        block = response["content"][0]
        label = choice["type"] if choice["type"] != "tool" else "tool: " + choice["name"]
        steps.append(block.get("name", "text"))
        if show:
            print(f"request {number}  tool_choice = {label:<22}", end="")
            print(f"calls {block['name']}" if block["type"] == "tool_use" else f"says: {block['text']}")
        if response["stop_reason"] != "tool_use":
            return steps                                      # Claude has answered, so the loop ends
        messages.append({"role": "assistant", "content": response["content"]})
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": block["id"], "content": "done"}]})
    if show:
        print(f"STOPPED after {limit} requests. Claude never got to answer the customer.")
    return steps + ["stopped"]


if __name__ == "__main__":
    try:
        run(sys.argv[1])
    except claude.BadRequest as error:
        print("ERROR", error)
