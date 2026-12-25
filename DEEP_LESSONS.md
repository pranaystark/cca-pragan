# CCAR-F Deep Lessons

Seven longer lessons on topics that trip people up in practice. Each one starts from the basics, works through an example, compares the options, and ends with a quick self-check. The practice questions for each lesson are in the study site's Exam Trainer.

Checked on December 25, 2026 against version 1.2 of Anthropic's exam guide and Anthropic's public docs. `study-hub/build_deep.js` puts this file on the site.

---

## Deep Lesson 1: `tool_choice`: auto, any, or one named tool
<!-- id: deep_01 | domain: d2 | minutes: 8 | easy: easy_08 | sources: https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use -->

**In one sentence:** `tool_choice` decides whether Claude *may* call a tool, *must* call some tool, or *must* call one exact tool, and it only applies to the one request you send it with.

### 1. Start from the basics

When you send Claude a list of tools, Claude can do two things: call a tool, or reply in plain text. By default Claude decides. `tool_choice` is how you take some of that decision away.

- **`{"type": "auto"}`** is the default. Claude may call a tool or may answer in text.
- **`{"type": "any"}`** means Claude must call a tool, but it picks which one.
- **`{"type": "tool", "name": "log_refund"}`** means Claude must call `log_refund`.
- **`{"type": "none"}`** means Claude can't call any tool.

Think of a waiter. With **auto**, the waiter can bring food or just answer your question. With **any**, the waiter has to bring a dish, and chooses which. With a **named tool**, the waiter has to bring the soup, every time you ask.

That last part, *every time you ask*, is what catches people. The API has no memory between requests, so your code sends `tool_choice` again with every request. If your loop always sends the same forced tool, Claude must call it on every turn. It can never use another tool, and it can never finish with an answer.

### 2. Worked example: one step first, then freedom

A pharmacy assistant has five tools. It must run `check_allergies` before anything else. After that it can use any tool, or answer the customer.

```python
def run_assistant(messages):
    first_request = True
    while True:
        if first_request:
            choice = {"type": "tool", "name": "check_allergies"}
        else:
            choice = {"type": "auto"}

        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=2000,
            tools=tools,
            tool_choice=choice,
            messages=messages,
        )
        first_request = False

        if response.stop_reason != "tool_use":
            return response            # Claude has answered

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": run_tools(response)})
```

What happens on each request:

| Request | `tool_choice` | What Claude does |
|---|---|---|
| 1 | force `check_allergies` | Calls `check_allergies`. It has no other option |
| 2 | `auto` | Sees the result and calls `find_medicine` |
| 3 | `auto` | Has what it needs, so it replies in text and the loop ends |

Now imagine the code without the `if`, so that every request forces `check_allergies`. Request 2 checks allergies again. So do requests 3 and 4. The loop never ends.

### 3. How the options differ

| The need | Setting | Why |
|---|---|---|
| Some messages need a tool and some don't | `auto` | A greeting shouldn't trigger a lookup |
| Every item must end in a tool call, and you don't know which tool fits | `any` | Guarantees a call, and Claude still picks the right schema |
| This exact tool must run now | named tool | Leaves Claude no choice |
| One exact tool first, then normal work | named tool on request 1, then `auto` | The force lasts for one request only |
| A rule that must hold at any point in a long chat | a check in your code, or a hook | `tool_choice` can't watch the whole conversation |

### 4. The traps

- **"Use `auto` and tell Claude in the prompt to always call a tool."** The prompt makes text replies rarer. It doesn't stop them. If the question says *every* or *must*, this is the wrong answer.
- **"Force the tool on every request."** It sounds safest, and it locks the agent into one tool.
- **"Use `any` for the whole conversation."** Claude can then never give a final answer in text, because each reply has to be a tool call.
- **"List the important tool first."** The order of the tools guarantees nothing.
- **"`any` will fix the wrong tool being picked."** It makes sure *a* tool is called. Which one is chosen still depends on the tool descriptions.
- **"A forced tool means the answer is right."** Forcing gets you a call. The values inside can still be wrong, so you still need to check them.

### 5. How to spot it in a question

Underline the sentence that says what must happen, then match it.

1. "Must call **a** tool", "must always return structured data", "the document type is **unknown**": **`any`**.
2. "Must call **this** tool", "must run **first**": **named tool**, and then check what should happen on the next request.
3. "Can also answer in text", "when it has enough information, it replies": **`auto`**.
4. "At any point", "before every refund": not `tool_choice` at all. Use **code or a hook**.

