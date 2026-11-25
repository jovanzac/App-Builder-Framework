# Ruby and Rails

**Do:** small objects; keyword arguments; frozen literals; guard clauses; `fetch` over `[]` where missing is an error; service or form objects for multi-step work; strong parameters; scopes through the owner (`current_user.notes.find`).

**Traps**
- `rescue => e` without action, `rescue Exception`; `nil` chains hidden by `&.`; monkey patches; `send` and `constantize` with outside input; mutable default hash; `method_missing` without `respond_to_missing?`.
- Rails: N+1 (`includes`, strict loading); `find` unscoped; `permit!`; callbacks with side effects (use `after_commit`, or explicit code); `update_column` past validations; uniqueness only in the model (add an index); race on check-then-create (`create_or_find_by`, locks); unbounded `all.each` (`find_each`); time without zone; `html_safe`, `raw`; `where` with strings; redirect to params; CSRF skipped; secrets outside credentials; default scopes.
- Migrations: lock large tables (concurrent index, split steps), model classes used inside, data and schema together.
- Jobs: not idempotent, objects as arguments, no limit on retries.

**Tests:** RSpec or Minitest; request tests for behaviour and access; factories small; system tests for journeys; time travel helpers; no order dependence.
**Check:** RuboCop, Brakeman, tests, `bundle audit`.
