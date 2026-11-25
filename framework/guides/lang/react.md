# React and Next.js

**Do:** components small and pure; state as low as it can live, derived during render; server state in one query cache; URL for shareable state; reducers for linked state; composition over prop drilling; error boundary and Suspense around async parts.

**Traps**
- Hook called conditionally or in a loop; missing or lying dependencies; effect used to derive state or react to an event; effect without clean-up; fetch in an effect without ignoring stale answers.
- Mutating state; index as key in a changing list; stale closure in a callback; setting state from props without reset by `key`; object or array made anew as a dependency.
- Memo everywhere, or missing around truly costly work; context with a changing object re-rendering all; long lists not windowed; layout read and write interleaved.
- `dangerouslySetInnerHTML`; `href` from outside (`javascript:`); tokens in localStorage; secrets behind `NEXT_PUBLIC_`, `VITE_`; markdown rendered raw.
- Hydration differences: date, random, locale, window during render.
- Forms: uncontrolled to controlled switch; double submit; lost input on error; label missing; focus not moved to the error.

**Next.js:** server components by default, `"use client"` at leaves; nothing secret passed as props to the client; every server action and route handler checks who and validates input; know what is cached and revalidate on write; `redirect` outside try; params are async in current versions (check); images and fonts through the framework; no waterfall: fetch in parallel, stream slow parts.

**Tests:** Testing Library by role and label, `userEvent`, what the user sees; hooks through components; axe for access; Playwright for journeys.
**Check:** eslint with `react-hooks` and `jsx-a11y`, `tsc`, build, bundle size, Lighthouse on key pages.
