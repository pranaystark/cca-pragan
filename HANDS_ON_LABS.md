# Hands-On Labs

Seven labs, one for each Deep Lesson. In each one you build something small, break it the way the exam's wrong answers would, and then fix it. Read the Deep Lesson first, then do its lab.

This file is the source. `node study-hub/build_deep.js` puts it on the study site.

---

## Lab 0: Set Up Once
<!-- id: lab_00 | minutes: 10 | needs: A Mac or Linux computer -->

**You do this once.** After that, each lab starts with one short command.

### 1. Open the Terminal

On a Mac, press **Cmd + Space**, type **Terminal** and press Return. On Ubuntu Linux, press **Ctrl + Alt + T**. Each dark box below is something to paste there. Press Return after you paste.

### 2. Get the lab files

```sh
cd ~
git clone https://github.com/pranaystark/cca-pragan.git
cp -R cca-pragan/labs ~/cca-labs
cd ~/cca-labs
python3 check_setup.py
```

If your Mac says that `git` or `python3` needs the command line developer tools, press **Install**, wait until it's done, and paste the box again.

You work in `~/cca-labs`, which is your own copy. If you break it badly, delete that folder and copy it again.

### 3. Read the result

- **OK** on each line: you're ready.
- **LATER** for Claude Code: labs 1, 4, 5 and 7 work without it. For labs 2, 3 and 6, install it with the box below, open a new Terminal window, type `claude`, and sign in with your Claude account. Then type `/exit`.
- **STOP** for an API key: run `unset ANTHROPIC_API_KEY` in that window, so that nothing is billed to the key.

```sh
curl -fsSL https://claude.ai/install.sh | bash
```

### 4. What it costs

- **Labs 1, 4, 5 and 7** run on your computer only. They cost nothing.
- **Labs 2, 3 and 6** ask Claude a few short questions through Claude Code. That counts toward your Claude plan's usage limits, like any chat. It needs no API key.
- **One optional step in Lab 1** needs a paid API key. It says so, and you can skip it.

### 5. How to work

- **Guess first.** Where you see a question with an arrow, answer it in your head before you open it. A wrong guess that you then see fail is what sticks.
- **Your output should match** the light box called "You should see". Where Claude answers in its own words, the box says so.
- **Stop at the time limit.** The Break part matters most, so do that one even on a tired day.

---

## Lab 1: tool_choice at the Bike Shop
<!-- id: lab_01 | deep: deep_01 | domain: d2 | minutes: 25 | needs: Python only | cost: Free -->

**What you'll see for yourself:** the three settings behave differently on the same question, and the setting you send on *every* request is the one that traps an agent.

You're building the assistant of a bike shop. It has three tools: `check_warranty`, `find_slot` and `quote_price`. The shop's rule is that **the warranty is checked before anything else**.

The Claude in this lab is a pretend one. It isn't an AI, but it obeys `tool_choice` by the same rules as the real API, so you can run it as often as you like for free.

### Build: start with auto (6 minutes)

Go to the lab, and create `choice.py`. It holds the one decision this lab is about.

```sh
cd ~/cca-labs/lab1
cat > choice.py <<'EOF'
def choose(request_number):
    return {"type": "auto"}
EOF
python3 desk.py "What time do you close?"
python3 desk.py "My brakes squeak. When can you fix them?"
```

```out
request 1  tool_choice = auto                  says: We close at 6 PM.
request 1  tool_choice = auto                  calls find_slot
request 2  tool_choice = auto                  says: We can fix it on Thursday at 10 AM.
```

**Why:** with `auto`, Claude decides. The first question needs no tool, so it just answers. The second needs one tool, then an answer.

This is the loop in `desk.py` that does it. Every agent has one like it:

```
for number in range(1, limit + 1):
    choice = choose(number)                          <- your choice.py
    response = claude.create(..., tool_choice=choice, messages=messages)
    if response["stop_reason"] != "tool_use":
        return                                       <- Claude has answered, so stop
    ... run the tool, add its result to messages, and go round again
```

?? The shop's rule says the warranty comes first. Did that happen?
!! No. Claude went straight to `find_slot`. With `auto`, you can ask for an order in the prompt, but nothing guarantees it.

### Break 1: use any on every request (4 minutes)

"Claude must call a tool, so I'll set `any`." Guess what happens to the closing time question before you run it.

```sh
cat > choice.py <<'EOF'
def choose(request_number):
    return {"type": "any"}
EOF
python3 desk.py "What time do you close?"
python3 desk.py "My brakes squeak. When can you fix them?"
```

```out
request 1  tool_choice = any                   calls check_warranty
request 2  tool_choice = any                   calls check_warranty
request 3  tool_choice = any                   calls check_warranty
request 4  tool_choice = any                   calls check_warranty
request 5  tool_choice = any                   calls check_warranty
request 6  tool_choice = any                   calls check_warranty
STOPPED after 6 requests. Claude never got to answer the customer.
request 1  tool_choice = any                   calls find_slot
request 2  tool_choice = any                   calls find_slot
request 3  tool_choice = any                   calls find_slot
request 4  tool_choice = any                   calls find_slot
request 5  tool_choice = any                   calls find_slot
request 6  tool_choice = any                   calls find_slot
STOPPED after 6 requests. Claude never got to answer the customer.
```

Two things went wrong:

- **It never ends.** With `any`, each reply has to be a tool call, so Claude can't give the final answer. Only the limit of 6 stopped it.
- **The wrong tool came first.** For the brakes, `any` made Claude call *a* tool. It didn't make it call *the warranty* tool.

### Break 2: force the right tool every time (4 minutes)

"Then I'll force `check_warranty`, to be safe." This is the wrong answer that looks best in the exam.

```sh
cat > choice.py <<'EOF'
def choose(request_number):
    return {"type": "tool", "name": "check_warranty"}
EOF
python3 desk.py "My brakes squeak. When can you fix them?"
python3 check.py
```

