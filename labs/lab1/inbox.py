"""Part 2: turn every email into a record. Nobody knows the type of an email in advance."""
import pretend_claude as claude
from inbox_choice import CHOICE

TOOLS = [{"name": n, "description": d} for n, d in (
    ("log_repair", "A bike that was left for repair."),
    ("log_complaint", "A customer who is unhappy about something."),
    ("log_order", "Parts that a customer wants to buy."),
    ("log_other", "Anything that fits none of the others."),
)]
EMAILS = [
    ("I dropped off my red bike this morning.", "log_repair"),
    ("The person at the counter was rude to me.", "log_complaint"),
    ("Please send me a chain and two tubes.", "log_order"),
    ("Please thank Ana, who fixed my bell for free!", "log_other"),
]

right = 0
for email, wanted in EMAILS:
    reply = claude.create("claude-sonnet-5", TOOLS, CHOICE, [{"role": "user", "content": email}])
    got = reply["content"][0].get("name", "no record, only text")
    right += got == wanted
    print(f"{'ok   ' if got == wanted else 'WRONG'} {email:<48} {got}")
print(f"{right} of {len(EMAILS)} emails have the right record")
