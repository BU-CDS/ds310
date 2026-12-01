# Napkin Runbook

## Curation Rules
- Re-prioritize on every read.
- Keep recurring, high-value notes only.
- Max 10 items per category.
- Each item includes date + "Do instead".

## Execution & Validation (Highest Priority)
1. **[2026-10-06] Headless Chrome `--virtual-time-budget` misreports in-flight animations**
   Do instead: drive headless Chrome in real time over CDP (`--remote-debugging-port`, Node's built-in `WebSocket`/`fetch`; no Playwright or Python `websockets` on this machine) and use `Page.captureScreenshot` / `Runtime.evaluate`.
2. **[2026-10-06] Exact animation frames need a seek, not a wait**
   Do instead: in the rendered deck the player holds every animation paused, so set `currentTime` on `svg.getAnimations({subtree:true})` and screenshot; test clicks with CDP `Input.dispatchMouseEvent` at the button's bounding-box centre; check `?print-pdf` shows no button and 0 animations.
3. **[2026-10-06] Check a slide fits after adding content (`scrollable: true` hides overflow behind a scrollbar)**
   Do instead: after rendering, compare `Reveal.getCurrentSlide().scrollHeight` with `clientHeight` (deck is 1280x960). [2026-11-30] That check passed on an L22 slide whose last bullet was cut off at the bottom, so also look at a screenshot of the slide.

4. **[2026-10-06] Fragment colours fade over 0.2 s, so computed colours read right after `Reveal.nextFragment()` are mid-transition**
   Do instead: wait about 450 ms per step before reading `getComputedStyle`.
5. **[2026-10-06] The session scratchpad can be withdrawn mid-session**
   Do instead: pipe test scripts to `node --input-type=module -` and keep any Chrome profile or screenshots in a throwaway dir under gitignored `quarto/_site/`, deleted afterwards.

## Shell & Command Reliability
1. **[2026-10-06] Headless Chrome CLI screenshots write the file but never exit**
   Do instead: launch with a unique `--user-data-dir` under the scratchpad, poll for the output, then `pkill -f` on that profile path (never a bare `pkill Chrome`; the user's own Chrome is running).
2. **[2026-10-06] Render one deck, not the site**
   Do instead: `quarto render L11-Txns2.qmd` from `quarto/` (output in gitignored `_site/`); open `_site/<deck>.html#/N` for slide N (title slide is 0).

## Domain Behavior Guardrails
1. **[2026-10-06] Slide animations are inline SVG + Web Animations API, kept out of the .qmd**
   Do instead: put the fragment in `quarto/_includes/<deck>-<name>.html` (a `{=html}` fence; svg markup = final frame; build a `timeline` and end with `animPlayer(svg, timeline)`), and in the deck include `_includes/anim-player.html` then the fragment. Never copy playback/button code into a fragment. Models: `L11-concurrent-txns.html`, `L10-overlap.html`.
2. **[2026-10-06] Time runs top-to-bottom with T1 | T2 columns in every schedule figure in the decks**
   Do instead: lay animations out the same way (not as left-to-right Gantt bars); T1 blue, T2 orange come from `anim-player.html`.
3. **[2026-10-06] Reveal content that grows with a sweeping clock using one white cover rect (`scaleY` 1 to 0, origin bottom)**
   Do instead: draw blocks and their text under the cover and let the sweep uncover them; text faded in ahead of the sweep collides with the "now" line.
4. **[2026-10-06] Step-synced text highlights use reveal's `highlight-current-blue` fragments (`#0000ff` in `custom.scss`, matching the graphs' new-arrow blue; user rejected green)**
   Do instead: give the span the same `fragment-index` as the step it belongs to; if a term belongs to several steps, nest one such span per step. Generate the nesting from the pair lines with a script rather than by hand.
5. **[2026-10-06] A lone SVG image on a slide renders at zero height (Quarto auto-stretch + no intrinsic size)**
   Do instead: put `width`/`height` on the `<svg>` root as well as `viewBox`, and add `.nostretch` to the image so its `width="NN%"` applies. Static diagrams go in `images/<deck>/` as hand-written SVG; reuse the T1 blue / T2 orange palette.
6. **[2026-10-06] A diagram that changes with a slide's fragment steps is one inline SVG whose `<g>` states are reveal fragments (model: `_includes/L11-lock-steps.html`)**
   Do instead: set `data-fragment-index` to the step; `fade-out` = shown until that step, `fade-in-then-out` = only during it, plain `fragment` = from it on. Add `.print-pdf ... { display: none }` for the non-final states, since print shows all fragments at once.
7. **[2026-10-06] Layout traps in these decks: a short bullet list placed before `.columns` sits beside the first column and pushes the second below the slide (lists are inline-block); Quarto inlines `.reveal .slide ul { margin-bottom: .5em }` in every deck**
   Do instead: put lead-in bullets inside a column; give `custom.scss` list rules a `.reveal .slide ...` prefix so they win (e.g. `.tight`); after any layout edit scan every slide for `scrollHeight > clientHeight`.
8. **[2026-10-06] SVG pitfalls hit here: `#id .cls` rules do not reach inside `<use>` in Chrome (shapes go black); markers ignore stroke-dash "draw-on"; `baseline-shift` is missing in Firefox**
   Do instead: style reused `<defs>` shapes with attributes + `currentColor`; draw arrowheads as separate paths; do subscripts with `<tspan dy>`.
9. **[2026-10-06] Playback traps are already solved in `anim-player.html` (neighbouring slides stay rendered; `play()` on a finished animation rewinds it; a focusable `<button>` steals reveal's keys)**
   Do instead: reuse the player; if it must change, keep: rewind via `MutationObserver` on the section's `present` class, pause only `running` / play only `paused`, button as an SVG group.
10. **[2026-10-06] Deck colour conventions**
   Do instead: reuse `custom.scss` hues (`set-b` blue `#3a5fcd`, `set-e` orange `#cc6600`, heading `#7c1717`); in the decks plain red/blue mark emphasis, so avoid them for identity coding.

## User Directives
1. **[2026-10-06] The user's "slide N" is the number shown in the rendered deck, and they edit the decks between requests**
   Do instead: re-count the `## ` headings in the current `.qmd` (title slide = 1) before acting on a slide number; never rely on an earlier count.
2. **[2026-10-06] Slide animations must not autoplay (asked for the L11 opener; assumed to hold for others)**
   Do instead: rest on the opening frame and give a Start / Pause button that is the only way to run it.
3. **[2026-10-06] Do not commit or push unless asked; changes reach `main` via PR**
   Do instead: leave edits in the working tree and report what changed.