### 6. What has changed since the exam guide

The guide tests `auto`, `any` and the forced tool as described here, so answer the exam that way. In real work, some of the newest models, such as Claude Opus 5.6 and Claude Sonnet 5.6, return a 400 error if you send `any` or a named tool. There you leave it on `auto`, ask for the tool in the message, check that the reply has a `tool_use` block, and use strict tools or structured outputs to fix the shape of the data.

### Check yourself

?? A loop sends `tool_choice: any` on every request, and the agent never stops. Why?
!! Every reply has to be a tool call, so Claude can never give a final text answer. Use `any` for the request that needs it, then `auto`.

?? You have one extraction tool per document type and don't know the type. Which setting?
!! `any`. Claude has to call one of them, and it picks the one that fits.

?? What does `auto` guarantee?
!! Nothing about tool calls. Claude may call a tool, or may reply in text.

---

## Deep Lesson 2: The Right Tools, Clear Errors, and MCP Setup
<!-- id: deep_02 | domain: d2 | minutes: 8 | easy: easy_07 | sources: https://modelcontextprotocol.io/specification/2025-11-25/server/tools https://code.claude.com/docs/en/mcp -->

**In one sentence:** give each agent only the tools its job needs, describe each tool so clearly that Claude can't mix them up, and make every failure say what went wrong.

### 1. Start from the basics

Claude never sees your code. It sees a tool's name, its description and its input fields. From those it decides which tool to call. When the tool finishes, Claude sees only the text you send back.

So there are two moments where things go wrong:

- **Before the call:** Claude picks the wrong tool, because two descriptions sound alike, or because it has too many tools.
- **After the call:** Claude draws the wrong conclusion, because a failure looked like a normal result.

Nearly every question in this domain is about one of those two moments.

### 2. Before the call: who gets which tools

- **Keep it to the job.** An agent with 4 or 5 tools for its role picks well. An agent with 18 picks badly, and starts using tools that belong to someone else.
- **Swap a wide tool for a narrow one.** `run_sql` can do anything, including damage. `get_order_status(order_id)` can do one thing.
- **Share one small tool when it saves many trips.** If an agent needs the same quick lookup all day, give it a small, limited version of that tool. Harder cases still go through the coordinator.
- **Look for words in the system prompt that pull Claude to a tool.** A line such as "always look up the account first" can win over a good tool description.

### 3. After the call: say that it failed

MCP has a flag for this, `isError`. A tool that ran and failed returns a normal result with the flag set to true and a message Claude can act on:

```json
{
  "content": [{
    "type": "text",
    "text": "{\"errorCategory\": \"transient\", \"isRetryable\": true, \"message\": \"The stock system timed out after 10 seconds. Try again, or check one warehouse at a time.\"}"
  }],
  "isError": true
}
```

Compare three results for the same question, "Is item 88 in stock?":

| What the tool returns | What Claude thinks | Is it true? |
|---|---|---|
| `[]` with no error, after a timeout | "There is none in stock" | No. Nobody looked |
| `"Operation failed"` | "Something broke, but I don't know what" | True, and useless |
| `isError: true`, transient, retryable | "The lookup didn't work. I'll try again" | Yes |

An empty list is still the right answer when the search worked and found nothing. In that case `isError` stays false.

**Who handles the failure?** The agent closest to it. A subagent retries a short timeout by itself. It passes up only what it can't fix, with what it tried and any partial results.

### 4. MCP setup: where each thing goes

| You want | Put it here | Why |
|---|---|---|
| The whole team to have a server | `.mcp.json` in the repo | It's shared through version control |
| A server only you are trying out | `~/.claude.json` | It stays on your computer |
| A server that needs a key | `${API_KEY}` in `.mcp.json` | Each person sets their own key, and none is committed |
| Claude to know what data exists | An MCP **resource**, such as a list of tables | Claude reads the list once and skips many small lookups |
| Jira, GitHub or another common service | An existing community server | Build your own only for work that is special to your team |

Tools from every connected server are available at the same time, so descriptions have to work across servers too.

