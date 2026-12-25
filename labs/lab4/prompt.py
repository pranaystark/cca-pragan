"""Builds the text your app would send to Claude, and counts which exact details are still in it.

    python3 prompt.py full | window | short | long | facts         a report
    python3 prompt.py facts --print                                the text itself
"""
import json
import sys

from chat import CHAT, LONG_SUMMARY, MUST_KEEP, SHORT_SUMMARY

LAST_FOUR = "\n".join(f"{who}: {text}" for who, text in CHAT[-4:])


def build(way):
    if way == "full":
        return "\n".join(f"{who}: {text}" for who, text in CHAT)
    if way == "window":
        return LAST_FOUR
    if way == "short":
        return f"SUMMARY: {SHORT_SUMMARY}\n{LAST_FOUR}"
    if way == "long":
        return f"SUMMARY: {LONG_SUMMARY}\n{LAST_FOUR}"
    from facts import CASE_FACTS
    return f"CASE FACTS (exact, use these values):\n{json.dumps(CASE_FACTS, indent=1)}\nSUMMARY: {SHORT_SUMMARY}\n{LAST_FOUR}"


if __name__ == "__main__":
    text = build(sys.argv[1])
    if "--print" in sys.argv:
        print(text)
    else:
        kept = 0
        for name, value in MUST_KEEP.items():
            here = value in text
            kept += here
            print(f"  {'kept' if here else 'LOST':<6}{name:<20}{value}")
        print(f"{sys.argv[1]}: {kept} of {len(MUST_KEEP)} exact details, {len(text.split())} words sent")
