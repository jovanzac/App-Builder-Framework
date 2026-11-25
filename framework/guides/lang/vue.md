# Vue, Nuxt, Svelte

**Vue do:** Composition API with `<script setup>`; typed props and emits; `computed` for derived; composables for shared logic; Pinia for shared state; `v-model` contracts explicit.

**Vue traps**
- Destructuring `reactive` or props loses reactivity (`toRefs`, or current compiler support); replacing a `reactive` object; `ref` without `.value` in script.
- `watch` used to derive; `watchEffect` with hidden dependencies; async watcher without clean-up for stale answers; deep watch on large data; side effects in `computed`.
- `v-for` without a stable key, or with `v-if` on the same node; `v-html` with outside text; prop mutation; composable called after `await`; listeners not removed on unmount; module-level state leaking between server requests.
**Nuxt:** `useFetch`/`useAsyncData` with keys, not raw fetch in setup; server routes validate and authorise; runtime config private part stays on the server; avoid hydration differences.

**Svelte:** runes for state, `$derived` over `$effect`; no state in modules on the server; `{@html}` only for trusted text; load functions validate and do not leak; form actions check who.

**Tests:** Vitest with Testing Library; stores on their own; Playwright for journeys.
**Check:** `vue-tsc --noEmit` or `svelte-check`, eslint, build.