**A common surprise:** you add a powerful code-search server, and Claude still uses the built-in `Grep`. The server works. Its description just says "searches code", and `Grep` is the tool Claude already knows. Say what your tool does that `Grep` can't: "Finds every caller of a function across all repositories, including calls through interfaces. Use this instead of `Grep` for questions about who calls what."

### 5. The traps

- **"Move to a bigger model"** when the wrong tool is picked. Fix the descriptions first.
- **"Return an empty list so the agent doesn't crash."** This hides the failure.
- **"Retry everything three times."** A retry helps a timeout. It never helps a permission error or a broken business rule.
- **"Put the team's server in `~/.claude.json`."** Nobody else gets it.
- **"Build a custom server"** for a service that already has a good one.

### 6. How to spot it in a question

- "Picks the wrong tool" or "ignores our tool": **descriptions**.
- "Says there are no results during an outage": **an error result, not an empty one**.
- "New teammate doesn't have the server": **`.mcp.json` in the repo**.
- "Makes many small calls to find out what exists": **an MCP resource**.

### Check yourself

?? A search tool ran and found nothing. Is that an error?
!! No. Return an empty result with `isError` false. The tool did its job.

?? A customer asks for a refund after the 30-day limit, and the refund tool refuses. Should the agent retry?
!! No. That's a business rule, so mark it as not retryable, and give a reason the agent can pass on to the customer.

?? Claude prefers `Grep` over your MCP search tool. What do you change first?
!! The tool's description. Say what it can do that `Grep` can't, and when to use it.

---

## Deep Lesson 3: Rules That Load Only for Some Files
<!-- id: deep_03 | domain: d3 | minutes: 7 | easy: easy_12 | sources: https://code.claude.com/docs/en/memory -->

**In one sentence:** a file in `.claude/rules/` with a `paths` pattern loads only when Claude works on a matching file, wherever that file is in the repo.

### 1. Start from the basics

Claude Code reads instruction files so that you don't have to repeat yourself. Everything it reads takes up space in the context, and every line competes for Claude's attention. So the real question is always: **when does this instruction need to be there?**

- **Always:** put it in the main `CLAUDE.md`. It loads at the start of every session.
- **Only for some files:** put it in `.claude/rules/` with a `paths` pattern.
- **Only when someone asks for that task:** make it a skill.
- **It must never be broken:** use a permission rule or a hook. The other three are advice.

It's like signs in a building. `CLAUDE.md` is the sign at the front door that everyone reads. A path rule is the sign on the lab doors: you read it when you open one, and it can hang on every lab door on every floor.

### 2. Worked example

Your repo has 30 packages. Each keeps its own Terraform files, and those files need special care. This is `.claude/rules/terraform.md`:

```markdown
---
paths:
  - "**/*.tf"
  - "infra/**/*"
---

# Terraform rules

- Pin every provider version
- Tag each resource with its team and cost center
- Never put a secret in a .tf file
```

- Claude opens `packages/search/deploy/main.tf`: the rule loads.
- Claude opens `packages/search/src/index.ts`: the rule stays out.
- Someone adds package 31 next month: the pattern already covers it.

### 3. How to read a pattern

| Pattern | Matches |
|---|---|
| `**/*.tf` | `.tf` files in any folder |
| `infra/**/*` | Everything under `infra/`, at any depth |
| `src/components/*.tsx` | `.tsx` files directly in that folder, not in folders below it |
| `src/**/*.{ts,tsx}` | `.ts` and `.tsx` files anywhere under `src/` |

`**` means "any number of folders". A single `*` stays inside one folder.

### 4. How the options differ

| Place | Loads | Best for |
|---|---|---|
| Root `CLAUDE.md` | Every session, at the start | Rules for all work |
| `@path` import in `CLAUDE.md` | Every session, at the start | Tidy files. It saves no space |
| `.claude/rules/x.md` **without** `paths` | Every session, at the start | Splitting a long `CLAUDE.md` by topic |
| `.claude/rules/x.md` **with** `paths` | When Claude works on a matching file | One kind of file, spread over many folders |
| `services/billing/CLAUDE.md` | When Claude works in that folder | Rules for one folder |
| A skill | When you call it, or when it fits the task | A task with steps, such as a release |

The two that get mixed up most are the last rule row and the folder `CLAUDE.md`. Ask: **is it about one place, or one kind of file?** One place fits a folder `CLAUDE.md`. One kind of file in many places fits a path rule.

### 5. The traps

