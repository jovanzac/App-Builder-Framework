# PHP and Laravel

**Do:** `declare(strict_types=1)`; typed properties, enums, readonly; constructor injection; DTOs; PSR-12; Composer lock committed; errors as exceptions.

**Traps**
- `==` juggling; `empty()` on "0"; `in_array` without strict; undefined index silenced by `@`; mutable dates (use immutable); floats for money.
- SQL by concatenation; unescaped output (`{!! !!}`); `unserialize`, `eval`, `include` with outside input; upload type trusted, stored in the web root; `md5` for passwords (use `password_hash`); `rand` for tokens; open redirect; session not regenerated at sign-in.
- Laravel: N+1 (`with`, prevent lazy loading in development); mass assignment (`$fillable`, validated data only); missing policy or scoped query; validation in controllers (use form requests); logic in models or controllers (use actions, services); `env()` outside config; unbounded `all()`; jobs not idempotent or too big; events hiding flow; transaction missing around multi-step writes, dispatch before commit; debug on in production.
- Queue, cache and session drivers wrong for several servers; time-outs missing on HTTP calls.

**Tests:** Pest or PHPUnit; feature tests through HTTP with a real database; factories; fakes for mail, queue, HTTP; assert authorisation both ways.
**Check:** Pint, PHPStan or Psalm at a high level, tests, `composer audit`.
