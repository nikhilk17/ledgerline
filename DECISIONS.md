# DECISIONS.md

> Fill this in as you go, not at the end. Short bullets are fine. Aim for under one page;
> we value clear reasoning more than length. Leave nothing blank: write "n/a" or
> "didn't get to it" if that's the truth.

## 1. How I approached the codebase (first 10–15 min)

- What I read first and why:
- My map of the request flow for a webhook (2–5 lines):
- Risks I noticed before touching code:

## 2. TICKET-142: root cause

- **Root cause (one or two sentences):**
- **How I reproduced it** (test name / file):
- **Why the fix can't regress:**
- Alternatives I considered and rejected:

## 3. Other problems I found

| # | Problem | Where | Fixed? | Test |
| --- | --- | --- | --- | --- |
| 1 | | | yes / no / partly | |

## 4. Notification retries and dead letters: design

- Where delivery happens and why:
- How the webhook stays fast and correct when the notifier is down:
- Backoff schedule and where it's configured:
- What happens with two workers running at once:
- Trade-offs / what I'd change with more time:

## 5. Guardrails

- What CI runs, and why each step is there:
- The tests I'd point a new teammate (or another agent) to first:
- A change that **would** break something but my tests **would not** catch (be honest):

## 6. How I used AI agents

- Tool(s) and model(s):
- Rules / invariants I gave the agent (link to `CLAUDE.md` / `AGENTS.md`):
- One place the agent was wrong and how I caught it:
- Anything I wrote or rewrote by hand, and why:

## 7. If I had another day

-