- **"Put it in the root `CLAUDE.md` under a clear heading."** It works, and it loads for every task. If the question says the rules shouldn't take up space the rest of the time, this is wrong.
- **"Copy a `CLAUDE.md` into each folder."** Thirty copies soon say thirty different things.
- **"Make it a skill."** Someone has to call it, or Claude has to think of it. If the question says *automatically*, choose the path rule.
- **Leaving out `paths`, or misspelling it.** `paths` is the only setting Claude Code reads in a rule file. With `path:` or `globs:`, the setting is ignored and the rule loads in every session.
- **Treating a rule as a lock.** A rule guides Claude. To make something impossible, use a `deny` permission rule.

### 6. How to spot it in a question

Look for **three clues together**: the files are of one *kind*, they're in *many folders*, and the rules should apply *automatically* or *only then*. All three point to `.claude/rules/` with `paths`.

### Check yourself

?? A rule file has no `paths` at the top. When does it load?
!! At the start of every session, like the main `CLAUDE.md`.

?? The rules are only for the `legacy/` folder. Path rule or folder `CLAUDE.md`?
!! Either can work, because it's one place. `legacy/CLAUDE.md` is the simple choice.

?? After `/compact`, is a path rule still in the context?
!! Not until it's needed again. It loads the next time Claude works on a matching file. The root `CLAUDE.md` is put back straight away.

---

## Deep Lesson 4: Keeping Exact Facts in Long Chats
<!-- id: deep_04 | domain: d5 | minutes: 7 | easy: easy_21 | sources: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents https://platform.claude.com/docs/en/build-with-claude/context-windows -->

**In one sentence:** copy amounts, dates and ID numbers into their own small block, keep that block out of the summary, and send it with every request.

### 1. Start from the basics

Claude has no memory between requests. Your app sends the whole conversation each time. In a long chat that gets big, so apps shrink it in one of two ways:

- **Summary:** older messages are replaced with a short summary.
- **Sliding window:** only the latest messages are kept, and the older ones are dropped.

Both are fine for the *story*. Both are bad for *exact details*. A summary turns "$1,284.60 on February 9" into "a refund from early February". A window drops it completely. After that, Claude can't look it up, because the original words are gone.

Think of a nurse at the end of a shift. The nurse can tell the next one how the day went in their own words. But the dose and the time are written on the chart, and nobody retells those from memory.

### 2. Worked example

Your app keeps a small record of facts and puts it at the top of every request:

```python
case_facts = {
    "customer_id": "C-20418",
    "issues": [
        {"order": "A-7731", "problem": "damaged", "refund_agreed": "184.60 USD",
         "agreed_on": "2026-02-09", "status": "approved"},
        {"order": "A-7802", "problem": "late", "promised_by": "2026-02-14",
         "status": "waiting for courier"},
    ],
}

def build_messages(summary, recent_messages, case_facts):
    return [
        {"role": "user", "content":
            "CASE FACTS (exact, use these values):\n" + json.dumps(case_facts) +
            "\n\nEARLIER IN THIS CHAT (summary):\n" + summary},
        {"role": "assistant", "content": "Understood."},
        *recent_messages,
    ]
```

When a fact changes, your code **updates the record**. If the refund on A-7731 goes from $184.60 to $150.00, there is one value in the block, and it's the new one.

### 3. What goes in the block, and what doesn't

| Goes in the case facts | Stays in the summary |
|---|---|
| Amounts, percentages, dates | How the customer feels |
| Order, account and claim numbers | What was discussed, in general |
| What was agreed or promised, and its status | Questions that are already answered |

Keep it small. A block with everything in it is just a second long chat.

### 4. How the options differ

| Fix | Does it keep the exact number? |
|---|---|
| Ask for a longer or more careful summary | No. It lowers the risk, and the words are still rewritten |
| Use a bigger context window | No. The same thing happens later |
| Raise the output limit (`max_tokens`) | No. That only controls how long one reply can be |
| Ask Claude to check its summary | No. The original messages are gone, so there's nothing to check against |
| **Case facts block, outside the summary** | **Yes. The value is never rewritten** |

### 5. The rest of the context family

The guide puts three more ideas beside this one:

- **Trim tool results before they go in.** If an order lookup returns 40 fields and you need 5, cut it to 5 in code. Telling Claude to ignore the other 35 saves nothing.
- **Put key findings first.** Claude reads the start and end of a long input best, and can miss the middle.
- **Every tool definition takes up space** before the first message. Connect only the tools the agent needs.

### 6. How to spot it in a question

- "Gives the wrong amount or date **after the chat gets long**": **case facts block**.
- "The customer has **three problems** and the agent mixes them up": **a separate entry for each issue**, with its own status.
- "Finds the first and last points but **misses the middle**": **key findings at the top, with clear headings**.
- "**Slows down after many lookups**": **trim the tool results**.

### Check yourself

?? Why doesn't a bigger context window fix a blurred amount?
!! The chat still gets summarized or cut later, and the same details get lost. The window only moves the moment.

?? The agreed refund changes. Do you add a new line to the block?
!! Update the entry, so that there is one current value. Two amounts in the block leave Claude to guess.

?? Your app saves the facts in a database but doesn't send them. Does Claude know them?
!! No. Claude sees only what is in the request.

---

## Deep Lesson 5: When Sources Disagree, and Where Each Fact Came From
<!-- id: deep_05 | domain: d5 | minutes: 7 | easy: easy_20 | sources: https://www.anthropic.com/engineering/multi-agent-research-system -->

**In one sentence:** keep every claim tied to its source and date all the way to the final report, and when good sources disagree, show both and say why.

### 1. Start from the basics

In a research system, several subagents read sources, and another one writes the report. Facts pass through many hands. At each step someone shortens the text, and two things get lost:

- **Where it came from.** "Sales grew 12%" is hard to trust with no source.
- **When and how it was measured.** Without that, two correct numbers can look like a mistake.

Suppose one source says a city has 410,000 cyclists and another says 260,000. That looks like a contradiction. Then you learn that the first counted everyone who rode *once in the year*, and the second counted people who ride *every week*. Both are right. If a writer picks one, or takes the average, the reader gets something false.

### 2. Worked example

Ask every subagent to return its findings in a fixed shape:

```json
{
  "claim": "260,000 people in the city cycle every week",
  "value": 260000,
  "source": "City Transport Survey, page 14",
  "url": "https://example.org/transport-survey",
  "published": "2026-03",
  "measured": "2025, people who cycle at least weekly",
  "excerpt": "an estimated 260,000 residents cycle at least once a week"
}
```

The report writer is told to keep `source`, `published` and `measured` with each claim. The report can then say:

> **How many people cycle?** The city's survey counts 260,000 weekly riders (2025). A bike industry report gives 410,000, counting anyone who rode at least once in 2024. The two measure different things, so the weekly figure is the better guide to daily traffic.

Both numbers are there, with source and date, and the reader knows which one to use and why.

### 3. Who decides?

| Role | Job |
|---|---|
| Subagent that finds the conflict | Finish the work, report both values, and mark the conflict. Don't choose |
| Coordinator | Decide what to do: look for a third source, or keep both |
| Report writer | Show what is well supported and what is disputed, in separate parts |

### 4. How the options differ

| Option | What's wrong with it |
|---|---|
| Use the newest | Newer isn't always better, and it may measure something else |
| Use the more trusted source | Hides that a good source disagrees |
| Take the average | Creates a number that no source supports |
| Leave the topic out | The reader doesn't know there was a question |
| Stop and ask a person every time | Too slow for something a clear note can explain |
| **Show both, with source, date and reason** | **Nothing. This is the answer** |

There is one time to lean on the newer one: when a **newer version replaces an older one**, such as a price list or a policy. Even then, say that the old one exists and what changed.

### 5. The traps

- **Asking for sources at the end.** If the subagents didn't keep them, the writer can only guess. Fix it at the first step, not the last.
- **"Tell the writer to add citations."** The same problem. The links were already lost.
- **A list of links at the bottom.** It doesn't say which claim came from which link.
- **One style for everything.** Numbers read best in a table, news in sentences, and technical findings in a list.

### 6. How to spot it in a question

- "Two **credible** sources", "figures don't match": **show both with source and date**.
- "Can't tell **which source** a claim came from": **claim and source kept together from the first subagent**.
- "Looks like a contradiction, but the reports are from different years": **ask subagents for the date of the data**.
- "Report sounds equally sure about everything": **separate what is established from what is disputed**.

### Check yourself

?? Two trusted reports give 8% and 15% for different years. What goes in the report?
!! Both, each with its source and year, and a line saying that the years differ.