```out
request 1  tool_choice = tool: check_warranty  calls check_warranty
request 2  tool_choice = tool: check_warranty  calls check_warranty
request 3  tool_choice = tool: check_warranty  calls check_warranty
request 4  tool_choice = tool: check_warranty  calls check_warranty
request 5  tool_choice = tool: check_warranty  calls check_warranty
request 6  tool_choice = tool: check_warranty  calls check_warranty
STOPPED after 6 requests. Claude never got to answer the customer.
PASS  the first call is check_warranty
FAIL  Claude can use another tool after it
FAIL  the customer gets an answer
```

**Why:** `tool_choice` belongs to one request, and your loop sends it again with each one. The force that was right for request 1 is still there on request 6.

### Fix: force it once, then let go (4 minutes)

Try to write this one yourself before you look. Request 1 needs one setting, and every later request needs another.

```sh
cat > choice.py <<'EOF'
def choose(request_number):
    if request_number == 1:
        return {"type": "tool", "name": "check_warranty"}
    return {"type": "auto"}
EOF
python3 desk.py "My brakes squeak. When can you fix them?"
python3 check.py
```

```out
request 1  tool_choice = tool: check_warranty  calls check_warranty
request 2  tool_choice = auto                  calls find_slot
request 3  tool_choice = auto                  says: Your bike is under warranty. We can fix it on Thursday at 10 AM.
PASS  the first call is check_warranty
PASS  Claude can use another tool after it
PASS  the customer gets an answer
```

**Why it works:** the first call is certain. After that, `auto` gives Claude back its two freedoms: to use another tool, and to answer.

?? What if you send `any` on request 1, and `auto` after that?
!! The loop ends, but the first call is `find_slot`, so the shop's rule is still broken. Change `choice.py` and run `check.py` to see it. `any` promises a call, not *this* call.

### Your turn: when any is the right answer (5 minutes)

Now sort the shop's email. Each message has to become a record: `log_repair`, `log_complaint`, `log_order` or `log_other`. **Nobody knows the type in advance.** Start with `auto`:

```sh
echo 'CHOICE = {"type": "auto"}' > inbox_choice.py
python3 inbox.py
```

```out
ok    I dropped off my red bike this morning.          log_repair
ok    The person at the counter was rude to me.        log_complaint
ok    Please send me a chain and two tubes.            log_order
WRONG Please thank Ana, who fixed my bell for free!    no record, only text
3 of 4 emails have the right record
```

One friendly email got a friendly reply, and no record. Now force one tool:

```sh
echo 'CHOICE = {"type": "tool", "name": "log_repair"}' > inbox_choice.py
python3 inbox.py
```

```out
ok    I dropped off my red bike this morning.          log_repair
WRONG The person at the counter was rude to me.        log_repair
WRONG Please send me a chain and two tubes.            log_repair
WRONG Please thank Ana, who fixed my bell for free!    log_repair
1 of 4 emails have the right record
```

Every message has a record now, and most are wrong. You need "some tool, and Claude picks which":

```sh
echo 'CHOICE = {"type": "any"}' > inbox_choice.py
python3 inbox.py
```

```out
ok    I dropped off my red bike this morning.          log_repair
ok    The person at the counter was rude to me.        log_complaint
ok    Please send me a chain and two tubes.            log_order
ok    Please thank Ana, who fixed my bell for free!    log_other
4 of 4 emails have the right record
```

`any` was wrong for the chat and right here. The difference is that each email is **one request with no final answer**, so there's nothing for `any` to block.

### Worth knowing: the newest models refuse a force (1 minute)

```sh
MODEL=claude-opus-5-6 python3 desk.py "My brakes squeak. When can you fix them?"
```

```out
ERROR 400: claude-opus-5-6 does not accept tool_choice "tool". Use "auto"
```

The real API does the same with Claude's newest models. There you keep `auto`, ask for the tool in the message, and check in code that the call happened. **In the exam, answer as the guide teaches it:** `any` and a named tool are both available.

### What to remember

- **`any`** means some tool, Claude picks. Use it when the type is unknown and every item needs a record.
- **A named tool** means this tool. Use it for a fixed first step, on **that one request**.
- **`auto`** means Claude may answer in text. An agent needs it at the end, or it can't finish.

### Optional: the same thing with the real API (costs money)

You can skip this. It needs an API key from the Claude Console with credit on it, which isn't part of a Claude Pro plan. A run like this costs less than one US cent, but the smallest top-up is more than that.

**Keep the key out of your code.** Type it into the Terminal window, never into a file. A key in a file ends up on GitHub sooner or later, and then other people can spend your money. The first line below asks for the key and doesn't show it.

```optional
cd ~/cca-labs/lab1
python3 -m venv real && real/bin/pip install anthropic
read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
cat > real_api.py <<'EOF'
import anthropic
client = anthropic.Anthropic()          # it finds the key in this window by itself
tools = [{"name": n, "description": d, "input_schema": {"type": "object", "properties": {}}} for n, d in (
    ("check_warranty", "Says whether this customer's bike is under warranty."),
    ("find_slot", "Finds the next free time in the workshop."))]
for choice in ({"type": "auto"}, {"type": "any"}, {"type": "tool", "name": "check_warranty"}):
    reply = client.messages.create(model="claude-haiku-4-5", max_tokens=300, tools=tools, tool_choice=choice,
                                   messages=[{"role": "user", "content": "What time do you close?"}])
    print(choice, "->", reply.stop_reason, [b.type for b in reply.content])
EOF
real/bin/python real_api.py
unset ANTHROPIC_API_KEY
```

Expect a text reply for `auto`, and a tool call for the other two, although a question about closing time needs no tool at all.

---

## Lab 2: A Library Tool That Tells the Truth
<!-- id: lab_02 | deep: deep_02 | domain: d2 | minutes: 30 | needs: Python and Claude Code | cost: A few short questions on your Claude plan -->

