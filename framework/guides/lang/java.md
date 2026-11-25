# Java and Spring

**Do:** records and sealed types; constructor injection; immutability; `Optional` as a return only; streams when clearer; virtual threads where current; `java.time`; validation annotations at the edge; DTOs out, never entities.

**Traps**
- Empty or broad catch; swallowed `InterruptedException` (restore the flag); resource not in try-with-resources; `Optional.get`; `==` on boxed or strings; `equals` without `hashCode`; mutable key; `double` for money; `SimpleDateFormat` shared.
- `HashMap` shared between threads; check-then-act on concurrent maps (`computeIfAbsent`); unbounded executor; `parallelStream` with blocking; `ThreadLocal` leak.
- Spring: `@Transactional` on private or self-called methods, on the controller, or around remote calls; rollback only on unchecked exceptions by default; field injection; logic in controllers; open-in-view; secrets in properties; CSRF switched off without a reason; `permitAll` by pattern mistake; actuator exposed.
- JPA: N+1 (fetch join, entity graph), `EAGER`, unbounded `findAll`, `equals` on entities, cascade `ALL` by habit, missing `@Version`, bulk update past the persistence context, migration by `ddl-auto`.
- Injection by string query; `ProcessBuilder` with a shell; path traversal; `ObjectInputStream`; XML external entities; logging outside text with lookups.

**Tests:** JUnit 5, parameterised; slices (`@WebMvcTest`, `@DataJpaTest`); Testcontainers for the real database; no sleep (Awaitility); ArchUnit for boundaries.
**Check:** formatter, Error Prone or SpotBugs, `test`, dependency check.