?? The final report has no sources. Where is the fix?
!! In what the subagents return. They have to send claim and source together, and the writer has to keep them.

?? Why is an average wrong?
!! No source supports it, and it hides the reason why the figures differ.

---

## Deep Lesson 6: Starting Subagents, and Resume, Fork or Start Fresh
<!-- id: deep_06 | domain: d1 | minutes: 8 | easy: easy_05 | sources: https://code.claude.com/docs/en/agent-sdk/subagents https://code.claude.com/docs/en/agent-sdk/sessions -->

**In one sentence:** a coordinator needs permission to start subagents, a subagent knows only what you write in its prompt, and a session can be continued, copied or replaced.

### 1. Start from the basics

A **coordinator** is the main agent. A **subagent** is a helper it starts for one piece of work. Three facts explain most exam questions here:

1. **Starting a helper is a tool call.** The exam guide calls that tool `Task`. If `Task` isn't in the coordinator's `allowedTools`, the coordinator has no way to hand work out.
2. **A helper starts with an empty head.** It doesn't see the coordinator's chat, and it doesn't remember an earlier run.
3. **A helper only sends back its final message.** Everything it read stays with it, which keeps the coordinator's context small.

It's like handing a job to a new contractor. They're skilled, but they weren't in the meeting. If the note says "fix the issue we talked about", they can't start.

### 2. Worked example

```python
options = ClaudeAgentOptions(
    allowed_tools=["Task", "Read"],          # "Task" lets it start subagents
    agents={
        "log-reader": AgentDefinition(
            description="Reads server logs and lists errors. Use for any log question.",
            prompt="You read logs. Report each error with its time, service and count.",
            tools=["Read", "Grep", "Glob"],  # it can look, but not change anything
        ),
        "report-writer": AgentDefinition(
            description="Writes the incident report from findings it is given.",
            prompt="You write short incident reports. Use only the findings in the task.",
            tools=["Write"],
        ),
    },
)
```

- **`description`** tells the coordinator *when* to use this helper.
- **`prompt`** tells the helper *how* to work.
- **`tools`** limits what the helper can touch. Leave it out, and the helper gets everything.

Then look at what the coordinator writes when it hands over the job:

| Weak | Strong |
|---|---|
| "Write the incident report based on the logs." | "Write the incident report. Findings: 1) payments service, 214 timeouts from 14:02 to 14:19, source payments.log. 2) database, connections at the limit of 100 from 14:01, source db.log. Audience: support team." |

The writer never saw the logs. The findings have to be *in the prompt*, with their sources.

**Two at once.** To run helpers in parallel, the coordinator makes several `Task` calls **in one reply**. One call per reply runs them one after the other.

**A name to know:** current versions of Claude Code call this tool `Agent`, and older ones call it `Task`. The exam guide says `Task`, so look for `Task` in the options.

### 3. Resume, fork or start fresh

A session is the saved conversation: every message, file read and result.

| Situation | Do this | Why |
|---|---|---|
| Carry on with yesterday's work, and little has changed | **Resume** it: `--resume <name>` | All the earlier work is still there |
| Same, but a few files changed | **Resume, and say which files changed** | Claude re-reads those and keeps the rest |
| Most of what it read is out of date | **Start fresh with a short written summary** | Old results in the context would mislead it |
| Try two ideas from the same starting point | **Fork** it: `fork_session` | Each copy has the history, and neither sees the other |

Don't count on Claude to notice that a file changed since it read it. It may trust the copy in its context, so tell it.

A fork copies the conversation, not the files. If both forks edit code, give each its own git worktree.

### 4. The traps

- **"Subagents share the coordinator's memory."** They don't. Pass it in the prompt.
- **"Paste the whole chat to be safe."** That fills the helper's context with noise. Pass the findings it needs.
- **"Give the coordinator step-by-step orders."** Give it the goal and what a good result looks like, so it can adapt.
- **"Resume, always."** With stale results, a fresh start and a summary is more reliable.
- **"Always run every subagent."** The coordinator should choose the ones this question needs.

### 5. How to spot it in a question

- "The coordinator does all the work itself": **is `Task` in `allowedTools`?**
- "The report is vague or generic": **the findings weren't in the prompt**.
- "Subagents run one at a time": **several `Task` calls in one reply**.
- "Gives answers about old code after a big change": **start fresh with a summary**.