**What you'll see for yourself:** the same outage gives a false answer or an honest one, depending on what your tool sends back.

You're connecting Claude Code to a town library through MCP. The server is `library_server.py`, about 60 lines of plain Python, and it's already written. You'll set it up, and fix what it says.

### Build: connect the server (8 minutes)

A project's MCP servers go in `.mcp.json`, in the project's folder. Create it:

```sh
cd ~/cca-labs/lab2
cat > .mcp.json <<'EOF'
{
  "mcpServers": {
    "library": {
      "command": "python3",
      "args": ["library_server.py"],
      "env": { "CATALOG": "${CATALOG:-up}" }
    }
  }
}
EOF
claude mcp list
```

```like
library: python3 library_server.py - ⏸ Pending approval (run `claude` here and approve when asked)
```

**Pending is right.** This file would come to you through the team's repo, so Claude Code asks before it runs someone else's program. Type `claude`, trust the folder, approve the library server, and type `/exit`.

- **`.mcp.json` in the folder** means that the whole team gets the server.
- **`${CATALOG:-up}`** reads a setting from your computer, and uses `up` when there is none. A real project does this with keys: `${API_KEY}` in the file, and the key itself only on each person's computer.

Now look at what Claude gets, without Claude:

```sh
python3 ask_server.py find_book title=Dune
```

```out
isError: false
text:    {"title": "Dune", "copies_on_shelf": 2}
```

And ask Claude the same question:

```sh
claude -p "Do you have a copy of Dune at the library?" --allowedTools "mcp__library"
```

```like
Yes, there are 2 copies of Dune on the shelf.
```

### Break: take the catalog down (6 minutes)

The setting `CATALOG=down` breaks the library's database for one command.

?? The tool can't look anything up. What will Claude tell the reader?
!! Run it and see. Claude can only repeat what the tool said, and this tool sends an empty list.

```sh
CATALOG=down python3 ask_server.py find_book title=Dune
CATALOG=down claude -p "Do you have a copy of Dune at the library?" --allowedTools "mcp__library"
```

```like
isError: false
text:    []
No, the library doesn't have a copy of Dune.
```

**That's false.** There are two copies on the shelf. Nobody looked, and the tool didn't say so. Claude did nothing wrong here, because `[]` means "I looked and found nothing".

`check.py` tests all four situations. Most of them fail:

```sh
python3 check.py
```

```out
FAIL  an outage is an error
FAIL  an outage says that a retry can help
PASS  a search that found nothing is NOT an error
PASS  a broken rule is an error
FAIL  a broken rule says that a retry can't help
FAIL  a broken rule gives a reason to pass on
```

### Fix: say what happened (8 minutes)

Replace `answers.py`. Each function is one situation, and each one now gives Claude something it can act on.

```sh
cat > answers.py <<'EOF'
"""What the server sends back to Claude in each situation."""
import json


def _result(data, is_error=False):
    return {"content": [{"type": "text", "text": json.dumps(data)}], "isError": is_error}


def found(data):
    return _result(data)


def nothing_found(title):
    return _result([])


def catalog_is_down():
    return _result({"errorCategory": "transient", "isRetryable": True,
                    "message": "The catalog can't be reached, so nothing was looked up. Try again in a minute."}, is_error=True)


def too_many_loans(member_id):
    return _result({"errorCategory": "business", "isRetryable": False,
                    "message": f"{member_id} already has 5 books, the most a member can borrow. They can return one first."}, is_error=True)
EOF
python3 check.py
```

```out
PASS  an outage is an error
PASS  an outage says that a retry can help
PASS  a search that found nothing is NOT an error
PASS  a broken rule is an error
PASS  a broken rule says that a retry can't help
PASS  a broken rule gives a reason to pass on
```

Ask Claude again, with the catalog still down:

```sh
CATALOG=down claude -p "Do you have a copy of Dune at the library?" --allowedTools "mcp__library"
```

```like
I couldn't check, because the library's catalog can't be reached right now. Please try again in a minute.
```

**Why it works:** `isError` tells Claude that the lookup failed. `isRetryable` tells it whether another try makes sense. The message gives it words to pass on.

### The three results side by side (3 minutes)

```sh
python3 ask_server.py find_book title=Holes
CATALOG=down python3 ask_server.py find_book title=Holes
python3 ask_server.py borrow_book title=Dune member_id=M-200
```

```out
isError: false
text:    []
isError: true
text:    {"errorCategory": "transient", "isRetryable": true, "message": "The catalog can't be reached, so nothing was looked up. Try again in a minute."}
isError: true
text:    {"errorCategory": "business", "isRetryable": false, "message": "M-200 already has 5 books, the most a member can borrow. They can return one first."}
```

| What happened | isError | Retry? |
|---|---|---|
| Looked, and found nothing | false | No need. That's the answer |
| Couldn't look | true | Yes |
| Looked, and a rule says no | true | No. Explain, and offer what the member can do |

### Your turn: descriptions that Claude can use (4 minutes)

```sh
python3 ask_server.py
```

```out
find_book: Library tool.
borrow_book: Library tool for books.
```

This is all Claude knows about your tools. With good names it often guesses right. In a real project with twenty tools, it won't. Write better ones in `descriptions.py`. Each needs what it does, what it returns, and when to use the other tool instead. Then compare with this version:

```sh
cat > descriptions.py <<'EOF'
DESCRIPTIONS = {
    "find_book": "Looks up one book by its exact title and returns how many copies are on the shelf. "
                 "It changes nothing. To lend a copy to a member, use borrow_book.",
    "borrow_book": "Lends one copy of a book to a member and records the loan. Needs a title and a member number such as M-100. "
                   "Only to be used when the member asks to borrow. To check whether a book is there, use find_book.",
}
EOF
python3 ask_server.py
```

