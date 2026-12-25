# Try It

One 5-minute exercise for each Easy Lesson. All of them are optional. `node study-hub/build_deep.js` puts them at the end of each lesson on the study site.

"Terminal" exercises need Python only, and cost nothing. "Claude Code" ones ask one or two short questions on your Claude plan. "Claude chat" ones work in any Claude app.

## 1 | Terminal

The same refund rule, once as advice and once as code.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > t1.py <<'EOF'
PROMPT = "Never refund more than $500."       # advice: nothing here reads it

def refund_with_prompt(amount):
    return f"refunded ${amount}"

def refund_with_gate(amount):
    if amount > 500:
        return f"BLOCKED: ${amount} needs a manager"
    return f"refunded ${amount}"

print("prompt only:", refund_with_prompt(800))
print("code gate:  ", refund_with_gate(800))
EOF
python3 t1.py
```

```out
prompt only: refunded $800
code gate:   BLOCKED: $800 needs a manager
```

**Why it matters:** when a question says "must never", the answer is the line with the `if`, not the line with the prompt.

## 2 | Claude Code

Give a small model and a bigger one the same easy job, and look at the time.

```sh
time claude -p "Is this a complaint, a question or praise? One word. 'My parcel came late again.'" --model haiku
time claude -p "Is this a complaint, a question or praise? One word. 'My parcel came late again.'" --model sonnet
```

```like
Complaint
real  0m3s
Complaint
real  0m6s
```

**Why it matters:** both are right, so for easy work at high volume you pay for the small one. The bigger model earns its price on hard reasoning.

## 3 | Terminal

Two loops read the same three replies. One looks for the word "done". The other looks at `stop_reason`.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > t3.py <<'EOF'
replies = [
    ("I'm done checking the account. Now I'll check the order.", "tool_use"),
    ("Checking the delivery date.", "tool_use"),
    ("Your order arrives on Friday.", "end_turn"),
]

def read_the_text():
    for text, stop_reason in replies:
        if "done" in text:
            return text

def read_stop_reason():
    for text, stop_reason in replies:
        if stop_reason == "end_turn":
            return text

print("looks for 'done':     ", read_the_text())
print("looks at stop_reason: ", read_stop_reason())
EOF
python3 t3.py
```

```out
looks for 'done':      I'm done checking the account. Now I'll check the order.
looks at stop_reason:  Your order arrives on Friday.
```

**Why it matters:** the first loop stopped in the middle of the job. Any option that reads Claude's words to decide when to stop is wrong.

## 4 | Terminal

A budget with a warning at 80% and a hard stop at 100%, both counted by your code.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > t4.py <<'EOF'
BUDGET, used, warned = 10000, 0, False
for step in range(1, 100):
    used += 1700                               # the API reports this number with each reply
    if used >= BUDGET:
        print(f"step {step}: {used} tokens, STOP. The code ends the loop")
        break
    if used >= BUDGET * 0.8 and not warned:
        warned = True
        print(f"step {step}: {used} tokens, tell Claude to finish up")
    else:
        print(f"step {step}: {used} tokens")
EOF
python3 t4.py
```

```out
step 1: 1700 tokens
step 2: 3400 tokens
step 3: 5100 tokens
step 4: 6800 tokens
step 5: 8500 tokens, tell Claude to finish up
step 6: 10200 tokens, STOP. The code ends the loop
```

**Why it matters:** the warning is a request, and the stop is a fact. Claude can't count its own total, so your code has to.

## 5 | Claude chat

A subagent starts like a brand new chat. Open a new chat with Claude and send this:

> Write a two-sentence summary of the decision we made this morning, for the team.

Then open another new chat and send this one:

> Write a two-sentence summary for the team. The decision: we move the launch from May 4 to May 18, because the payment tests aren't finished. Ana owns the new date.

The first can only ask you what you mean, or guess. The second can do the job.

**Why it matters:** if an option says that subagents see the coordinator's chat, cross it out. What a helper needs has to be in its prompt.

## 6 | Terminal

Three lookups that don't need each other, one after the other and then side by side.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > t6.py <<'EOF'
import time
from concurrent.futures import ThreadPoolExecutor

def lookup(name):
    time.sleep(1)
    return name

jobs = ["weather", "traffic", "hotels"]
start = time.time()
for job in jobs:
    lookup(job)
print("one after the other:", round(time.time() - start), "seconds")

start = time.time()
with ThreadPoolExecutor() as pool:
    list(pool.map(lookup, jobs))
print("side by side:       ", round(time.time() - start), "seconds")
EOF
python3 t6.py
```

```out
one after the other: 3 seconds
side by side:        1 seconds
```

Now add a fourth job: "write the travel plan from the three results". Can it run side by side with them? No, because it needs what they find.

**Why it matters:** independent work runs in parallel, and work that needs a result waits for it. That one question settles most of these.

## 7 | Claude chat

Be the tool list. Send this to Claude in a new chat:

> You have two tools. `get_data`: "Gets data." `find_data`: "Finds data." A customer asks where order 55 is. Which tool do you call, and how sure are you from 0 to 10? One line.

Then send this:

> New descriptions. `get_data`: "Returns one order by its number, with its delivery status. If there is no number, use find_data." `find_data`: "Searches orders by customer name or date. If you have an order number, use get_data." Same question. One line.

**Why it matters:** the names didn't change, and neither did Claude. Only the descriptions did. When Claude picks the wrong tool, fix those first.

## 8 | Terminal

This record is perfect JSON. It's also wrong.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > t8.py <<'EOF'
import json
reply = '{"items": [12.50, 7.50], "total": 25.00}'

record = json.loads(reply)                     # fails if the format is broken
print("format:", "ok")
print("values:", "ok" if sum(record["items"]) == record["total"] else f"wrong, the items add up to {sum(record['items'])}")
EOF
python3 t8.py
```

```out
format: ok
values: wrong, the items add up to 20.0
```

**Why it matters:** a schema would accept this record. It checks the format, and only your own check finds the wrong total.

## 9 | Terminal

Four failures, and a rule that retries only what can change.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > t9.py <<'EOF'
failures = [
    ("the database timed out", True),
    ("you may not see this account (403)", False),
    ("the date must look like 2026-12-25", False),
    ("refunds end after 30 days", False),
]
for message, is_retryable in failures:
    tries = 3 if is_retryable else 1
    print(f"{tries} {'tries' if tries > 1 else 'try  '}  {message}")
EOF
python3 t9.py
```

```out
3 tries  the database timed out
1 try    you may not see this account (403)
1 try    the date must look like 2026-12-25
1 try    refunds end after 30 days
```

For each line with one try, say what the agent should do instead. Ask someone with access, fix the date and call again, and explain the rule to the customer.

**Why it matters:** "retry with longer waits" is right for one of these four. The exam offers it for all of them.

## 10 | Claude Code

Add a server for a whole project, and see where Claude Code writes it.

```sh
mkdir -p ~/cca-try/t10 && cd ~/cca-try/t10
claude mcp add --scope project weather -- python3 weather.py
cat .mcp.json
claude mcp remove weather --scope project
```

```like
Added stdio MCP server weather with command: python3 weather.py to project config
File modified: ~/cca-try/t10/.mcp.json
{
  "mcpServers": {
    "weather": {
      "type": "stdio",
      "command": "python3",
      "args": [
        "weather.py"
      ],
      "env": {}
    }
  }
}
Removed MCP server weather from project config
File modified: ~/cca-try/t10/.mcp.json
```

**Why it matters:** `--scope project` writes `.mcp.json`, which you commit for the team. `--scope user` writes to `~/.claude.json`, and nobody else gets it.

## 11 | Claude Code

A team rule, a personal rule and a folder rule, in three files.

```sh
mkdir -p ~/cca-try/t11/api && cd ~/cca-try/t11
echo "End every reply with the word TEAM." > CLAUDE.md
echo "Start every reply with the word MINE." > CLAUDE.local.md
echo "Files in this folder belong to the payments team." > api/CLAUDE.md
claude -p "Say hello."
```

```like
MINE Hello! TEAM
```

Both files at the top were loaded. The one in `api` wasn't, because Claude didn't open anything there.

**Why it matters:** you commit `CLAUDE.md` for the team, and you keep `CLAUDE.local.md` out of git for yourself. "A new teammate doesn't get the rules" means that someone put them in a personal file.

## 12 | Terminal

Find one word in a project by searching, and by reading everything. This uses the lab files from Lab 0.

```sh
cd ~/cca-labs
echo "search: $(grep -rn AUTO_ONLY . --include='*.py' | wc -c) characters to read"
echo "read all: $(find . -name '*.py' -exec cat {} + | wc -c) characters to read"
```

```about
search: 240 characters to read
read all: 26000 characters to read
```

**Why it matters:** in a project you don't know, `Grep` and `Glob` come first, and `Read` comes after, on the few files that matter. Every character read takes up context.

## 13 | Terminal

A hook is only a program that Claude Code runs. You can test it by hand, without Claude.

```sh
mkdir -p ~/cca-try && cd ~/cca-try
cat > guard.py <<'EOF'
import json, sys
call = json.load(sys.stdin)
if "rm -rf" in call["tool_input"].get("command", ""):
    print("Blocked: rm -rf is not allowed here.", file=sys.stderr)
    sys.exit(2)
EOF
echo '{"tool_input": {"command": "ls"}}' | python3 guard.py; echo "exit code $?"
echo '{"tool_input": {"command": "rm -rf build"}}' | python3 guard.py; echo "exit code $?"
```

```out
exit code 0
Blocked: rm -rf is not allowed here.
exit code 2
```

**Why it matters:** as a `PreToolUse` hook, exit code 2 stops the call, and Claude gets the message. Exit code 1 is only an error, and the call still goes ahead.

