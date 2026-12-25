# CCA-F (CCAR-F) Complete 21-Lesson Easy Study Guide (10th-Grade Edition)

Every single topic on the **Claude Certified Architect – Foundations** exam, explained in plain English so you can study without confusion and pass with confidence on **January 4, 2027**.

---

## Lesson 1: The Golden Rule (Programmatic Enforcement vs. Prompt Guidance)
<!-- id: easy_01 | domain: core | badge: Core Law -->

**Plain-English Summary:**
A **prompt** is an instruction you write to Claude in plain English, like "Never delete files." **Programmatic enforcement** is real computer code (like a hook, schema, or `if`-statement) that physically blocks a bad action before it can happen. This matters because it is the #1 rule on the CCA-F exam: whenever a rule *must never be broken*, real code always beats a polite instruction.
*Watch / Read:* [Saurav GenAI CCA-F Full Course](https://www.youtube.com/watch?v=-shVeIyObJ0) · [Claude Code Hooks Docs](https://code.claude.com/docs/en/hooks)

### 1. The Core Difference: Prompt Guidance vs. Programmatic Enforcement
- **Weak / Common Way (Prompt Guidance):** You type `"ALWAYS check customer ID before refunding"` into the system prompt or `CLAUDE.md`. Prompts are *probabilistic* (meaning Claude usually follows them, maybe 95% of the time, but can still forget when a chat gets long or confusing).
- **Strong / Right Way (Programmatic Enforcement):** You put a **hook** (a script that automatically runs before a tool executes) or a code check in front of the action. Code is *deterministic* (meaning it runs the exact same way 100% of the time, with zero exceptions).
- **Everyday Comparison:** A prompt is like taping a paper sign on a door that says *"Please don't open."* Programmatic enforcement is putting a deadbolt lock on that door.

### 2. Real-World Analogy: The Bank Vault Limit
Imagine a bank tells its clerks: *"Please never hand out more than $500 without a manager's signature."* On a busy Friday afternoon, a tired clerk might forget and hand out $800 anyway. Now imagine the bank's computer physically locks the cash drawer on any payout over $500 until a manager swipes their badge. Even on the craziest day, the rule is impossible to break. On the exam, the paper memo is the system prompt, and the computer lock is a `PreToolUse` hook or code gate.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Block refunds over $500 | Add `"Always escalate refunds > $500"` to the system prompt | Add a programmatic gate in code or a `PreToolUse` hook that blocks `process_refund` when `amount > 500` |
| Never run `rm -rf` in Claude Code | Write `"Never run rm -rf"` in `CLAUDE.md` | Add a `deny` permission rule in the committed `.claude/settings.json`, or a `PreToolUse` hook on `Bash` that exits with code `2` |
| Always return valid JSON | Tell Claude `"Respond ONLY in valid JSON"` | Use schema enforcement (Structured Outputs or schema-defined tool) plus validation |
| Stop a runaway agent loop | Ask Claude `"Please stop if you use too many tokens"` | Track `usage` tokens in your Python loop and `break` programmatically at 100% |
| Enforce tool call order | Add 5 few-shot examples showing tools in order | Enforce the prerequisite in a `PreToolUse` hook or orchestration state gate |

### The Exam Shortcut
**Spot words like `"ALWAYS"`, `"NEVER"`, `"MUST"`, `"zero exceptions"`, `"guarantee"`, or `"compliance"`.** Immediately cross out any option that says *"update the system prompt"*, *"add a rule to CLAUDE.md"*, or *"add more few-shot examples"*. Pick the option that uses a **code mechanism** (hook, permission rule, gate, schema, or programmatic stop). Lesson 21 shows when to pick a permission rule and when to pick a hook.

---

## Lesson 2: Model Tiers (Haiku, Sonnet, Opus) & The 6 Production Scenarios
<!-- id: easy_02 | domain: core | badge: Core -->

**Plain-English Summary:**
Anthropic makes three Claude model tiers — **Haiku** (fast and cheap), **Sonnet** (balanced everyday workhorse), and **Opus** (deepest thinker, highest cost). On the exam, you also aren't tested on random trivia: every sitting drops you into **4 of 6 real-world production systems**. Knowing both how to pick the right model tier and what each of the 6 scenarios loves to test keeps you from falling for cost or complexity traps.
*Watch / Read:* [Anthropic Models Docs](https://platform.claude.com/docs/en/about-claude/models/overview) · [Partner Academy Exam Guide](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification)

### 1. The Core Difference: "Always Pick the Biggest Model" vs. "Match Tier to Workload"
- **Weak / Common Way:** Picking **Opus** for everything because "smartest = safest," or picking **Haiku** for hard multi-step architecture to save pennies. Both fail production judgment.
- **Strong / Right Way:** Anchor standard production agents on **Sonnet** (fast + smart enough for most work). Use **Haiku** for simple, high-volume sorting/routing where speed and cost matter most. Save **Opus** for the hardest multi-step reasoning or long-horizon agent work where capability beats cost.
- **The 6 Scenarios You Must Know:**
  1. *Customer Support Resolution Agent* (D1, D2, D5) — escalation rules, refund gates, structured errors & handoffs.
  2. *Code Generation with Claude Code* (D3, D5) — `CLAUDE.md` hierarchy, `.claude/rules/`, forked Skills, Plan Mode, sessions.
  3. *Multi-Agent Research System* (D1, D2, D5) — hub-and-spoke coordinator, explicit prompt context, parallel spawns, conflicting sources.
  4. *Developer Productivity with Claude* (D2, D3, D1) — built-in tools (`Grep`/`Glob`/`Read`/`Edit`), 4–5 scoped tools, `.mcp.json` secrets.
  5. *Claude Code for CI/CD* (D3, D4) — headless `-p` mode, `--output-format json`, hooks, independent review sessions.
  6. *Structured Data Extraction* (D4, D5) — nullable/`unclear` schemas, validation-retry loops, Batch API, stratified sampling.

### 2. Real-World Analogy: Hiring for a Restaurant Kitchen
You wouldn't hire a world-famous Michelin-star executive chef (**Opus**) just to sort incoming tomatoes and wash lettuce — that wastes money and slows down the line. A quick prep cook (**Haiku**) handles simple sorting fast and cheap. Your experienced line cook (**Sonnet**) cooks 90% of daily orders reliably. And you call in the executive chef (**Opus**) when a VIP asks for a brand-new 7-course tasting menu from scratch.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Classify 50,000 support tickets/hour into 4 tags | Run Opus in real time on every ticket | Use **Haiku** (fast, cheap, high-volume classification/routing) |
| Build a standard production support or coding agent | Default to Opus to be "extra sure" | Use **Sonnet** (balanced speed, cost, and intelligence workhorse) |
| Solve deeply tangled multi-file architecture & research | Force Haiku with a giant prompt | Use **Opus** (highest reasoning capability for hard long-horizon work) |
| Prep for exam scenarios | Memorize definitions without practicing systems | Prepare for **all 6 scenarios** (4 appear at random on exam day) |

### The Exam Shortcut
When a question describes a **routine production job** and offers Opus as a choice, pick **Sonnet** (or **Haiku** if it's simple high-volume routing/classification). Only pick **Opus** when the stem emphasizes **hard, complex multi-step reasoning** where accuracy beats cost.

---

## Lesson 3: Stateless API & The Agentic Loop (`stop_reason`)
<!-- id: easy_03 | domain: d1 | badge: D1 · 27% -->

**Plain-English Summary:**
The Claude Messages API is **stateless** — meaning Claude has zero memory between API calls, so your code must send the full conversation history (`messages` array) every single time. An **agentic loop** is simply a `while True` loop in your code that keeps calling Claude until `response.stop_reason` says `"end_turn"`. Checking `stop_reason` is the official contract that tells your app whether Claude is done, wants to run a tool, got cut off, or refused.
*Watch / Read:* [Anthropic Messages API](https://platform.claude.com/docs/en/api/messages) · [Building with Claude API Course](https://anthropic.skilljar.com/claude-with-the-anthropic-api)

### 1. The Core Difference: Guessing From Text vs. Branching on `stop_reason`
- **Weak / Common Way:** Reading `response.content[0].text` blindly, checking if Claude's reply contains words like `"I'm done"`, or using `max_loops = 10` as your main way to stop. Also crashing when a thinking block comes before text, or treating a cut-off response as complete.
- **Strong / Right Way:** Always inspect `response.stop_reason` first:
  - `"end_turn"` — Claude finished the job. Break out of the loop and find the `"text"` block.
  - `"tool_use"` — Claude wants you to run a tool. Execute it, append Claude's `assistant` message AND your `user` `tool_result` message to `messages`, then loop again.
  - `"max_tokens"` — Claude's answer got chopped off at the output limit! Never parse it as complete; retry with a higher cap, stream, or split the task.
  - `"refusal"` — Claude declined the request. Handle it cleanly instead of reading `.content[0].text`.
  - `"pause_turn"` — A server-side tool loop (like web search) paused; send the response back as-is to let Claude continue.
  - `"model_context_window_exceeded"` — The reply hit the full context window limit; compact/trim and handle explicitly.

### 2. Real-World Analogy: The Doctor with Zero Short-Term Memory
Imagine visiting a brilliant doctor who forgets everything the moment you leave the room. Every time you walk back in (**each API call**), you have to hand them the **full folder** of your symptoms and every lab result so far (`messages` array). When they finish reading, they hand you a slip marked with a clear checkbox (`stop_reason`): **"Go get an X-ray"** (`tool_use`), **"You're all done, go home"** (`end_turn`), **"Page ran out of space mid-sentence"** (`max_tokens`), or **"I can't do this procedure"** (`refusal`). You never guess what to do from their handwriting — you check the official box.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Decide when the agent loop should stop | Search Claude's reply text for `"Task complete"` or rely solely on `max_loops = 10` | Break when `response.stop_reason == "end_turn"` (keep max iterations only as a safety net) |
| Give Claude memory of tool results | Expect Claude to remember the previous API call automatically | Append both the `assistant` `tool_use` block and the `user` `tool_result` block to `messages` |
| Handle `stop_reason == "max_tokens"` | Parse whatever partial JSON/text came back as the final answer | Treat it as truncated: never parse as complete; retry with higher `max_tokens` or split work |
| Read text safely from `response.content` | Always grab `response.content[0].text` | Check `stop_reason` first, then find the block with `type == "text"` (thinking blocks may come first) |

### The Exam Shortcut
**`stop_reason` is the law of the loop.** Any option that parses natural-language text (`"if 'done' in text"`) to end a loop, ignores `"max_tokens"`, or relies on Claude "remembering" across stateless calls is an instant elimination.

---

## Lesson 4: Token Budgets (80% Soft Warning vs. 100% Hard Stop)
<!-- id: easy_04 | domain: d1 | badge: D1 · 27% -->

**Plain-English Summary:**
Every time your agentic loop runs another turn, you resend the whole growing conversation history — so **each later turn costs more tokens than the last**. A **token budget** tracks total input + output tokens from `response.usage` *outside* the model. At ~80% of the budget you nudge Claude to wrap up; at 100% your code forcibly stops the loop.
*Watch / Read:* [Anthropic Token Counting & Usage](https://platform.claude.com/docs/en/build-with-claude/token-counting)

### 1. The Core Difference: Hoping Claude Stops vs. Two-Stage Budget Control
- **Weak / Common Way:** Putting `"Don't spend too many tokens"` in the system prompt, or counting only the last response's tokens instead of the cumulative total. Without an external stop, a stuck loop burns money forever.
- **Strong / Right Way:** Track **cumulative** `input_tokens + output_tokens` after every API call in your Python/TS code:
  - **Soft Warning (~80%):** Inject a user message like `"TOKEN BUDGET WARNING: summarize your findings and wrap up in 1–2 turns."` This gives Claude a chance to finish gracefully with a clean final answer.
  - **Hard Stop (100%):** Your code executes `break` programmatically outside the model. No extra API call is allowed.

### 2. Real-World Analogy: Prepaid Parking Meter with a 10-Minute Beep
Think of a prepaid parking garage pass with a **2-hour limit** (100% budget). At **1 hour 36 minutes** (80%), your phone buzzes: *"Heads up, wrap up your shopping and head to the exit!"* That's the soft warning so you leave cleanly with your bags. If you ignore it and hit **2 hours** (100%), the exit gate automatically locks in overtime fees and cuts off access. You don't ask the shopper to "keep track of time in their head" — the timer outside enforces both the warning and the cutoff.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Enforce a strict $ or token ceiling | Tell Claude in the system prompt `"Keep total tokens under 100k"` | Sum `usage.input_tokens + usage.output_tokens` in code and `break` at 100% |
| Avoid losing all work when budget nears limit | Hard-kill the loop with zero warning at 100% | Inject a soft wrap-up message around **80%**, then hard-stop at **100%** |
| Estimate loop cost accurately | Assume turn 10 costs the same tokens as turn 1 | Remember history grows every turn, so `input_tokens` compounds on each iteration |
| Stop an infinite research loop | Let Claude decide on its own when to stop researching | Combine `stop_reason` termination + token budget hard stop + safety max-iterations cap |

### The Exam Shortcut
Remember the magic pair: **80% = soft prompt nudge to wrap up; 100% = programmatic `break` in your own code.** Claude cannot accurately count its own cumulative tokens across turns.

---

## Lesson 5: Hub-and-Spoke Multi-Agent Orchestration & Isolated Contexts
<!-- id: easy_05 | domain: d1 | badge: D1 · 27% -->

**Plain-English Summary:**
When a job gets too big for one agent, you split it into a **hub-and-spoke** team: one **coordinator** (the hub) in the center and specialized **subagents** (the spokes) around it. Subagents run in **brand-new, isolated context windows** (they see *nothing* from the coordinator unless you explicitly paste it into their task prompt), and subagents **never talk directly to each other**. This keeps each worker focused, prevents tool overload, and stops one crash from sinking the whole system.
*Watch / Read:* [Anthropic: Intro to Subagents](https://anthropic.skilljar.com/introduction-to-subagents) · [Claude Code Subagents Docs](https://code.claude.com/docs/en/sub-agents)

### 1. The Core Difference: Flat Everything-Agent vs. Hub-and-Spoke
- **Weak / Common Way:** Putting 20 tools and every instruction into one giant "do-everything" agent, letting subagents message each other peer-to-peer, or dumping the entire raw chat transcript into every subagent.
- **Strong / Right Way (4 Rules of Hub-and-Spoke):**
  1. **Coordinator mediates everything:** Subagents report back *only* to the coordinator; they never talk directly to sibling subagents.
  2. **Isolated context windows:** A subagent starts completely blank. Pass **only the exact facts it needs** explicitly in its delegation prompt.
  3. **Single responsibility + 4–5 scoped tools:** Give each subagent only the 4–5 tools for its job (e.g., `order-lookup` only reads orders; `refund` only processes refunds).
  4. **Isolated failure & normalized output:** Set timeouts per subagent, return standardized output shapes, and if one subagent fails, handle its failure cleanly without crashing siblings.

### 2. Real-World Analogy: The Restaurant Head Chef & Line Stations
In a busy restaurant, the **Head Chef (Coordinator)** reads the customer's ticket and calls out exact orders to the **Grill Cook**, **Salad Cook**, and **Pastry Cook (Subagents)**. The Grill Cook doesn't need to hear the customer's life story or gossip directly with the Pastry Cook — they just need `"Table 4: 1 medium-rare steak, no butter"` (**explicit context**). If the ice-cream machine breaks at the Pastry station (**isolated failure**), the Grill Cook still finishes the steak, and the Head Chef decides how to tell the table.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Give a refund subagent the order details | Assume it can read the coordinator's chat history automatically, OR dump the entire raw transcript | Write the **specific facts it needs** (`order_id`, `total`, `date`, `reason`) explicitly in the delegation prompt |
| Pass findings from Researcher to Writer | Let Researcher call Writer directly peer-to-peer | Researcher returns normalized findings to the **Coordinator**, who passes them to Writer |
| Prevent one failing repo scan from ruining an audit | Let the failed subagent raise an uncaught exception that aborts all 40 scans | Catch/isolate the failure, preserve the 39 completed scans, and return structured failure info |
| Split a tiny 2-step lookup into 5 subagents | Create 5 subagents for a 10-second task | Avoid **over-decomposition** — use subagents only when domain/tool/context isolation actually helps |

### The Exam Shortcut
**Isolated context + Explicit passing + Coordinator in the middle.** If an option says subagents *"automatically inherit coordinator history"* or *"message each other directly"* or *"receive the entire raw conversation dump"*, cross it out immediately.

---

## Lesson 6: Execution Patterns, Decomposition, State Machines & Sessions
<!-- id: easy_06 | domain: d1 | badge: D1 · 27% -->

**Plain-English Summary:**
A good architect knows *how* to schedule work (**parallel**, **sequential**, or **hybrid**), *when* to plan steps up front (**fixed pipeline** vs. **dynamic decomposition**), how to survive crashes (**state machines**), and how to handle Claude Code **sessions** (`--resume` vs. `fork_session`). Every choice depends on one simple question: *does Step B need Step A's answer before it can start?*
*Watch / Read:* [Building Effective Agents (Anthropic)](https://www.anthropic.com/research/building-effective-agents) · [Claude Code CLI Reference](https://code.claude.com/docs/en/cli-reference)

### 1. The Core Difference: Guessing Execution Flow vs. Dependency-Driven Design
- **Parallel vs. Sequential vs. Hybrid:**
  - **Parallel:** Steps are **independent** (scanning 40 separate repos). The coordinator spawns multiple subagent calls in **one single turn** and merges results once.
  - **Sequential:** Step B **needs Step A's output** (Research → Analyze → Write Report). Run A, wait, pass A's output explicitly to B.
  - **Hybrid:** Mix both (run 10 repo scans in parallel → merge them sequentially → write final report).
- **Fixed Pipeline vs. Dynamic Decomposition:**
  - **Fixed pipeline:** Steps are known ahead of time (extract → validate → format). Predictable, cheap, easy to test.
  - **Dynamic decomposition:** Open-ended investigation where the coordinator decides the next subtasks at runtime based on discoveries (needs tighter token budgets).
- **State Machines & Sessions:**
  - **State machine:** Model complex workflows as explicit states (`planning`, `executing`, `waiting_for_tool`, `escalating`, `complete`, `failed`) saved to disk so you can resume after a crash.
  - **`--resume <session>` vs. `fork_session`:** `--resume` continues the *same* session with full history intact. `fork_session` splits off an *independent branch* from a checkpoint — changes in the fork **never** go back to the original session.

### 2. Real-World Analogy: Making Dinner vs. Choosing a Travel Route
- **Parallel:** Boiling pasta, chopping salad, and baking garlic bread at the same time (independent!).
- **Sequential:** You *must* bake the cake before you can put frosting on it (dependency!).
- **Fixed vs. Dynamic:** Baking cookies from a recipe card (**fixed**) vs. exploring a new city by picking each next street based on what looks cool (**dynamic**).
- **`--resume` vs. `fork_session`:** Picking up the same video game save file (`--resume`) vs. making a second save slot to try a risky boss fight without ruining your main save (`fork_session`).

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Scan 40 independent repos for security issues | Run them 1-by-1 sequentially so context stays tidy | Spawn all independent scanners in **parallel** (isolated contexts, one turn fan-out) |
| Draft a report that requires research findings first | Spawn Researcher and Writer in parallel at the start | Run **sequentially**: Researcher finishes → Coordinator passes findings to Writer |
| Explore two risky refactoring ideas safely from one checkpoint | Continue in `--resume` and manually undo changes if Idea A fails | Use **`fork_session`** to create an independent branch that never pollutes the main session |
| Recover a 2-hour multi-step workflow after server reboot | Re-run from step 1 every time | Persist explicit **state machine** states/checkpoints and resume from the last completed state |

### The Exam Shortcut
Look at **data dependencies** first: *independent = parallel; B needs A = sequential*. Look at **session intent**: *keep going on same track = `--resume`; safe side-experiment = `fork_session`*.

---

## Lesson 7: Tool Descriptions as Routing & The 4–5 Tool Rule
<!-- id: easy_07 | domain: d2 | badge: D2 · 18% -->

**Plain-English Summary:**
Claude picks which tool to call almost entirely by reading each tool's **`description`** field — *not* by guessing from its name or hunting for hints in the system prompt. Also, giving one agent too many tools confuses it: **4–5 tools per agent** is the sweet spot, and accuracy drops sharply around **18+ tools**. If you need 20 tools, split them across focused subagents!
*Watch / Read:* [Anthropic Tool Use Guide](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) · [Writing Effective Tools for Agents](https://www.anthropic.com/engineering/writing-tools-for-agents)

### 1. The Core Difference: Vague Names & Tool Bloat vs. Crisp Boundary Descriptions
- **Weak / Common Way:** Writing a 3-word description like `"Search customers"` and stuffing 22 tools onto a single agent because "having everything available is convenient." When two tools sound similar (like `search_customers` and `lookup_account`), Claude picks the wrong one.
- **Strong / Right Way:**
  - Keep **4–5 tools per agent** (never 18+ on one agent).
  - Put 5 things in every tool `description`:
    1. **One-sentence purpose** (what it does and returns).
    2. **Parameter rules & formats** (e.g., UUID format, enums, defaults).
    3. **Boundary statement** (what it does *not* do, and which neighboring tool to use instead: *"Use this to FIND customers. To create one, use `create_customer`."*).
    4. **1–2 example inputs**.
    5. **Exact error / empty shape** (e.g., returns `{"matches": []}` vs `{"error": "permission_denied"}`).

### 2. Real-World Analogy: Kitchen Utensil Drawer vs. Giant Junk Drawer
If a drawer has **4 clearly labeled compartments** (Spatula, Whisk, Ladle, Tongs) with notes saying *"Use Tongs for hot pasta; use Ladle for soup,"* you grab the right tool in half a second. If you dump **25 unlabeled gadgets** into one messy junk drawer, you grab the garlic press when you wanted the peeler. Splitting tools into subagents is like organizing separate drawers by station.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Stop Claude from confusing `search_orders` and `get_order` | Rename them `tool_a` / `tool_b` or add routing hints only in the system prompt | Write clear **boundary statements** inside each tool's **`description`** telling Claude when to use which |
| System needs 22 tools across Git, Jira, Slack, Postgres | Register all 22 tools on one agent and upgrade to Opus | Split into **domain-scoped subagents** with **4–5 tools each** |
| Make sure Claude passes `"NA"` or `"EMEA"` for region | Ask politely in the description | Enforce `"enum": ["NA", "EMEA", "APAC"]` right inside the JSON **`input_schema`** |
| Help Claude distinguish empty vs error | Return raw string `"done"` | Document exact empty and error JSON shapes inside the tool description |

### The Exam Shortcut
Remember two numbers and one rule: **4–5 tools = reliable; 18+ tools = misrouting.** And whenever Claude keeps picking the wrong tool, the fix is almost always **rewriting the tool `description` with explicit boundaries** (or splitting into scoped subagents).

---

## Lesson 8: `tool_choice`, Structured Outputs & Syntax vs. Semantic Errors
<!-- id: easy_08 | domain: d2 | badge: D2 · 18% -->

**Plain-English Summary:**
When you want Claude to return strict JSON instead of chatty text, you use **`tool_choice`** or **Structured Outputs** (`output_config.format` / `strict: true`). Schemas eliminate **syntax errors** (broken JSON, missing fields, wrong data types), **but they cannot catch semantic errors** (valid JSON with the *wrong* number or hallucinated category). Only validation logic and human review catch semantic errors!
*Watch / Read:* [Structured Outputs Docs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Tool Choice Docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use#forcing-tool-use)

### 1. The Core Difference: Prompt-Only JSON vs. Schema Enforcement + Value Checks
- **Three `tool_choice` Values:**
  - `"auto"` *(default)* — Claude may reply in plain text OR call a tool.
  - `"any"` — Claude **must** call *some* tool from your list (you force tool action, Claude picks which tool).
  - `{"type": "tool", "name": "extract_data"}` — Claude **must** call that exact named tool (classic exam pattern for forcing structured extraction).
  - *In real work (December 2026):* some of the newest models, such as Claude Opus 5.6 and Sonnet 5.6, return a `400` error for `"any"` or a named tool, whatever the thinking settings. There you use `"auto"` with strict tools, or **Structured Outputs** (`output_config.format`). On the exam, remember **both**: schema-enforced mechanisms guarantee syntax, prompt instructions never do.
- **Syntax Errors vs. Semantic Errors:**
  - **Syntax error:** Missing comma, string `"forty"` instead of integer `40`, missing required key. **Fixed 100% by JSON Schema enforcement.**
  - **Semantic error:** Valid JSON where `total_amount` says `500` even though the invoice line items add up to `660` (or classifying a refund as `"shipping_delay"` when it was `"broken_item"`). **Schemas CANNOT catch this** — you need Pydantic/business-rule validators + evaluation/human review.

### 2. Real-World Analogy: The Standardized Scantron Bubble Sheet
A multiple-choice Scantron sheet (**JSON Schema**) guarantees you fill in a valid bubble A, B, C, or D — you physically cannot write a poem or leave question 3 as `"maybe"` (**zero syntax errors**). However, the Scantron sheet *cannot* stop you from bubbling in the **wrong answer** (**semantic error**)! You still need an answer key or teacher (**value validator / evaluation**) to check if the valid bubble actually matches reality.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Guarantee Claude always outputs valid JSON | Add `"Output ONLY valid JSON, no markdown"` to system prompt | Use **Structured Outputs** (`output_config.format` / `strict: true`) or a schema-defined tool forced via `tool_choice` |
| Force Claude to call *one* of 3 lookup tools (no text reply) | Use `tool_choice: "auto"` | Set `tool_choice: "any"` |
| Force Claude to call `extract_invoice` specifically | Use `tool_choice: "any"` | Set `tool_choice: {"type": "tool", "name": "extract_invoice"}` (or Structured Outputs) |
| Catch an invoice where `subtotal + tax != total` | Rely on `strict: true` JSON schema alone | Add **programmatic value/math validation** (e.g., Pydantic validator) after schema parsing |

### The Exam Shortcut
**Schemas fix format (syntax); validators & review fix truth (semantics).** Never pick a prompt instruction to guarantee JSON, and never assume a JSON schema guarantees factual accuracy.

---

## Lesson 9: Structured Tool Errors, `isRetryable` & 403 vs. Empty `[]`
<!-- id: easy_09 | domain: d2 | badge: D2 · 18% -->

**Plain-English Summary:**
Tools in production fail all the time — timeouts, rate limits, missing permissions, bad inputs. When a tool fails, returning a vague `"Error occurred"` or silently returning an empty list `[]` blinds the agent. Instead, return **structured error JSON** with `isRetryable` (`true`/`false`), the error category, what was attempted, and any partial results — and **never** mix up `"no results found"` with `"permission denied"`.
*Watch / Read:* [Anthropic Error Handling in Tool Use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use#handling-tool-use-errors)

### 1. The Core Difference: Silent Failure / Generic Strings vs. Structured Error Taxonomy
- **Weak / Common Way:** Returning `{"issues": []}` when a `403 Forbidden` permission error happens (so the agent thinks *"Oh, 0 bugs exist!"*), returning `"Something went wrong"`, or retrying invalid input 5 times in a loop.
- **Strong / Right Way (The 5 Error Types & `isRetryable`):**
  1. **Transient (`isRetryable: true`):** Timeout, `429` rate limit, `503` service unavailable. *Action:* Retry with backoff or narrower scope.
  2. **Validation (`isRetryable: false`):** Bad date format, missing required parameter. *Action:* Fix the arguments before calling again — blind retry fails.
  3. **Business Logic (`isRetryable: false`):** Insufficient balance, outside 30-day refund window. *Action:* Follow policy / inform user / escalate.
  4. **Permission (`isRetryable: false`):** `401`/`403` unauthorized. *Action:* Stop trying that tool, report access gap or escalate.
  5. **Not Found (`isRetryable: false`):** Record ID doesn't exist. *Action:* Verify ID or try alternative lookup.
- **Partial Failure Rule:** If a tool scanned 47 of 120 files before timing out, return `status: "partial_failure"` with the 47 completed files AND `"Scanned 47/120 before timeout"` plus suggested alternatives (e.g., `"Retry remaining scope"`).

### 2. Real-World Analogy: Checking a Locked Locker vs. an Empty Locker
Imagine asking a security guard to check Locker #12 for stolen laptops:
- **Empty result (`[]`):** The guard opens Locker #12, looks inside, and says *"Nothing in here."* You know the locker is clean.
- **Permission denied (`403`):** The guard doesn't have the key to Locker #12! If the guard lies and tells you *"Nothing in there"* (`[]`), you falsely report the building is safe when you never even looked inside! Returning structured error context tells the coordinator *why* Locker #12 wasn't checked and what *was* checked.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Tool gets HTTP `403 Forbidden` from Jira | Catch exception and return `{"issues": []}` so loop doesn't crash | Return structured error `{error_type: "permission", isRetryable: false}` — never disguise failure as empty |
| Security scan times out after 47/120 files | Return `null` or `"Scan failed"` and discard the 47 files | Return `status: "partial_failure"` with the 47 results, timeout cause, and narrower retry options |
| Tool fails due to `429 Rate Limit` | Treat it as permanent failure and immediately escalate | Mark `isRetryable: true` (transient) and retry with backoff |
| Tool fails because `order_id` was missing `"ORD-"` prefix | Blindly retry the exact same invalid call 3 times | Mark `isRetryable: false` (`validation`) and explain the required format so Claude fixes the input |

### The Exam Shortcut
**Never collapse Access Failure (`403`) into Empty (`[]`), and never discard partial results.** Only **transient** errors get `isRetryable: true`; permission, validation, business logic, and not-found are all `isRetryable: false`.

---

## Lesson 10: Model Context Protocol (MCP) — Tools, Resources, Prompts & Scopes
<!-- id: easy_10 | domain: d2 | badge: D2 · 18% -->

**Plain-English Summary:**
**MCP (Model Context Protocol)** is the universal USB-C port for AI apps: instead of writing custom glue code for GitHub, Slack, and Jira separately, an **MCP server** exposes capabilities once and any **MCP client** (like Claude Code or the Agent SDK) plugs right in. Every MCP server exposes **3 primitives** (**Tools**, **Resources**, **Prompts**), configured in either **project** (`.mcp.json`) or **user** (`~/.claude.json`) scope.
*Watch / Read:* [Claude Code MCP Docs](https://code.claude.com/docs/en/mcp) · [Anthropic: Intro to MCP](https://anthropic.skilljar.com/introduction-to-model-context-protocol)

### 1. The Core Difference: Mixing Up Primitives & Leaking Secrets vs. Clean MCP Design
- **The 3 MCP Primitives (Know These Cold!):**
  1. **Tools (Actions):** Functions Claude executes with arguments that compute or change things (e.g., `search_tickets`, `create_issue`, `process_refund`).
  2. **Resources (Read-Only Data):** Addressable, browsable data catalogs the client can read/attach (e.g., `kb://articles/{id}`, `tickets://open`, database schemas, docs). **Data, never actions.**
  3. **Prompts (Reusable Templates):** Packaged prompt workflows/rubrics shared by the server (e.g., `triage_ticket` with the team's P1–P4 severity rubric baked in).
- **Config Scopes & Secrets:**
  - **`.mcp.json` (Project scope):** Checked into Git so the **whole team** gets the exact same MCP servers.
  - **`~/.claude.json` (User scope):** Personal, **not** checked into Git — for personal experiments.
  - **Secrets Rule:** NEVER commit raw API tokens in `.mcp.json`. Always use `${ENV_VAR}` expansion (e.g., `"GITHUB_TOKEN": "${GITHUB_TOKEN}"`).
  - **Transports & Dynamic Updates:** Local servers commonly run over `stdio`, remote ones over HTTP/SSE. Servers can also emit `list_changed` notifications so clients refresh available tools dynamically without restarting.

### 2. Real-World Analogy: A Library Building
Imagine walking into a public library (**MCP Server**):
- **Resources** are the books and reference binders on the shelves (`kb://articles/42`) — **read-only data** you can browse and pull onto your desk.
- **Tools** are the **action desks** (the checkout scanner, the copy machine) where you submit inputs and make something happen.
- **Prompts** are the pre-printed **research worksheets** at the front desk (*"Follow these 5 steps to cite sources"*) — reusable know-how templates.
And `.mcp.json` is the library map posted on the wall for everyone, while `${ENV_VAR}` is keeping your personal library PIN in your pocket instead of writing it on the public wall!

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Expose a read-only catalog of open support tickets (`tickets://open`) | Wrap every static doc read as a mutating MCP Tool | Expose it as an **MCP Resource** (addressable read-only data) |
| Share a team-standard triage rubric across engineers via MCP | Hardcode the rubric inside 10 separate tool descriptions | Expose it as an **MCP Prompt** template |
| Share the GitHub MCP server config with your entire team | Put it in `~/.claude.json` with `"GITHUB_TOKEN": "ghp_12345"` | Put it in committed **`.mcp.json`** using **`"${GITHUB_TOKEN}"`** env expansion |
| Allow Claude to create a Jira ticket with inputs | Make it an MCP Resource | Expose it as an **MCP Tool** (an action with parameters) |

### The Exam Shortcut
Ask: **Is it an action (`Tool`), read-only browsable data (`Resource`), or a reusable rubric/template (`Prompt`)?** And for team sharing: **`.mcp.json` + `${ENV_VAR}`** always beats `~/.claude.json` or raw keys.

---

## Lesson 11: The `CLAUDE.md` Hierarchy, `CLAUDE.local.md`, `@imports` & Commands
<!-- id: easy_11 | domain: d3 | badge: D3 · 20% -->

**Plain-English Summary:**
`CLAUDE.md` files are instruction manuals Claude Code reads automatically at startup so you don't repeat project rules every session. **Where** you save a `CLAUDE.md` file decides *who* gets it (just you vs. your whole team) and *when* it loads (always vs. only in one subfolder). Knowing the 4 levels — plus `@path` imports and `/memory`, `/context`, `/compact` — is worth easy points in Domain 3 (20% of the exam).
*Watch / Read:* [Claude Code Memory & CLAUDE.md Docs](https://code.claude.com/docs/en/memory) · [Claude Code 101](https://anthropic.skilljar.com/claude-code-101)

### 1. The Core Difference: Wrong File Scope vs. Exact Hierarchy Placement
- **The 4 `CLAUDE.md` Locations:**
  1. **`~/.claude/CLAUDE.md` (User / Personal-Everywhere):** Not in Git. Loaded across *all* your projects, for *you only*.
  2. **`PROJECT_ROOT/CLAUDE.md` or `.claude/CLAUDE.md` (Project / Team):** Committed to Git. Loaded for **every teammate** on the project.
  3. **`subdirectory/CLAUDE.md` (Directory):** Committed to Git. Loaded **only when Claude works inside that subfolder** (e.g., `shop/billing/CLAUDE.md`).
  4. **`CLAUDE.local.md` (Personal-This-Project):** Added to `.gitignore`. Loaded alongside the project `CLAUDE.md`, just for *your* local sandbox URLs or personal test data in this one repo.
- **`@path` Imports & Built-In Session Commands:**
  - **`@path/to/file`:** Pulls another file into `CLAUDE.md` (e.g., `See @docs/standards/testing.md`). Resolves relative to the file, recurses up to 4 hops, skipped inside code blocks, and **loads at launch** (organizes files cleanly, does *not* save startup context).
  - **`/init`:** Scans a codebase to generate a starter `CLAUDE.md`.
  - **`/memory`:** Opens memory files to view/edit what's configured.
  - **`/context`:** Shows which files *actually loaded* in the current session (first debugging step when Claude ignores a rule!).
  - **`/compact`:** Summarizes long chat history to free context. **Project-root `CLAUDE.md` survives compaction** (re-read from disk), while instructions typed only in chat are summarized away!

### 2. Real-World Analogy: Workplace Dress Code vs. Sticky Notes
- **`PROJECT_ROOT/CLAUDE.md`** = The official **Company Handbook** given to every employee on Day 1.
- **`subdirectory/CLAUDE.md`** = The **"Lab Safety Sign"** taped only on the Chemistry Room door (you only read it when you walk into Chemistry).
- **`CLAUDE.local.md`** = Your **personal sticky note** on your own desk monitor for this job (*"My local test server is port 4001"* — hidden from teammates).
- **`~/.claude/CLAUDE.md`** = Your **personal pocket notebook** you carry between *every* job you ever work.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Share team coding & test rules with all teammates | Put them in `~/.claude/CLAUDE.md` (nobody else gets it!) | Put them in committed **`CLAUDE.md`** or **`.claude/CLAUDE.md`** |
| Store your personal local sandbox URL & test DB port for one repo | Commit it to project `CLAUDE.md` or use an `@import` to `~/home` | Put it in **`CLAUDE.local.md`** (and keep it in `.gitignore`) |
| Keep rules specific to `src/billing/` out of other tasks | Put all billing rules at the top of root `CLAUDE.md` | Put them in **`src/billing/CLAUDE.md`** |
| Debug why Claude ignored a rule, or keep rules after `/compact` | Re-type the rule in chat every 10 minutes | Run **`/context`** to inspect loaded files; store durable rules in root **`CLAUDE.md`** (survives `/compact`) |

### The Exam Shortcut
**Team = committed `CLAUDE.md`. Personal everywhere = `~/.claude/CLAUDE.md`. Personal this-repo = `CLAUDE.local.md`. Subfolder-only = `subdir/CLAUDE.md`.** If a teammate complains rules aren't shared, someone put team rules in `~/.claude/CLAUDE.md`!

---

## Lesson 12: Path-Scoped Rules, Forked Skills & Built-In Tools
<!-- id: easy_12 | domain: d3 | badge: D3 · 20% -->

**Plain-English Summary:**
When rules apply to *file types spread across many folders* (like all `*_test.py` or `src/api/**/*.ts` files), you use **`.claude/rules/`** with `paths:` globs instead of bloating `CLAUDE.md`. When you build reusable **Skills** (`.claude/skills/*/SKILL.md`), setting **`context: fork`** runs verbose work in an isolated subagent so your main chat stays clean, and **`allowed-tools`** locks down permissions. Plus, Claude Code's built-in tools should always be used incrementally (`Grep`/`Glob` → `Read` range → `Edit`).
*Watch / Read:* [Claude Code Skills Docs](https://code.claude.com/docs/en/skills) · [Intro to Agent Skills](https://anthropic.skilljar.com/introduction-to-agent-skills)

### 1. The Core Difference: Bloated Main Context vs. Scoped Rules & Forked Skills
- **Path-Scoped Rules (`.claude/rules/`):**
  Put markdown files in `.claude/rules/` with YAML frontmatter `paths:` (e.g., `paths: ["**/*_test.py"]`). Those instructions load **only** when Claude reads or edits matching files — saving context everywhere else!
- **Skills YAML Frontmatter (Heavily Tested!):**
  - `name` & `description` — tells Claude what the skill does and when to invoke it.
  - `context: fork` — runs the skill in a **separate isolated subagent** so noisy codebase exploration doesn't pollute your main conversation.
  - `allowed-tools: [Read, Grep, Glob]` — applies **least privilege** (e.g., a review skill cannot edit files or run `Bash`).
  - `argument-hint: "<path>"` — tells users what argument to pass (like `/codebase-map shop/billing`).
- **Built-In Tools (Incremental Investigation):**
  - `Glob` (find file paths like `**/*.ts`), `Grep` (search text inside files with regex), `Read` (read specific line ranges/images/PDFs), `Edit` (targeted edit using a unique text anchor), `Write` (create new file), `Bash` (shell command — working directory resets between calls!).
  - **Anti-pattern:** Reading 10 giant files in full before searching. **Right way:** `Glob`/`Grep` to locate → `Read` only the relevant line range → `Edit`.

### 2. Real-World Analogy: Sending an Intern to Summarize a Filing Cabinet
Suppose you're coding a complex feature (main conversation) and need a map of the `billing/` folder.
- **Without `context: fork`:** You dump 40 giant billing files onto your own desk, burying your current work in clutter.
- **With `context: fork` + `allowed-tools: [Read, Grep, Glob]`:** You hand an intern a **read-only flashlight** (no scissors or glue!) and say *"Go inspect `billing/` in the hallway and bring me back a 1-page summary."* Your desk stays spotless, and the intern literally cannot break any files.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Enforce Zod validation on all `src/api/**/*.ts` files across folders | Paste API rules into root `CLAUDE.md` (loads even when editing CSS) | Create a `.claude/rules/api.md` file with `paths: ["src/api/**/*.ts"]` |
| Run a noisy codebase-mapping or security-review skill without cluttering chat | Run it in the main conversation with all tools enabled | Set **`context: fork`** and **`allowed-tools: [Read, Grep, Glob]`** in the Skill frontmatter |
| Find and fix one bug in a 500-file repo | `Read` every file in the directory first | Use **`Grep`/`Glob`** to locate the line, **`Read`** that range, then **`Edit`** |
| Modify an existing function cleanly | Re-write the whole file with `Write` from memory | Use **`Edit`** with a unique surrounding text anchor |

### The Exam Shortcut
**Cross-folder file pattern = `.claude/rules/` with `paths:`. Noisy reusable workflow = Skill with `context: fork` + `allowed-tools`. Unfamiliar repo = `Grep`/`Glob` first, `Read` range second.**

---

## Lesson 13: Claude Code Hooks (`PreToolUse`, `PostToolUse`, Exit 0 vs. Exit 2)
<!-- id: easy_13 | domain: d3 | badge: D3 · 20% -->

**Plain-English Summary:**
**Hooks** are shell scripts defined in `settings.json` that run automatically at specific lifecycle moments in Claude Code (like right before or right after a tool runs). Unlike `CLAUDE.md` (which Claude *might* ignore), a **`PreToolUse` hook returning exit code `2`** (or JSON `permissionDecision: "deny"`) **deterministically blocks** an action before it executes. Remember: hooks in committed project `.claude/settings.json` apply to the whole team; `~/.claude/settings.json` is personal only.
*Watch / Read:* [Claude Code Hooks Reference](https://code.claude.com/docs/en/hooks) · [Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action)

### 1. The Core Difference: Guiding Behavior vs. Guaranteeing Behavior with Hooks
- **The 7 Core Hook Events to Know:**
  1. **`PreToolUse`:** Fires *before* a tool executes. Use to **block dangerous commands** (`rm -rf`, `curl prod`) or enforce prerequisites (e.g., verify customer ID before refund; run tests before `git commit`).
  2. **`PostToolUse`:** Fires *after* a tool completes. Use to auto-run linters/formatters (`npx eslint --fix` on `Edit|Write`) or normalize/trim noisy output.
  3. **`UserPromptSubmit`:** Fires when user hits Enter. Use to screen inputs or inject context.
  4. **`Stop`:** Fires when Claude is about to finish. Use to verify required steps actually ran.
  5. **`PreCompact`:** Fires right before history compaction. Use to save critical state before summarization.
  6. **`SessionStart` / `SessionEnd`:** Setup and logging.
  7. **`SubagentStop`:** Fires when a subagent finishes, to validate its output.
- **Exit Codes & Matchers (Must Memorize!):**
  - **Exit `0`** = Allow the action (can also output structured JSON for fine-grained decisions).
  - **Exit `2`** = **BLOCK the action** (stderr text or JSON `permissionDecision: "deny"` tells Claude why).
  - **No dedicated commit event!** *"Always run tests before committing"* = `PreToolUse` hook matching `Bash` with `"if": "Bash(git commit*)"`.

### 2. Real-World Analogy: Airport TSA Checkpoint vs. Flight Attendant
- **`PreToolUse` (Exit 2)** is the **TSA X-ray security gate**: if you try to bring something forbidden onto the plane, the gate physically stops you *before* you ever board.
- **`PostToolUse`** is the **baggage tagger / cleanup crew** right after a bag passes through: it stamps, formats, and trims tags automatically.
- **Wait until `PostToolUse` to block `rm -rf`?** Too late! That's like checking for a bomb *after* the plane already took off. Security blocks MUST go in **`PreToolUse`**.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Guarantee no developer ever runs `curl` against production | Put `"Never curl prod"` in `CLAUDE.md`, OR use a `PostToolUse` Slack alert | A `deny` permission rule in the committed `.claude/settings.json`, or a **`PreToolUse`** hook on `Bash` returning **exit 2 / deny** |
| Guarantee tests pass before every `git commit` | Look for a `PreCommit` hook event in Claude Code | **`PreToolUse`** hook matching **`Bash`** with `"if": "Bash(git commit*)"` |
| Auto-format TypeScript files right after Claude edits them | Remind Claude `"Always run prettier"` in chat | **`PostToolUse`** hook matching **`Edit\|Write`** running prettier/eslint |
| Ensure hooks apply to every engineer on the repo | Put hooks in `~/.claude/settings.json` | Put hooks in **committed project `.claude/settings.json`** |

### The Exam Shortcut
**"Before / Block / Never / Always before commit" = `PreToolUse` + exit code `2` (in committed project `settings.json`). "After / Format / Lint / Trim output" = `PostToolUse`.**

---

## Lesson 14: Plan Mode vs. Direct Execution & Headless CI/CD Flags
<!-- id: easy_14 | domain: d3 | badge: D3 · 20% -->

**Plain-English Summary:**
Claude Code has two working modes: **Direct Execution** (jump straight in and edit) and **Plan Mode** (explore read-only and design a plan before touching any files). And when you run Claude Code inside automated **CI/CD pipelines** (like GitHub Actions), there's no human at a keyboard — so you MUST pass **`-p`** (print/headless mode) and explicit tool permission flags so the job doesn't hang forever.
*Watch / Read:* [Claude Code Headless / CI Docs](https://code.claude.com/docs/en/headless) · [Claude Code Permissions Docs](https://code.claude.com/docs/en/permissions)

### 1. The Core Difference: Interactive Defaults vs. Intentional Modes & Safe CI
- **Plan Mode vs. Direct Execution:**
  - **Use Plan Mode when:** Changes touch **multiple coordinated files**, there are **multiple valid architectural approaches**, you're exploring an **unfamiliar codebase**, or doing a cross-cutting refactor (like migrating `utcnow()` across 5 modules).
  - **Use Direct Execution when:** It's a **single-file fix**, there's a **clear stack trace** pointing right at the bug, or it's a small typo/obvious edit.
- **Headless CI/CD Flags (Memorize All 4!):**
  - **`-p` / `--print`:** Non-interactive headless mode. **Without `-p`, CI hangs waiting for human input!**
  - **`--output-format json`** (and `--json-schema`):** Machine-readable JSON output for scripts/PR comments.
  - **`--tools "Read,Grep,Glob"`:** **Restricts** which built-in tools exist at all (least privilege — e.g., code reviewer cannot edit or run Bash).
  - **`--allowedTools`:** **Pre-approves** tools so they run *without* an interactive permission prompt! (And `--disallowedTools` denies specific tools.) A safe, automated CI job often needs **both** `--tools` (to limit scope) and `--allowedTools` (so it doesn't pause for approval).
  - **CI Re-Review Rule:** Pass prior findings in the prompt on a re-run so repeated PR runs report only new or still-open issues.
- **Improving a Result Step by Step:**
  - **Many edge cases:** write the tests first, then let Claude work until they pass. Each run shows exactly what fails.
  - **Words keep getting misread:** give 2 or 3 examples of input and expected output.
  - **Several problems:** put linked problems in one message, and send separate problems one at a time.

### 2. Real-World Analogy: Fixing a Leaky Faucet vs. Remodeling the House
- **Direct Execution:** Your sink pipe has one cracked washer you can already see (**clear stack trace, 1 file**). Grab a wrench and swap it in 5 minutes.
- **Plan Mode:** You want to move the kitchen sink to the other wall and redo plumbing across 3 rooms (**multi-file refactor, multiple designs**). You draw blueprints first before swinging a sledgehammer!
- **Headless `-p`:** Setting your coffee maker on a 6:00 AM timer (**CI/CD**). If the coffee maker pops up *"Press OK to confirm"* (`no -p` / no `--allowedTools`), you wake up to an empty pot!

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Rename a helper across 12 files with design trade-offs | Jump straight into editing files one by one | Start in **Plan Mode** (`Shift+Tab`) to inspect & align first |
| Fix a typo / clear 1-line stack trace bug | Spin up Plan Mode + 3 subagents | Use **Direct Execution** |
| Run Claude Code in GitHub Actions without hanging | Run `claude "Review this PR"` interactively | Pass **`-p`** (`--print`), **`--output-format json`**, **`--tools`**, and **`--allowedTools`** |
| Restrict CI reviewer to read-only AND prevent permission prompts | Pass only `--allowedTools "Read,Grep,Glob"` (other tools still exist!) or only `--tools` | Use **`--tools`** to restrict available tools AND **`--allowedTools`** to auto-approve them |

### The Exam Shortcut
**1 file + obvious fix = Direct. Multi-file + design choices = Plan Mode. Automated CI = `-p` always, `--tools` restricts what's available, `--allowedTools` skips approval prompts.**

---

## Lesson 15: Explicit Criteria, Few-Shot Limits, Chaining, Interview & Self-Correction
<!-- id: easy_15 | domain: d4 | badge: D4 · 20% -->

**Plain-English Summary:**
Vague instructions like *"be thorough"* or *"be conservative"* don't work on prompts — Claude guesses what "conservative" means and still floods you with false positives. Good prompt engineering uses **explicit, testable criteria**, **2–4 targeted few-shot examples** (including what *not* to flag), **prompt chaining** for complex multi-step jobs, the **interview pattern** when requirements are unclear, and a **separate self-correction pass**.
*Watch / Read:* [Anthropic Prompt Engineering Overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) · [Use Examples (Multishot)](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/multishot-prompting)

### 1. The Core Difference: Vague Wishes vs. Testable Engineering Prompts
- **Explicit Testable Criteria:** Replace `"Only report real bugs"` with `"Report ONLY high-severity security bugs (SQL injection, XSS, auth bypass) or logic bugs. Do NOT suggest style, naming, or formatting changes."` Test: *Can two engineers read the output and agree on whether a rule was followed?*
- **Few-Shot Examples (2–4 Targeted Examples):**
  - **What they DO well:** Teach classification reasoning, tricky edge cases, and **negative examples** (*"Do NOT flag this style issue"*).
  - **What they CANNOT do (Exam Trap!):** **Enforce ordering or compliance.** Showing 4 examples where Tool A runs before Tool B does *not* guarantee Tool A runs first — ordering requires programmatic hooks/gates!
- **Three High-Yield Prompt Patterns:**
  - **Prompt Chaining:** Split one giant messy prompt into focused stages (`extract → validate → enrich → format`). Easier to test and debug.
  - **The Interview Pattern:** When requirements live in a human's head, instruct Claude to *ask up to 5 clarifying questions first* before drafting the plan — instead of guessing wrong!
  - **Self-Correction Pass (Separate Follow-Up):** Asking Claude *"Review your JSON above against this checklist of criteria and fix unsupported fields"* in a **follow-up turn** catches real mistakes. Folding `"double-check your work"` into the initial prompt barely helps. (Note: for *open-ended code review*, use a fresh independent instance — Lesson 17!)

### 2. Real-World Analogy: Grading an Essay with a Rubric
Telling a teacher *"Grade strictly"* (**vague prompt**) produces random scores. Giving them a **numbered rubric** (*"-5 pts per missing citation; ignore font size"*) plus **3 sample graded essays including 1 paper that shouldn't lose points** (**2–4 few-shot examples with negative case**) produces consistent, accurate grading. And if a client asks you to build a website without telling you the budget or colors, you **interview them first** instead of building the whole site blindly!

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Stop a PR reviewer from leaving noisy style nitpicks | Add `"Be conservative and only flag important issues"` | Write **explicit report/skip criteria** + **2–4 examples including a negative "skip this" case** |
| Guarantee `verify_identity` ALWAYS runs before `lookup_order` | Add 5 few-shot examples showing the right call order | Use a **programmatic `PreToolUse` hook / gate** (few-shot cannot enforce compliance) |
| Generate a migration plan when repo lacks business constraints | Let Claude guess all constraints in one big prompt | Use the **Interview Pattern** (*"Ask up to 5 questions about constraints first"*) |
| Make a 4-step document pipeline more reliable | Cram extract + validate + enrich + format into 1 giant prompt | Use **Prompt Chaining** with focused stages and validation between steps |

### The Exam Shortcut
**Never pick `"be conservative / thorough / careful"` or `"add more few-shot examples to enforce tool order"`.** Criteria must be **specific and testable**, and compliance belongs in **code**.

---

## Lesson 16: Real-World Schemas & Validation-Retry Loops
<!-- id: easy_16 | domain: d4 | badge: D4 · 20% -->

**Plain-English Summary:**
Real-world documents are messy: sometimes a receipt has no PO number, or a handwritten date is unreadable. If your JSON schema forces a non-nullable required field for missing info, **retries will fail forever** because retrying cannot invent facts that aren't in the document! Design schemas with **nullable fields**, **`"unclear"`**, and **`"other"` + detail**, and reserve **validation-retry loops** strictly for *execution mistakes*.
*Watch / Read:* [Anthropic Structured Outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · `repos/claude-architect-labs/invoice-extractor/README.md`

### 1. The Core Difference: Rigid Ideal Schemas vs. Graceful "I Don't Know" Schemas
- **Three Rules of Real-World Schema Design:**
  1. **Nullable fields (`["string", "null"]`):** For data that legitimately might not exist in the document (e.g., `po_number` on a casual receipt).
  2. **`"unclear"` enum value:** When the document has conflicting or blurry info so Claude isn't forced to guess.
  3. **`"other"` + a `detail` string field:** So categories outside your fixed enum list don't crash validation or get forced into the wrong bucket.
- **Validation-Retry Loops (The 3 Required Inputs):**
  When semantic/Pydantic validation fails (e.g., date formatted as `"Dec 1"` instead of `"2026-12-01"`, or subtotal math slip), send a retry prompt containing **all 3**:
  1. The **original document**
  2. The **failed JSON output**
  3. The **exact validation errors** (instructing Claude to fix *only* those errors).
- **The Critical Boundary — Execution Errors vs. Information Gaps:**
  - **Execution error** (Claude misread a number or misformatted a date that *is* on the page): **Retry fixes it!**
  - **Information gap** (the PO number simply isn't on the document): **No number of retries or stronger models can fix it!** A nullable schema absorbs it, and missing critical fields route to human review.

### 2. Real-World Analogy: Filling Out a Doctor's Intake Form
If a hospital form marks *"Allergies (REQUIRED — must name a drug)"* with no `"None"` or `"Unknown"` checkbox, a healthy patient literally gets stuck at the front desk forever! Adding `"None / Unknown"` (**nullable / `"unclear"`**) lets the form succeed honestly. Now contrast that with a patient accidentally writing `1990` in the `Phone Number` box (**execution error**): handing the form back and circling *"Fix Phone Number"* (**3-part validation retry**) fixes it immediately.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| ~4% of invoices have no `po_number` and keep failing validation | Increase retries to 5, add examples, or upgrade to Opus | Make `po_number` **nullable** in the schema (it's an info gap, not an execution error) |
| Invoice category doesn't match the 4 enum options | Force Claude to pick the closest wrong category | Include **`"other"`** in the enum plus a **`category_detail`** string (and **`"unclear"`** for ambiguity) |
| Fix a malformed date or math slip during extraction | Re-send just the error message without the original document or failed JSON | Retry with **all 3**: original document + failed JSON + exact validation errors |
| Invoice line items sum to $660, printed total says $690 | Silently overwrite one number to match | Flag `conflict_detected: true` in the schema and route to **human review** |

### The Exam Shortcut
**Retries fix execution mistakes, NEVER missing information.** If the data isn't in the source document, the answer is always **nullable / `"unclear"` schema design** (or human routing), never more retries or a bigger model.

---

## Lesson 17: Batch API vs. Real-Time API & Independent Multi-Instance Review
<!-- id: easy_17 | domain: d4 | badge: D4 · 20% -->

**Plain-English Summary:**
Anthropic's **Message Batches API** cuts costs by **50%** for bulk background jobs — *but* has **no latency guarantee (up to 24 hours)** and **cannot run interactive tool loops**. Meanwhile, when you need Claude to review code or work it just generated, asking the *same* session to review itself is biased; you must spin up an **independent fresh instance** that never saw the generation reasoning.
*Watch / Read:* [Anthropic Message Batches Docs](https://platform.claude.com/docs/en/build-with-claude/batch-processing) · `repos/claude-architect-labs/pr-reviewer/README.md`

### 1. The Core Difference: Misusing Batch/Self-Review vs. Right Delivery & Unbiased Review
- **Batch API vs. Real-Time API:**
  - **Batch API:** **50% cheaper**, asynchronous processing **up to 24 hours**, **no SLA**, **no interactive tool-use loops** mid-request, matches results via **`custom_id`**. Best for: overnight transcript summaries, weekly audits, bulk document extraction where nobody is waiting.
  - **Real-Time API:** Standard price, **seconds** latency, supports streaming and multi-turn tool loops. Best for: chatbots, interactive IDEs, anything a user or blocking flow is waiting on.
- **Independent Multi-Instance Review:**
  - **Why self-review fails:** A model reviewing code it just wrote *in the same session* still holds its original reasoning in context and is biased toward confirming its own bugs! (Even telling it *"Be completely objective"* or passing the generator's reasoning to a new session re-introduces that bias.)
  - **Right architecture:** Launch a **fresh, independent session** that receives **only the artifact** (not the generation chat). For multi-file PRs, split **per-file passes** (local bugs like SQL injection) from a **cross-file integration pass** (bugs spanning two files, like a renamed import or unused currency parameter).

### 2. Real-World Analogy: Overnight Dry Cleaning & Blind Peer Review
- **Batch API vs. Real-Time:** Dropping off 50 shirts at a dry cleaner for **50% off, ready sometime within 24 hours** (**Batch API**). Great for weekly laundry; terrible if you have a job interview in 10 minutes (**user waiting = Real-Time**)!
- **Independent Review:** Asking a writer to proofread their own essay right after writing it — their brain reads what they *meant* to say and skips typos. Handing the clean essay (without their rough draft notes!) to a **fresh editor** catches bugs immediately.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Nightly job summarizing 40,000 logs before 8 AM stand-up | Real-time API with streaming (pays 2x for speed nobody uses) | **Batch API** (50% cheaper, `custom_id` per log, no user waiting) |
| Live customer chat or interactive tool-calling agent | Batch API to save 50% on cost | **Real-Time API** (Batch has no SLA up to 24h and cannot run tool loops) |
| Review code that a generator agent just wrote | Ask the generator in the same session, OR pass its full reasoning transcript to a reviewer | Fresh **independent instance** seeing *only* the code, with **per-file + cross-file** passes |
| Catch a renamed function across `orders.py` and `pricing.py` | Per-file isolated review passes only | Add a **cross-file integration pass** after per-file passes |

### The Exam Shortcut
**User waiting OR needs tool loop = Real-Time API. Overnight/bulk/no-one-waiting = Batch API (`50% off`, `custom_id`, `<=24h`).** And for code review: **fresh session + artifact only + per-file & cross-file passes.**

---

## Lesson 18: Lost-in-the-Middle, Scratchpads & Context Degradation Signals
<!-- id: easy_18 | domain: d5 | badge: D5 · 15% -->

**Plain-English Summary:**
Even with a huge context window, language models pay strong attention to the **beginning** and **end** of the prompt, and pay weak attention to the **middle** (**lost-in-the-middle**). Simply making the context window bigger does *not* fix this! In long sessions, context gets bloated with old tool output and Claude starts losing the thread — so you keep context lean with **position-aware prompts**, **trimming**, **scratchpad files (selective recall)**, and **subagent offloading**.
*Watch / Read:* [Anthropic Context Engineering Guide](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### 1. The Core Difference: Stuffing the Window vs. Lean, Position-Aware Context
- **5 Ways to Keep Context Lean:**
  1. **Position-aware input:** Put authoritative `CASE FACTS` and instructions at the **very top** (or end), never buried mid-context inside raw tool dumps.
  2. **Trim tool outputs:** Strip raw 50-field API responses down to just the 4 fields the next step needs (`PostToolUse` hook or code wrapper).
  3. **Prune ceremony:** Remove noisy `"Saved successfully"` chatter.
  4. **Scratchpad files with selective recall:** Save findings to `scratchpad.jsonl` outside the window, and read back **only matching entries** for the next step (dumping the whole scratchpad back into the prompt defeats the point!).
  5. **Subagent offloading:** Ten files to analyze = 10 focused subagent contexts returning crisp summaries, not one giant bloated context.
- **4 Context Degradation Signals (Recognize These on the Exam!):**
  1. Re-running tool calls whose results are *already* in history.
  2. Giving vague `"typical patterns in codebases like this"` answers instead of citing real files.
  3. Giving inconsistent/contradictory answers to the same question in one session.
  4. Citing information that was never provided.

### 2. Real-World Analogy: Desk Space vs. Filing Cabinet
Imagine trying to study with 500 loose papers piled across your desk (**bloated context**). You remember the first page on top and the last page you just read, while everything in the middle gets buried (**lost-in-the-middle**). Buying a *bigger desk* (**bigger context window**) doesn't help you read faster — you still lose papers in the middle! Instead, you pin a **1-page Case Summary** at the top of your desk (**key-fact block**), file detailed notes into a **labeled drawer** and pull out *only* the one folder you need (**scratchpad selective recall**), and throw away empty envelopes (**trimming**).

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Agent misses key policy numbers buried inside 40k tokens of logs | Increase the context window size or switch to Opus | Restructure with **key facts at the top** (position-aware) + **focused passes** |
| Agent re-runs searches it already ran and talks in generic patterns | Re-register the tools from scratch | Recognize **context degradation**: save key facts to a **scratchpad**, compact history, offload to subagents |
| Store findings across a 40-step investigation | Dump the entire `scratchpad.jsonl` into every prompt | Write findings to a scratchpad and do **selective read-back** by topic/step |
| API lookup returns 80 JSON fields, agent only needs `status` and `total` | Append all 80 fields raw to `messages` | **Trim** tool output to only required fields before returning to Claude |

### The Exam Shortcut
**"Increase context window" is ALWAYS a trap for attention/recall problems.** Put critical facts **first**, trim tool junk, use **selective** scratchpad recall, and offload multi-file reading to subagents.

---

## Lesson 19: Escalation Rules & Structured Handoffs
<!-- id: easy_19 | domain: d5 | badge: D5 · 15% -->

**Plain-English Summary:**
An autonomous support agent shouldn't bother humans with routine complex work — and it shouldn't guess on unclear rules either. The golden mental model here is: **Complexity is the agent's job; ambiguity is a human's job.** Crucially, **never** escalate just because a customer sounds angry or because Claude outputs a low self-assessed confidence number (LLM confidence scores are poorly calibrated!).
*Watch / Read:* `repos/claude-architect-labs/refund-desk/README.md` · `claude-certification-guide/cca-f/guide.md` (Ch. 8.1)

### 1. The Core Difference: Emotional/Confidence Guessing vs. Rule-Based Escalation
- **Escalate to a Human ONLY When:**
  1. The customer **explicitly asks** for a human.
  2. Policy is **ambiguous** or has a **gap** (e.g., VIP loyalty exception not defined in policy).
  3. The action is **irreversible / high-stakes** above threshold (e.g., refund > $500, destructive deletion).
  4. The agent makes **no progress** after repeated attempts (deterministic loop detection).
  5. **Sources conflict** in a way code cannot resolve.
- **Do NOT Escalate Merely Because:**
  - Customer sounds frustrated/angry (**sentiment alone is NOT a trigger** if policy is clear!).
  - Model self-reported confidence is low (**confidence scores are poorly calibrated** — famous exam trap!).
  - Task has many steps/items (complex ≠ ambiguous).
- **Structured Handoff:** Never hand a human a wall of raw chat. Send a structured JSON summary containing: `handoff_reason`, `conversation_summary`, `attempted` actions, `blocking_question`, and `urgency`.

### 2. Real-World Analogy: Experienced Store Cashier vs. Manager Call
A customer walks up with **6 items from 2 receipts**, yelling in ALL CAPS because they're frustrated — but every item was bought 5 days ago and is clearly covered by the 30-day return rule. A good cashier doesn't call the manager (**complex + angry, zero ambiguity**). Now a calm, polite customer brings a laptop bought 33 days ago and says *"My Platinum card should waive the 30-day limit"* — and there's no rule for Platinum waivers in the manual. **Now** the cashier calls the manager (**ambiguity**) and hands them a sticky note saying *"33-day $1,249 laptop, checked standard policy, need Platinum exception decision"* (**structured handoff**).

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Angry ALL-CAPS customer wants $40 refund inside 30-day window | Escalate immediately because sentiment is negative | Handle autonomously — **sentiment alone is not an escalation trigger** |
| Model outputs `confidence: 0.62` on a clear policy case | Escalate whenever model self-reported confidence < 0.8 | Do **not** use uncalibrated self-confidence; use deterministic policy & validation rules |
| Customer asks for an exception not covered in policy (or asks for human) | Tell Claude to guess an answer so resolution rate stays high | **Escalate** with a **structured handoff** (`reason`, `summary`, `attempted`, `blocking_question`) |
| Customer wants $1,249 refund (policy threshold is $500) | Let Claude decide whether $1,249 feels reasonable | Block with a **programmatic gate** at $500 and trigger structured human escalation |

### The Exam Shortcut
**Complexity = Agent's job. Ambiguity / Irreversibility / Explicit Request / No Progress = Human's job.** Immediately cross out any option that escalates based on **customer sentiment** or **Claude's self-reported confidence score**.

---

## Lesson 20: Crash Recovery, Coverage Annotations, Provenance & Stratified Sampling
<!-- id: easy_20 | domain: d5 | badge: D5 · 15% -->

**Plain-English Summary:**
Production systems must stay trustworthy even when things break at 3 AM or when one edge case silently fails behind a nice-looking average. Four final reliability patterns tie the whole exam together: **manifest crash recovery** (with **idempotent** tools and **circuit breakers**), **coverage annotations** (never confuse "clean" with "only scanned half"), **provenance** (cite every source and show conflicts), and **stratified sampling** (measure accuracy per document type & field, not just one global average).
*Watch / Read:* `repos/claude-architect-labs/invoice-extractor/README.md` · `repos/claude-architect-labs/research-crew/README.md`

### 1. The Core Difference: Fragile "Best-Effort" Averages vs. Auditable Reliability
- **Crash Recovery & Resilience:**
  - **Manifest file:** Long jobs save progress (`completed`, `pending`, `intermediate_results`, `timestamp`). On restart, load the manifest and resume from the checkpoint.
  - **Idempotency:** Tools safe to replay on retry/resume without creating duplicate refunds or duplicate tickets (e.g., via an idempotency key).
  - **Circuit breaker & graceful degradation:** After *N* consecutive failures of a tool, stop hammering it, switch to fallback/skip, and report narrowed scope instead of crashing the whole pipeline.
- **Coverage Annotations:** Always report `reviewed: [...]`, `skipped: [{item, reason}]`, and `coverage: "3 of 4 files"` — otherwise *"0 bugs found"* hides skipped files!
- **Provenance & Conflicting Sources:** Map every claim to its exact source (URL/doc/excerpt/date). If Report A (2025) says 62% and Report B (2026) says 81%, **surface BOTH with attribution and dates** — silently picking one is an exam anti-pattern!
- **Stratified Sampling vs. Aggregate Accuracy:** A **97% overall accuracy** can hide **0% accuracy** on a rare regional PO format (3% of traffic)! Sample **stratified by document type AND by field**, with quality thresholds per stratum.

### 2. Real-World Analogy: Inspecting Cars on an Assembly Line
- **Coverage Annotation:** If a safety inspector checks 3 of 4 wheels and skips the 4th because the jack broke, writing *"No brake issues found"* is dangerous. Writing *"3/4 wheels passed; Rear-Right skipped (jack broken)"* saves lives.
- **Stratified Sampling:** If 97% of your cars are Sedans (100% pass) and 3% are Electric Trucks (**0% pass — every single truck fails**), bragging about **"97% overall pass rate"** hides a total recall disaster! You must check scores **per vehicle type and per part** (**stratified sampling**).

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| 97% overall extraction accuracy, but regional POs always fail | Raise global target to 99% or take larger *random* samples | Use **stratified sampling** by **document type and field** with per-stratum thresholds |
| 2025 doc says 62% adoption, 2026 doc says 81% | Pick the newer number silently and omit the conflict | **Cite both values** with dates/provenance and **explicitly surface the conflict** |
| Audit skips 1 giant file due to size limit | Report `"No security issues found in repository"` | Include a **coverage annotation** listing reviewed files, skipped files + reason, and `3/4` count |
| 3-hour multi-repo pipeline crashes halfway through | Restart from repo #1 (re-creating duplicate Jira tickets) | Resume from a **checkpoint manifest** using **idempotent** tools + **circuit breaker** on failing APIs |

### The Exam Shortcut
**Never trust one global average (`97%`), never hide skipped items, never silently resolve conflicting sources, and never restart long jobs from scratch without idempotent checkpoints.**

---

## Lesson 21: New in the December Guide (Permission Rules, Limits, `REVIEW.md` & Sliding Windows)
<!-- id: easy_21 | domain: d3 | badge: New · D3 & D5 -->

**Plain-English Summary:**
Anthropic updated the exam guide to version 1.2 in December 2026. The five domains and their weights stayed the same, but a few topics were added: **permission rules**, **turn and spend limits**, **system prompt flags**, **`REVIEW.md`**, **sliding windows**, and the **context cost of tool definitions**. The guide now lists only multiple-choice questions, so expect one right answer each time.
*Watch / Read:* [Claude Code Permissions Docs](https://code.claude.com/docs/en/permissions) · [Claude Code CLI Reference](https://code.claude.com/docs/en/cli-reference)

### 1. The Core Difference: Guide, Forbid, or Always Run
- **`CLAUDE.md` guides:** Claude reads it and tries to follow it, but nothing enforces it. Use it for style and preferences.
- **Permission rules allow, ask or forbid:** They live in `settings.json` and Claude Code enforces them. Rules are checked in this order: **deny, then ask, then allow**. An allow rule can't undo a deny rule.
- **Hooks run your own code:** Use one when something must happen every time (format after each edit) or when the check needs logic (block refunds over $500).
- **Limits for `-p` runs:** `--max-turns` caps the number of agent turns. `--max-budget-usd` caps the spend. Both work only in non-interactive mode.
- **System prompt flags:** `--append-system-prompt` adds to Claude Code's default prompt. `--system-prompt` replaces all of it.
- **`REVIEW.md` is for code review only.** `CLAUDE.md` applies to every task, reviews included.
- **Sliding window:** Keep the latest turns and drop or summarize the older ones. Hold amounts, dates and IDs in a separate **case facts** block, or they get dropped too.
- **Tool definitions use up context:** Every connected tool's name, description and schema takes space before any work starts. Give each agent only the tools it needs.

### 2. Real-World Analogy: House Rules
A note on the fridge says *"please keep the kitchen tidy"* (**`CLAUDE.md`**). The medicine cabinet has a lock (**deny rule**). The dishwasher starts by itself every night at 10 (**hook**). A note, a lock and a timer do three different jobs, and the exam asks which one fits.

### 3. How This Looks in Practice

| What You Need | Weak Answer (Exam Trap) | Winning Answer (Exam Correct) |
|---|---|---|
| Claude must never read `.env` | Write `"Don't read .env"` in `CLAUDE.md` | A `deny` rule, `Read(.env)`, in the committed `.claude/settings.json` |
| Stop a nightly `claude -p` job at $5 | Set only `--max-turns` | `--max-budget-usd 5` |
| Keep Claude Code's normal behavior and add one rule in CI | `--system-prompt "..."`, which removes the default prompt | `--append-system-prompt "..."` |
| Skip generated files in reviews only | Put it in `CLAUDE.md`, which loads for every task | Put it in `REVIEW.md` at the repository root |
| Remember a refund amount in a long chat with a sliding window | Make the window bigger | Keep the amount in a case facts block sent every turn |

### The Exam Shortcut
**Prefer = `CLAUDE.md`. Never = deny rule. Always run, or needs logic = hook.** Turns = `--max-turns`, money = `--max-budget-usd`. Add = append, replace = `--system-prompt`.
