"""A pretend Claude for Lab 1. It runs on your computer, needs no key and costs nothing.

It isn't an AI. It follows a short script, but it obeys tool_choice by the same rules as the
real Messages API, and it answers in the same shape: stop_reason, content, tool_use, text.
"""

# Real models that refuse "any" and a named tool. They answer with a 400 error.
AUTO_ONLY = ("claude-opus-5-6", "claude-sonnet-5-6", "claude-opus-5-5", "claude-sonnet-5-5", "claude-fable-5-2", "claude-fable-5-1")


class BadRequest(Exception):
    pass


def _customer_text(messages):
    return next(m["content"] for m in messages if m["role"] == "user" and isinstance(m["content"], str)).lower()


def _already_called(messages):
    return [b["name"] for m in messages if m["role"] == "assistant" for b in m["content"] if b["type"] == "tool_use"]


def _best_tool(text, names):
    """The tool this pretend Claude likes best for a message."""
    for word, tool in (("please thank", "log_other"), ("squeak", "find_slot"), ("fix", "find_slot"), ("price", "quote_price"), ("cost", "quote_price"),
                       ("dropped off", "log_repair"), ("rude", "log_complaint"), ("chain and two tubes", "log_order")):
        if word in text and tool in names:
            return tool
    return None


def create(model, tools, tool_choice, messages):
    names = [t["name"] for t in tools]
    kind = tool_choice["type"]
    if kind not in ("auto", "any", "tool", "none"):
        raise BadRequest(f'400: tool_choice type "{kind}" does not exist')
    if kind in ("any", "tool") and model in AUTO_ONLY:
        raise BadRequest(f'400: {model} does not accept tool_choice "{kind}". Use "auto"')
    if kind == "tool" and tool_choice.get("name") not in names:
        raise BadRequest(f'400: tool "{tool_choice.get("name")}" is not in the tools list')

    text, called = _customer_text(messages), _already_called(messages)
    best = _best_tool(text, names)

    if kind == "none":
        pick = None
    elif kind == "tool":
        pick = tool_choice["name"]                      # it has no other option
    elif kind == "any":
        pick = best or names[0]                         # it must call something, needed or not
    else:
        pick = best if best and best not in called else None
        if "please thank" in text:                      # auto may always answer in text instead
            pick = None

    if pick:
        return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": f"toolu_{len(called) + 1}", "name": pick, "input": {}}]}
    return {"stop_reason": "end_turn", "content": [{"type": "text", "text": _reply(text, called)}]}


def _reply(text, called):
    parts = []
    if "check_warranty" in called:
        parts.append("Your bike is under warranty.")
    if "find_slot" in called:
        parts.append("We can fix it on Thursday at 10 AM.")
    if parts:
        return " ".join(parts)
    if "close" in text:
        return "We close at 6 PM."
    return "Thanks for your message. That's very kind!"