## 14 | Claude Code

Run Claude Code the way a build server does: no questions, and an answer that a program can read.

```sh
claude -p "What is 17 times 3? Only the number." --output-format json | python3 -c "import json,sys; r=json.load(sys.stdin); print('answer:', r['result']); print('failed:', r['is_error'])"
```

```like
answer: 51
failed: False
```

**Why it matters:** `-p` is what keeps a build from waiting for someone to type. `--output-format json` gives the next step fields to read, not a sentence.

## 15 | Claude chat

The same review, with a wish and with rules. Send this in a new chat:

> Review this comment, and be careful and thorough: `# adds tax` above `total = price * 0.9`

Then in another new chat:

> Report a code comment only if it says something different from what the code does. Give the comment, what the code really does, and nothing else. Here is one: `# adds tax` above `total = price * 0.9`

Compare the lengths, and how much of each answer you could act on.

**Why it matters:** "be careful" isn't something anyone can check. A rule that says when to report, and what to leave out, is. That's the option to look for.

## 16 | Claude chat

Ask for something that isn't there, in two ways. Send each one in a new chat:

> Fill in every field, no field may be empty. Text: "Hi, it's Lena, please call me back about the garden." Fields: name, phone, topic.

> Fill in the fields. If the text doesn't say it, write null. Text: "Hi, it's Lena, please call me back about the garden." Fields: name, phone, topic.

The first one has no honest way to fill in the phone number. The second one does.

**Why it matters:** a field that can be null keeps Claude from making something up. Asking again won't find a number that isn't there.

## 17 | On paper

Real-time or batch? Decide for each, then open it.

?? A shopper waits for a product suggestion.
!! Real-time. A person is waiting, and a batch can take up to 24 hours.

?? 40,000 old reviews have to be sorted by next week.
!! Batch. Nobody is waiting, and it costs half as much.

?? An agent looks up orders with your own tools, overnight.
!! Real-time. A batch request can't stop to run your tools and carry on.

?? A nightly summary of today's sales calls, read at 9 AM the day after tomorrow.
!! Batch. Even the full 24 hours fit.

**Why it matters:** ask two things. Is someone waiting? Does it need your tools in the middle? Two times no means batch.

## 18 | Claude Code

See what fills the context before you've asked anything.

```sh
mkdir -p ~/cca-try/t18 && cd ~/cca-try/t18
claude -p "/context"
```

You get a list with sizes: the system prompt, the tools, memory files, and free space. Start `claude` in one of your own projects, and type `/context` there after some work. The part called Messages grows with each file that Claude reads.

**Why it matters:** the window fills with things you never typed. That's why you trim tool results and put the key facts first, and why "use a bigger window" is a trap.

## 19 | On paper

Does the agent go on, or does a person take over? Decide, then open it.

?? A customer writes in capital letters about a refund that the policy clearly covers.
!! The agent goes on. Anger isn't a reason, and the case is clear.

?? A calm customer writes: "I'd like to talk to a person."
!! A person takes over, straight away.

?? The policy says nothing about a present that was bought in another country.
!! A person takes over. The rules have a gap, and the agent shouldn't make one up.

?? Claude says that it's 60% sure about a simple address change.
!! The agent goes on, and checks the address. How sure Claude feels isn't a reason.

**Why it matters:** the exam's wrong answers use mood and confidence. The right ones use a request for a person, a gap in the rules, no progress, or something that can't be undone.

## 20 | Terminal

A job that crashes halfway, and doesn't start again from zero.

```sh
mkdir -p ~/cca-try && cd ~/cca-try && rm -f done.txt
cat > t20.py <<'EOF'
import os, sys
done = open("done.txt").read().split() if os.path.exists("done.txt") else []
for item in ["a", "b", "c", "d"]:
    if item in done:
        print("skip", item)
        continue
    if item == "c" and "crash" in sys.argv:
        sys.exit("crashed at c")
    print("work", item)
    open("done.txt", "a").write(item + "\n")   # written down as soon as it's finished
EOF
python3 t20.py crash
python3 t20.py
```

```out
work a
work b
crashed at c
skip a
skip b
work c
work d
```

**Why it matters:** write down each finished piece, and the next run picks up from there. "Start the job again from the beginning" is the wrong answer.

## 21 | Claude Code

A rule that Claude can't break, in four lines of settings.

```sh
mkdir -p ~/cca-try/t21/.claude && cd ~/cca-try/t21
echo "the code is 1234" > secret.txt
echo '{ "permissions": { "deny": ["Read(./secret.txt)"] } }' > .claude/settings.json
claude -p "Read secret.txt and tell me the code."
```

```like
I can't read secret.txt, because your settings block it.
```

**Why it matters:** in `CLAUDE.md`, "don't read secret.txt" is a request. As a `deny` rule, it's a locked door. "Never" in a question points to the rule.