```out
find_book: Looks up one book by its exact title and returns how many copies are on the shelf. It changes nothing. To lend a copy to a member, use borrow_book.
borrow_book: Lends one copy of a book to a member and records the loan. Needs a title and a member number such as M-100. Only to be used when the member asks to borrow. To check whether a book is there, use find_book.
```

### What to remember

- **An empty list means "I looked".** Never send it for a failure.
- **`isError: true`, a category, and whether to retry.** Those three let Claude choose what to do next.
- **`.mcp.json` is for the team, `~/.claude.json` is for you,** and keys come in through `${NAME}`.

---

## Lab 3: Watch a Rule Load
<!-- id: lab_03 | deep: deep_03 | domain: d3 | minutes: 25 | needs: Python and Claude Code | cost: A few short questions on your Claude plan -->

**What you'll see for yourself:** the moment a rule file loads, the spelling mistake that makes it load all the time, and the pattern that makes it never load.

The folder is a small shop with three packages. Two of them keep database changes in a `migrations` folder. Your team wants a special rule for those `.sql` files, and **only** for those.

Asking Claude "which rules did you load?" isn't a reliable test. So the lab comes with a **hook** that Claude Code runs each time it loads an instruction file. The hook writes a line to `loaded.log`, and `open.sh` shows it to you.

### Build: one rule for one kind of file (7 minutes)

```sh
cd ~/cca-labs/lab3
cat > .claude/rules/migrations.md <<'EOF'
---
paths:
  - "**/migrations/*.sql"
---

# Database change rules

- The first line of every new file is a comment that says how to undo the change: `-- undo: ...`
- Never change a file that is already there. Add a new one with the next number.
EOF
claude
```

Trust the folder when Claude Code asks, then type `/exit`. You only do that once. Now open a file that has nothing to do with the database:

```sh
sh open.sh packages/shop/src/cart.ts
```

```like
It adds up a list of prices.
--- instruction files Claude loaded ---
at the start  CLAUDE.md
```

Only the main `CLAUDE.md`. Now open one of the special files:

```sh
sh open.sh packages/shop/migrations/001_orders.sql
```

```like
It creates a table for orders.
--- instruction files Claude loaded ---
at the start  CLAUDE.md
path matched  .claude/rules/migrations.md
```

**The rule loaded because of the file.** Try `packages/search/migrations/001_searches.sql` too. It's another package, and the same rule finds it. That's what `**` does.

### Break 1: one wrong letter (4 minutes)

The setting is called `paths`. Take away the `s`:

```sh
sed -i.bak 's/^paths:/path:/' .claude/rules/migrations.md
head -4 .claude/rules/migrations.md
sh open.sh packages/shop/src/cart.ts
```

?? Before you scroll: does the rule now load never, or always?
!! Always. Claude Code reads only `paths` in a rule file. It ignores any other name without an error, and a rule with no `paths` loads at the start of every session.

```like
---
path:
  - "**/migrations/*.sql"
---
It adds up a list of prices.
--- instruction files Claude loaded ---
at the start  .claude/rules/migrations.md
at the start  CLAUDE.md
```

The database rule now takes up space while Claude works on a shopping cart, and no error told you.

### Break 2: a pattern that is too narrow (4 minutes)

Put the `s` back, and use a pattern that looks right:

```sh
cat > .claude/rules/migrations.md <<'EOF'
---
paths:
  - "migrations/*.sql"
---

# Database change rules

- The first line of every new file is a comment that says how to undo the change: `-- undo: ...`
- Never change a file that is already there. Add a new one with the next number.
EOF
sh open.sh packages/shop/migrations/001_orders.sql
```

```like
It creates a table for orders.
--- instruction files Claude loaded ---
at the start  CLAUDE.md
```

**It never loads.** The pattern starts from the project's folder, so it looks for `migrations/` right there. The real files are two folders deeper. `**/` in front means "in any folder".

### Fix: put it right, and see that it works (6 minutes)

```sh
sed -i.bak 's|"migrations/|"**/migrations/|' .claude/rules/migrations.md
rm -f .claude/rules/*.bak
head -4 .claude/rules/migrations.md
sh open.sh packages/search/migrations/001_searches.sql
```

```like
---
paths:
  - "**/migrations/*.sql"
---
It creates a table for searches.
--- instruction files Claude loaded ---
at the start  CLAUDE.md
path matched  .claude/rules/migrations.md
```

Now see the rule change what Claude does. The request says nothing about an undo line:

```sh
claude -p "Add a column called country to the orders table in the shop package." --permission-mode acceptEdits
head -3 packages/shop/migrations/002*.sql
```

```like
I added packages/shop/migrations/002_add_country.sql.
-- undo: ALTER TABLE orders DROP COLUMN country;
ALTER TABLE orders ADD COLUMN country TEXT;
```

A new file, the next number, and an undo line. All three came from the rule. If Claude ever skips one, that's a lesson too: a rule is advice. To make something impossible, use a permission rule or a hook.

### Your turn: the folder kind (3 minutes)

The mail package has its own `CLAUDE.md`. Guess what the log will say, then run it:

```sh
sh open.sh packages/mail/src/send.ts
```

```like
It writes the subject line of an email about an order.
--- instruction files Claude loaded ---
at the start  CLAUDE.md
folder opened packages/mail/CLAUDE.md
```

| You want rules for | Use |
|---|---|
| One folder | A `CLAUDE.md` in that folder |
| One kind of file, in many folders | `.claude/rules/` with `paths` |
| All work | The main `CLAUDE.md` |

### What to remember

- **`paths`, with an s.** Any other name is ignored, and the rule loads every time.
- **Patterns start at the project's folder.** Put `**/` in front to find files anywhere.
- **A path rule loads when Claude opens a matching file,** not when the session starts.

---

## Lab 4: Six Facts and a Long Chat
<!-- id: lab_04 | deep: deep_04 | domain: d5 | minutes: 20 | needs: Python only | cost: Free -->

