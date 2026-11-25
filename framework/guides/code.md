# Code: simple, honest, hard to misuse

**Simple**
- The least code that meets the criteria and reads plainly. No layer, option or generality without a second user today.
- Early returns over nesting; names that say what, not how; one level of detail per function. Long is fine when it is flat and linear.
- Duplication of three lines beats the wrong abstraction; duplication of a rule does not.
- Remove what you made unnecessary: dead code, unused parameters, commented-out code, debug output.

**Types and data**
- Make wrong states impossible to build: a sum type over flags, a parsed value over a raw string, required over optional, a constructor that checks.
- Parse at the edge into a type, then trust it. Units and ids get their own names or types.
- Immutable by default; one owner for anything that changes. No hidden globals; clock, random and environment are passed in.

**Functions and modules:** do one thing, at one place; side effects at the edge; public surface small. Return the same shape always. Boolean parameters usually want two functions.

**Comments** say why, constraints and traps, never what the line says. A comment that is no longer true is a bug.

**Fit in:** copy the project's own way (layout, naming, errors, tests) even if you would choose another. Read two neighbours before adding a file. A better way is a proposal, not a surprise.

**Dependencies:** each is a liability. See `research.md`.
