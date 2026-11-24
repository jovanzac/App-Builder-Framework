---
name: app-status
description: Where things are and what to run next. Also answers how-do-I questions from the guide.
disable-model-invocation: true
---
# /app-status

## Inputs
- **Finds by itself:** everything.
- **Needed:** nothing.
- **Helpful:** a question, such as "how do I change hosting?"

## Steps
1. A question was asked: answer it from `GUIDE.md`, naming the command. Stop there.
2. No `project.json`: say this is a fresh copy and `/app-start` is next.
3. Otherwise run `python framework/fw stage`, `python framework/fw wave` and `python framework/fw progress --text`. Read nothing else unless one of them fails.
4. Report in under 12 lines: stage per milestone, done and left, lanes (stalled ones first), what waits for the user (questions, to-dos, verdicts, approvals), red gates.

## Ends with
The one command to run next, why, and whether to `/clear` first.