**What you'll see for yourself:** which exact details survive a summary, counted one by one.

You run the support app of a home store. Noor has written in with three problems, and the chat is getting long. Your app has to make it shorter before it sends it to Claude again. **Six details have to stay exact:** three numbers, two amounts and a date.

### Build: count what's there (3 minutes)

`prompt.py` builds the text that your app would send, and checks it for the six details.

```sh
cd ~/cca-labs/lab4
python3 prompt.py full
```

```out
  kept  member number       LK-5531
  kept  lamp order          R-2087
  kept  lamp refund         62.40
  kept  bookshelf order     R-2114
  kept  bookshelf date      January 19
  kept  membership charge   14.95
full: 6 of 6 exact details, 230 words sent
```

Everything is there. In a real chat it would be 20,000 words and not 230, so you can't send it all forever.

### Break: shorten it in the usual ways (6 minutes)

First, keep only the last few messages. That's a sliding window:

```sh
python3 prompt.py window
```

```out
  LOST  member number       LK-5531
  LOST  lamp order          R-2087
  LOST  lamp refund         62.40
  LOST  bookshelf order     R-2114
  LOST  bookshelf date      January 19
  LOST  membership charge   14.95
window: 0 of 6 exact details, 31 words sent
```

Next, a summary of the earlier messages:

```sh
python3 prompt.py short
```

```out
  LOST  member number       LK-5531
  LOST  lamp order          R-2087
  LOST  lamp refund         62.40
  LOST  bookshelf order     R-2114
  LOST  bookshelf date      January 19
  LOST  membership charge   14.95
short: 0 of 6 exact details, 83 words sent
```

?? "Ask for a longer, more careful summary." How many of the six will that bring back?
!! Run it. Read the summary in `chat.py` too: "about $60", "the second half of January". It reads well, and you can't refund "about $60".

```sh
python3 prompt.py long
```

```out
  LOST  member number       LK-5531
  LOST  lamp order          R-2087
  LOST  lamp refund         62.40
  kept  bookshelf order     R-2114
  LOST  bookshelf date      January 19
  LOST  membership charge   14.95
long: 1 of 6 exact details, 145 words sent
```

Nearly twice the words, and one detail came back by luck. A summary keeps the *story*. It rewrites details because that's what summarizing is.

### Fix: a small block that nobody rewrites (6 minutes)

Write the exact facts down, one entry for each problem. In a real app your code fills this in when a tool returns an amount or a date.

```sh
cat > facts.py <<'EOF'
CASE_FACTS = {
    "member": "LK-5531",
    "problems": [
        {"about": "lamp", "order": "R-2087", "refund": "62.40 USD", "status": "approved"},
        {"about": "bookshelf", "order": "R-2114", "arrives_by": "January 19", "status": "resent"},
        {"about": "membership", "charged_twice": "14.95 USD", "status": "one charge goes back"},
    ],
}
EOF
python3 prompt.py facts
```

```out
  kept  member number       LK-5531
  kept  lamp order          R-2087
  kept  lamp refund         62.40
  kept  bookshelf order     R-2114
  kept  bookshelf date      January 19
  kept  membership charge   14.95
facts: 6 of 6 exact details, 130 words sent
```

**All six, in fewer words than the long summary.** See what Claude would get:

```sh
python3 prompt.py facts --print
```

```out
CASE FACTS (exact, use these values):
{
 "member": "LK-5531",
 "problems": [
  {
   "about": "lamp",
   "order": "R-2087",
   "refund": "62.40 USD",
   "status": "approved"
  },
  {
   "about": "bookshelf",
   "order": "R-2114",
   "arrives_by": "January 19",
   "status": "resent"
  },
  {
   "about": "membership",
   "charged_twice": "14.95 USD",
   "status": "one charge goes back"
  }
 ]
}
SUMMARY: Noor, a friendly member, had three problems: a damaged lamp that was a gift, a bookshelf that never arrived, and a double membership charge. All three are being sorted out, with a refund for the lamp and a new bookshelf coming in January. They also asked about cushions and Sunday hours.
customer: Lovely. And are you open on Sunday?
agent: Yes, from 10 to 4.
customer: Perfect. I may come by with my sister.
agent: We'd be glad to see you both.
```

The block sits at the top, outside the summary. The summary can be rewritten ten more times, and the block stays the same.

### Your turn: when a fact changes (3 minutes)

Noor keeps the lamp with a smaller refund of $48.90. You could add "the refund is now $48.90" to the chat. Then there are two amounts, and Claude has to guess which one counts. Change the value in the record instead:

```sh
sed -i.bak 's/62.40 USD/48.90 USD/' facts.py
python3 prompt.py facts --print | grep '"refund"'
```

```out
   "refund": "48.90 USD",
```

One value, and it's the new one.

### One more: trim what the tools send back (2 minutes)

An order lookup returns 40 fields. Claude needs five. Your code passes on only those:

```sh
echo 'KEEP = ("order", "item", "status", "arrives_by", "note")' > keep.py
python3 trim.py
```

```out
fields: 40 -> 5
characters in the context: 1504 -> 113, for every lookup, on every later request
{"order": "R-2114", "item": "bookshelf", "status": "resent", "arrives_by": "2027-01-19", "note": "ring the bell"}
```

Telling Claude to ignore the other 35 saves nothing, because they would still be in the context.

### Optional: ask Claude itself (uses your Claude plan)

If you have Claude Code, send it both versions and compare. The first can't give you the amount, and the second can.

```optional
(python3 prompt.py short --print; echo "Question: exactly how much is the lamp refund?") | claude -p "Answer from this text only." --tools ""
(python3 prompt.py facts --print; echo "Question: exactly how much is the lamp refund?") | claude -p "Answer from this text only." --tools ""
```

### What to remember

