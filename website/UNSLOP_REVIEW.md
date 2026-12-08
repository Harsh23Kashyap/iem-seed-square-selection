# Unslop review

Checklist: Unslop signs list (references/signs.md), Damir Sokolovsky, CC BY 4.0, commit 620163e.

## Screenshots looked at (3 of 3 allowed)
- qa/screenshots/desktop-home.png, after the first passing QA run.
- qa/screenshots/tablet-text-200.png and qa/screenshots/phone-text-250.png, after the final run.

## Signs found and fixed
- Lead example was a non-discordant image (the rule picked the 78 square, so both arms tied). It said nothing about the comparison. The first screen now shows the first saved image where the pick differs from the fixed square and the IoU differs.
- Square labels for 78 and 92 sat on top of each other at the bottom-left corner of the plate. Labels moved to the top-right inside each square.
- A leftover "Saved results loaded" line sat above the title after loading. The status text is now cleared once data loads; the region stays for screen readers.
- Automatic hyphenation split "minus" across lines inside claim text. Claims now use manual hyphenation only.
- Kicker read "Independent study of IEM, CVPR", a cut-off phrase. Reworded.

## Signs checked and absent
- Surfaces and color: no gradients, glass, glow or tinted shadows; one accent used for the pick only, a second ink for the fixed arm, and outline style (solid against dashed) carries the difference without hue.
- Type: one serif for headings, one sans for text, a mono for figures; no all-caps eyebrow labels.
- Icons: none.
- Components: no badge pills, no stat-card wall, no icon grid; one table, one chart.
- Landing and hero: no centred hero, no call-to-action pair; the first screen is the question, the paper's result and one saved example.
- Motion: one user-started, five-step walk-through; hidden under reduced motion.

## Not verified
- The phone 250% screenshot is a single column about 32,000 pixels tall; at the size it opened, words could not be read by eye. QA's overflow and narrow-column checks passed on it, and the tablet 200% screenshot reads cleanly.
