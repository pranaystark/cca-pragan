"""Reads Claude Code's stream and prints the part that matters here: who was started, with what words.

    claude -p "..." --output-format stream-json --verbose | python3 show_agents.py
"""
import json
import sys
import textwrap

replies, names, answer = [], {}, ""
for line in sys.stdin:
    try:
        event = json.loads(line)
    except ValueError:
        continue
    if event.get("type") == "result":
        answer = event.get("result", "")
    if event.get("type") != "assistant":
        continue
    message, parent = event["message"], event.get("parent_tool_use_id")
    if not parent and message.get("id") not in replies:
        replies.append(message.get("id"))
    for block in message.get("content", []):
        if block.get("type") != "tool_use":
            continue
        if block["name"] in ("Agent", "Task"):
            names[block["id"]] = block["input"].get("subagent_type", "helper")
            print(f"\nReply {len(replies)}: starts {names[block['id']]}. This is ALL it is told:")
            print(textwrap.indent(textwrap.fill(block["input"].get("prompt", ""), 90), "    | "))
        elif parent:
            print(f"    {names.get(parent, 'helper')} uses {block['name']}")
        else:
            print(f"\nReply {len(replies)}: the main agent uses {block['name']} itself")
print("\nFinal answer:\n" + textwrap.indent(answer, "    "))