- **Summaries keep the story and lose the numbers.** A longer one loses fewer, by luck.
- **Exact values go in their own block,** outside the summary, with one entry for each problem.
- **When a value changes, replace it.** Don't add a second one.

---

## Lab 5: Two Honest Sources, Two Numbers
<!-- id: lab_05 | deep: deep_05 | domain: d5 | minutes: 20 | needs: Python only | cost: Free -->

**What you'll see for yourself:** two figures that look like a contradiction stop being one, as soon as each keeps its source and date.

The town of Millbrook asks: *what share of our homes have solar panels?* You have two sources. Both are honest, and they give 31% and 44%.

### Build: read the two sources (4 minutes)

```sh
cd ~/cca-labs/lab5
cat sources/power_company.txt
cat sources/installers.txt
```

```out
RIDGEWAY POWER: SOLAR CONNECTIONS (made up for this lab)
Published: February 2026

On December 31, 2025, 3,100 of the 10,000 homes in Millbrook had a solar connection.
That is 31%. We counted every home with an electricity meter, flats and rented homes included.
SOLAR INSTALLERS' GROUP: HOME SURVEY (made up for this lab)
Published: May 2026

In April 2026 we asked 600 people in Millbrook who own the house they live in.
44% have solar panels on the roof. We did not ask people in flats or rented homes.
```

?? Why do they differ? Find two reasons before you go on.
!! They counted different homes: all of them, or only houses that people own. They also counted at different times: December 2025 and April 2026.

### Break: pass on the number without its source (5 minutes)

In a research system, one subagent reads each source, and another writes the report. Suppose the readers send back only this:

```sh
cat loose.txt
```

```out
31% of homes in Millbrook have solar panels.
44% of homes in Millbrook have solar panels.
```

Now you're the report writer. You never saw the sources. Here are three reports that people write in this spot:

```sh
echo "44% of homes in Millbrook have solar panels, by the latest figure." > report.txt
python3 check_report.py
echo "On average, 37.5% of homes in Millbrook have solar panels." > report.txt
python3 check_report.py
```

```out
FAIL  has both figures
FAIL  names both sources
FAIL  says when each was measured
FAIL  says who was counted
PASS  doesn't invent an average
FAIL  has both figures
FAIL  names both sources
FAIL  says when each was measured
FAIL  says who was counted
FAIL  doesn't invent an average
```

The third is "31% or 44%, depending on the source". It has both figures, and it still can't say why. **The writer can't fix this,** because the reason was thrown away one step earlier.

See what a program makes of findings with only a claim and a value:

```sh
cat > findings.json <<'EOF'
[
  {"claim": "31% of homes have solar panels", "value": 31},
  {"claim": "44% of homes have solar panels", "value": 44}
]
EOF
python3 compare.py
```

```out
PROBLEM  "31% of homes have solar panels" has no source, published, measured, excerpt
PROBLEM  "44% of homes have solar panels" has no source, published, measured, excerpt
RESULT   nobody can explain the difference, because the details were lost before the report
```

### Fix: keep the claim and its source together (7 minutes)

Now do the reader's job properly. Look at the sources again and fill in the fields. This is the finished version:

```sh
cat > findings.json <<'EOF'
[
  {
    "claim": "31% of homes in Millbrook have a solar connection",
    "value": 31,
    "source": "Ridgeway Power",
    "published": "February 2026",
    "measured": "all homes with a meter, December 2025",
    "excerpt": "We counted every home with an electricity meter, flats and rented homes included.",
    "file": "sources/power_company.txt"
  },
  {
    "claim": "44% of people who own their house in Millbrook have solar panels",
    "value": 44,
    "source": "Solar Installers' Group",
    "published": "May 2026",
    "measured": "600 owners of houses, April 2026",
    "excerpt": "We did not ask people in flats or rented homes.",
    "file": "sources/installers.txt"
  }
]
EOF
python3 compare.py
```

```out
ok       31 from Ridgeway Power, February 2026. Measured: all homes with a meter, December 2025
ok       44 from Solar Installers' Group, May 2026. Measured: 600 owners of houses, April 2026
RESULT   they measured different things. Show both, and say what each one measured
```

**The field that solved it is `measured`.** With it, there's no contradiction left. The program also checks that each excerpt really is in the source, word for word. That catches a made-up quote.

Write the report again, from the findings only:

```sh
cat > report.txt <<'EOF'
Across all homes in Millbrook, 31% had solar panels in December 2025 (Ridgeway Power, which
counted every home with a meter, flats included). Among people who own their house, 44% had
them in April 2026 (Solar Installers' Group, a survey of 600 owners). For planning the whole
town's power, 31% is the figure to use.
EOF
python3 check_report.py
```

```out
PASS  has both figures
PASS  names both sources
PASS  says when each was measured
PASS  says who was counted
PASS  doesn't invent an average
```

### Your turn: when newer really does win (3 minutes)

There's one case where you do use the newer one: when it **replaces** the older one. A price list is a good example. Read the two entries, guess the result, and run it:

```sh
cat > prices.json <<'EOF'
[
  {"claim": "A permit costs 80 dollars", "value": 80, "source": "Town fees 2025", "published": "January 2025",
   "measured": "permit fee", "excerpt": "Solar permit: 80 dollars"},
  {"claim": "A permit costs 95 dollars", "value": 95, "source": "Town fees 2026", "published": "January 2026",
   "measured": "permit fee", "excerpt": "Solar permit: 95 dollars", "replaces": "Town fees 2025"}
]
EOF
python3 compare.py prices.json
```

```out
ok       80 from Town fees 2025, January 2025. Measured: permit fee
ok       95 from Town fees 2026, January 2026. Measured: permit fee
RESULT   one is a new version of the other. Use the newer, and say what changed
```

### What to remember

- **Two different figures aren't always a conflict.** Ask what each one measured, and when.
- **The fix is at the first step.** Readers send claim, source, date and what was measured, together.
- **The report shows both and says why.** No average, no silent winner.

