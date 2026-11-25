# Interface: use, access, speed

**States:** loading, empty, error with a way out, partial, offline, too much data, long names, no permission. Submitting twice does nothing twice. Input survives an error.

**Access**
- Real buttons, links, labels, headings in order, one h1, landmarks. ARIA only where HTML has nothing.
- All of it by keyboard, focus visible and in a sensible order; dialogs trap and return focus; Escape closes.
- Contrast 4.5:1 for text, 3:1 for large text and controls. Never colour alone. Targets 24 px at least, 44 on touch.
- Errors tied to their field and announced. Images have alternatives, or empty alt if decorative.
- Works at 200% zoom, 320 px wide, with reduced motion, in light and dark.

**Design:** one clear primary action per screen; type and spacing from a small scale; tokens, not loose values. Look at it at phone and desktop size with real content before calling it done. Avoid the default look: choose a direction and hold to it.

**Speed:** measure first. Largest content under 2.5 s, input response under 200 ms, layout shift under 0.1. Usual causes: oversized images, big bundles, requests in a chain, work on every render, long lists not windowed.

**State:** server data in one cache, URL for what should be shareable, local for the rest; derive rather than sync. Cancel or ignore stale responses. Clean up listeners and timers.

**Games and motion:** input answered within a frame or two; logic at a fixed step, apart from drawing; logic testable without a window; save files versioned and tolerant.