### Check yourself

?? A synthesis subagent writes a report with no real findings in it. What's missing?
!! The earlier findings, in full, in its prompt. It can't see what the other subagents returned.

?? Three files changed since last night's session. Resume or start again?
!! Resume, and name the three files so that Claude reads them again.

?? What does `fork_session` give you that a new session doesn't?
!! The whole history up to that point, in a separate copy.

---

## Deep Lesson 7: Checking Extracted Data, and Timing Batches
<!-- id: deep_07 | domain: d4 | minutes: 7 | easy: easy_16 | sources: https://platform.claude.com/docs/en/build-with-claude/batch-processing https://platform.claude.com/docs/en/build-with-claude/structured-outputs -->

**In one sentence:** a schema checks the shape, your code checks the values, a retry fixes only what is on the page, and a batch needs its 24 hours counted in your deadline.

### 1. Start from the basics

Say Claude reads an invoice and fills in a form. Three different things can go wrong, and each has its own fix:

| Problem | Example | Fix |
|---|---|---|
| **Wrong shape** | The total is text, or a bracket is missing | A tool with a JSON schema |
| **Wrong value** | The lines add up to $660 and the total says $690 | A check in your code |
| **Not there** | The invoice has no purchase order number | A field that can be null |

People lose marks by using the fix for one problem on another. A stricter schema can't add up. A retry can't find a number that isn't on the page.

### 2. Worked example: let the data show its own problems

Ask for the printed total *and* the lines, so your code can compare them:

```python
record = extract(invoice)     # returns stated_total, line_items, ...

calculated = sum(item["amount"] for item in record["line_items"])
record["calculated_total"] = calculated
record["conflict_detected"] = abs(calculated - record["stated_total"]) > 0.01

if record["conflict_detected"]:
    record = extract_again(
        document=invoice,                     # 1. the original
        failed_output=record,                 # 2. what came back
        error=f"Lines add up to {calculated}, but stated_total is "
              f"{record['stated_total']}. Re-read both.",   # 3. the exact problem
    )
```

If they still don't match after the retry, the invoice itself may be wrong. Send it to a person, with both numbers.

### 3. Will a retry help?

| The failure | Retry? |
|---|---|
| The date came back as "3rd of May", and you need `2026-05-03` | Yes. The date is on the page |
| A value landed in the wrong field | Yes |
| The price list is "in Appendix C", and you never sent Appendix C | No. Send Appendix C, or leave it null |
| The document doesn't say | No. Allow null |

### 4. Learn from what people reject

When a review tool reports problems and people dismiss some of them, you want to know *which kind*. Add a field to each finding, such as `detected_pattern: "unused variable"`. After a week, count the dismissals for each pattern. Now you know which rule to fix. Without the field, all you know is that people are unhappy.

### 5. Batches: count the 24 hours

The Message Batches API costs half as much. A batch may take **up to 24 hours**, with no promise that it's faster. So the worst case is:

**waiting for the next batch to be sent + 24 hours of processing**

Example: results are due within 30 hours of a document arriving.

- 30 − 24 leaves 6 hours, so batches have to go out **at least every 6 hours**.
- Every 4 hours is safer: 4 + 24 = 28, which leaves 2 hours spare.
- Once a day fails: 24 + 24 = 48.

Three more habits the guide tests:

- **Try a small sample first.** Fix the prompt on 20 documents before you send 20,000.
- **Resend only what failed**, using `custom_id` to find it. If a document was too long, split it before you send it again.
- **No back-and-forth with your own tools.** A batch request can't wait for your code to run a tool and answer. That needs the real-time API.

### 6. How to spot it in a question

- "Matches the schema, but the numbers are wrong": **a check in code**.
- "Fails every time, on documents that don't have the field": **null, not a retry**.
- "Results within N hours": **N − 24 is the longest gap between batches**.
- "Developers dismiss many findings, and we don't know why": **`detected_pattern` on each finding**.

### Check yourself

?? Results are due within 26 hours. How often do you send batches?
!! At least every 2 hours, because 26 − 24 = 2.

?? What three things go into a good retry?
!! The original document, the failed output, and the exact error.

?? Claude is 95% confident in a total that doesn't add up. Trust it?
!! No. Add the lines up in code. How sure Claude feels isn't a check.