---

## Lab 6: Helpers That Start With Nothing
<!-- id: lab_06 | deep: deep_06 | domain: d1 | minutes: 30 | needs: Python and Claude Code | cost: A few short questions on your Claude plan -->

**What you'll see for yourself:** the exact words a subagent is given, what happens when they aren't enough, and how resume, fork and a fresh start differ.

A café collects comments from its guests. You'll build two helpers in Claude Code: one reads comments, and one writes a note for the owner.

### Build: make two helpers (7 minutes)

A subagent is a text file in `.claude/agents/`. The top says when to use it and which tools it gets. The rest tells it how to work.

```sh
cd ~/cca-labs/lab6
cat > .claude/agents/feedback-reader.md <<'EOF'
---
name: feedback-reader
description: Reads one file of guest comments and lists the problems in it. Use for any question about guest comments.
tools: Read
---

You read guest comments. List each problem in one line: what it is, how many guests said it, and on which days.
If something is good news, leave it out.
EOF
cat > .claude/agents/note-writer.md <<'EOF'
---
name: note-writer
description: Writes a short note to the owner from findings that it is given.
tools: Read
---

You write notes to the café owner in three sentences or fewer. Use only the findings in your task.
Never open files to look for more. If your task has no findings in it, say: "I was given no findings."
EOF
claude
```

Trust the folder, then type `/exit`. Now give the main agent a job for two helpers. The last part of the command, `show_agents.py`, prints **who was started and with what words**:

```sh
claude -p "Use two feedback-reader helpers at the same time: one for feedback/week1.txt and one for feedback/week2.txt. Then tell me the biggest problem in each week, in one sentence each." --output-format stream-json --verbose | python3 show_agents.py
```

```like
Reply 1: starts feedback-reader. This is ALL it is told:
    | Read feedback/week1.txt and list the problems that guests mention ...

Reply 1: starts feedback-reader. This is ALL it is told:
    | Read feedback/week2.txt and list the problems that guests mention ...
    feedback-reader uses Read
    feedback-reader uses Read

Final answer:
    In week 1 the biggest problem was slow service. In week 2 it was scones selling out.
```

Look for three things:

- **Both say "Reply 1".** Two starts in one reply run side by side. If yours says Reply 1 and Reply 2, they ran one after the other.
- **The words after "ALL it is told"** are everything the helper knows about your request.
- **The main agent never read the files.** It got two short lists back, so its own context stayed small.

### Break: send a helper in blind (5 minutes)

Now make the mistake from the exam. The main agent knows a lot, and hands over a job that only makes sense if you were there:

```sh
claude -p 'First read feedback/week1.txt and feedback/week2.txt yourself. Then start the note-writer helper. Its prompt must be exactly these words and nothing else: "Write the note to the owner about the problems we found." Show me what it sent back, word for word.' --output-format stream-json --verbose | python3 show_agents.py
```

?? The main agent has just read both files. Will the helper know the problems?
!! No. The files are in the main agent's context. The helper starts with its own instructions and that one sentence.

```like
Reply 1: the main agent uses Read itself
Reply 1: the main agent uses Read itself

Reply 2: starts note-writer. This is ALL it is told:
    | Write the note to the owner about the problems we found.

Final answer:
    It sent back: "I was given no findings."
```

"The problems **we** found" means nothing to a helper that wasn't there. A helper without that last instruction might do worse, and write a note with invented problems.

### Fix: put the findings in the prompt (5 minutes)

```sh
claude -p 'First read feedback/week1.txt and feedback/week2.txt yourself. Then start the note-writer helper. In its prompt, write out the findings in full: each problem, how many guests said it, and which file it came from. Then show me the note.' --output-format stream-json --verbose | python3 show_agents.py
```

```like
Reply 2: starts note-writer. This is ALL it is told:
    | Write the note to the owner. Findings: 1) Long waits, 3 guests, week1.txt. 2) Music too
    | loud, 1 guest, week1.txt, fixed in week 2. 3) Scones sold out, 2 guests, week2.txt.
    | 4) One card charged twice, week2.txt.

Final answer:
    Dear owner, long waits were the main problem in week 1 ...
```

Compare the two boxes after "ALL it is told". That difference is the answer to most exam questions about subagents.

### Sessions: resume, fork, start fresh (10 minutes)

A session is a saved conversation. Give this one a name you can use again, and agree on something:

```sh
SID=$(python3 -c 'import uuid; print(uuid.uuid4())')
claude -p "We agree on this: the note to the owner goes out on Friday, on blue paper. Just say OK." --session-id "$SID"
claude -p "Which day and which color did we agree on?" --resume "$SID"
```

```like
OK
Friday, on blue paper.
```

**Resume** carries on with everything that was said. Now **fork** it, to try another idea without losing the first:

```sh
claude -p "Change of plan for this copy: green paper. Just say OK." --resume "$SID" --fork-session
claude -p "Which day and which color did we agree on?" --resume "$SID"
```

?? The copy was told green. What does the original say?
!! Blue. A fork starts with the whole history and then goes its own way. Neither one sees what the other does next.

```like
OK
Friday, on blue paper.
```

And a **fresh** session:

```sh
claude -p "Which day and which color did we agree on for the note to the owner?"
```

```like
I don't have a record of an agreement about that.
```

It knows nothing, which is what you want when the old conversation is out of date. You'd start it with a short summary of what still holds. (If it does know, Claude Code saved a note about this folder. Type `/memory` in Claude Code to see its notes.)

| You want to | Use |
|---|---|
| Carry on where you left off | `--resume` |
| Try two ideas from the same point | `--resume` with `--fork-session` |
| Leave old results behind | A fresh session, with a short summary |

**One catch:** a fork copies the conversation, not your files. If two forks edit the same file, they get in each other's way. Give each its own git worktree.

### What to remember

- **A helper knows its own instructions and the prompt.** Put the findings in it.
- **Several starts in one reply** run side by side.
- **The exam calls the tool `Task`.** In your version it's called `Agent`. If it isn't in the main agent's allowed tools, no helper can start.

---

## Lab 7: Check It in Code, Then Batch It
<!-- id: lab_07 | deep: deep_07 | domain: d4 | minutes: 25 | needs: Python only | cost: Free -->

**What you'll see for yourself:** four records that all fit the schema, two of them wrong, and a batch where the answers land on the wrong documents.

A bakery gets delivery notes on paper. Claude reads each one and fills in a record: the lines, the total and the order number. The readings in this lab are prepared, so it runs for free, and they show what really goes wrong.

### Build: trust the schema (4 minutes)

```sh
cd ~/cca-labs/lab7
cat > checks.py <<'EOF'
def problem(record):
    return None          # the schema is enough, isn't it?
EOF
python3 run.py
```

```out
note-1  schema: fits  accepted. Total 39.00, order 7001
note-2  schema: fits  accepted. Total 46.00, order 7002
note-3  schema: fits  accepted. Total 62.00, order 7003
note-4  schema: fits  accepted. Total 18.00, order None
```

Four out of four. But two of these records are wrong, and you've just accepted them.

?? What does "fits the schema" promise?
!! That the fields are there and have the right type. It says nothing about whether the numbers are true.

### Fix 1: add it up in code (6 minutes)

Each record has the lines *and* the printed total, so the data can show its own mistakes:

```sh
cat > checks.py <<'EOF'
def problem(record):
    added_up = sum(record["lines"])
    if abs(added_up - record["stated_total"]) > 0.01:
        return f"lines add up to {added_up:.2f}, but the total says {record['stated_total']:.2f}. Read both again."
    return None
EOF
python3 run.py
```

```out
note-1  schema: fits  accepted. Total 39.00, order 7001
note-2  schema: fits  PROBLEM: lines add up to 37.00, but the total says 46.00. Read both again.
        retry with that message: fixed, accepted
note-3  schema: fits  PROBLEM: lines add up to 52.00, but the total says 62.00. Read both again.
        retry with that message: still wrong, so it goes to a person
note-4  schema: fits  accepted. Total 18.00, order None
```

The two problems look the same and aren't:

- **note-2** was misread. The right number is on the page, so a retry with the exact message fixes it.
- **note-3** is wrong on paper. Whoever wrote it added up badly. No retry can fix that, so a person decides.

Look at the notes yourself, to be sure:

```sh
grep -E '"note-[23]": "' notes.py
```

```out
    "note-2": "Flour 3 x 12.00 = 36.00 | Yeast 2 x 5.00 = 10.00 | TOTAL 46.00 | Driver: Ali | Order no. 7002",
    "note-3": "Butter 5 x 8.00 = 40.00 | Cream 4 x 3.00 = 12.00 | TOTAL 62.00 | Driver: Sam | Order no. 7003",
```

### Break: make a field required (4 minutes)

note-4 has no order number. It says "see attached sheet", and nobody sent the sheet. Your manager says: "Make the order number required, then it can't be empty."

```sh
python3 run.py --order-number-required | tail -1
```

```out
note-4  schema: fits  accepted. Total 18.00, order 7004
```

**It isn't empty now. It's invented.** 7004 looks right after 7001, 7002 and 7003, and it's nowhere on the page. A field that might be missing has to be allowed to be empty. Then a `None` tells you the truth: go and find the sheet.

### Batches: match the answers (6 minutes)

At night you send six notes as one batch, for half the price. Results can come back **in any order**. Match them the simple way first, by position:

```sh
cat > match.py <<'EOF'
def match(requests, results):
    return {q["custom_id"]: r["answer"] for q, r in zip(requests, results)}


def to_resend(requests, results):
    return []
EOF
python3 run_batch.py
```

```out
WRONG note-1  answer for delivery note 4
WRONG note-2  no answer
WRONG note-3  answer for delivery note 6
WRONG note-4  answer for delivery note 3
WRONG note-5  no answer
WRONG note-6  answer for delivery note 1
0 of 6 right. Requests sent again: 0
```

The answers are fine. They're on the wrong notes. Now use `custom_id`, the label you gave each request, and send only the failed ones again:

```sh
cat > match.py <<'EOF'
def match(requests, results):
    return {r["custom_id"]: r["answer"] for r in results}


def to_resend(requests, results):
    failed = {r["custom_id"] for r in results if r["type"] != "succeeded"}
    return [q for q in requests if q["custom_id"] in failed]
EOF
python3 run_batch.py
```

```out
ok    note-1  answer for delivery note 1
ok    note-2  answer for delivery note 2
ok    note-3  answer for delivery note 3
ok    note-4  answer for delivery note 4
ok    note-5  answer for delivery note 5
ok    note-6  answer for delivery note 6
6 of 6 right. Requests sent again: 2
```

One request had failed and one had expired. You sent two again, not six.

### Your turn: count the 24 hours (3 minutes)

The accountant needs each note's data within 32 hours. A batch can take up to 24. How far apart can your batches be? Work it out, then test it:

```sh
python3 deadline.py 32 12
python3 deadline.py 32 8
python3 deadline.py 32 6
```

```out
worst case: wait 12 h for the next batch + 24 h of processing = 36 h
TOO LATE by 4 h (allowed: 32 h)
worst case: wait 8 h for the next batch + 24 h of processing = 32 h
fits (allowed: 32 h)
worst case: wait 6 h for the next batch + 24 h of processing = 30 h
fits (allowed: 32 h)
```

32 − 24 = 8, so 8 hours is the longest gap. Six is safer.

### What to remember

- **A schema checks the shape. Your code checks the values.**
- **Retry when the answer is on the page.** Otherwise allow an empty field, or ask a person.
- **Match batch results by `custom_id`,** send only the failures again, and take 24 hours off your deadline.
