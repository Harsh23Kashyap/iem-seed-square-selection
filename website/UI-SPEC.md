# UI spec: three seed squares

## Audience and job
A computer vision researcher, or a reader from the lab, who wants in about two minutes: what IEM set out to do, how close our fresh reimplementation came on Flowers, what happened when we tested the paper's three-square selection against the released code's single 78 square, and one image they can pick apart themselves.

## Research object the design comes from
IEM starts every mask from a centred square and grows it until the foreground is as hard as possible to inpaint from the background. The paper tries three squares (sides 44, 78 and 92 on the 128 frame) and keeps the run with the highest inpainting error. The visual direction is a cutting mat: a square frame with a faint grid, three nested seed outlines drawn to scale, and thin ink labels beside each. Nothing else on the page is decorative.

## Type pairing
Big Caslon headings (system serif fallback: Charter, Georgia), Avenir Next text (fallback: system UI sans), Menlo figures with tabular numbers. Serif headings give the mount-card tone; the sans keeps long methods text readable at 250%.

## Palette and contrast
- Paper #fbf8f3, ink #1d1a1a (16.3:1), muted ink #5a5254 (7.2:1), rule #8a8084 (ui, 3.6:1).
- Accent "madder" #4c000f: the selection rule's pick, headings rule, focus ring (15.1:1 on paper).
- Second mark "slate" #2f5d7c for the fixed 78 square (6.7:1), so the two arms never rely on one hue: the pick is a solid outline, the fixed square a dashed one.
- Dark scheme: paper #191517, ink #efe8ea, muted #b9adb2, accent #f0a0b4, slate #9cc3df. Every pair is in palette.json and checked by prt contrast.

## Spacing
8px base; section gaps 48px; measure capped at 68ch; cards use .stack-grid so they stack at 200% and 250% text.

## Layout archetype
Cutting-mat split: on the first screen, the question and the paper's Flowers result on the left; on the right, one real saved image's three seed squares with their inpainting error and IoU, the rule's pick ringed. Below it, one measured chart, then the application, then disclosures.

## Signature visualisation
Seed-square plate: an SVG 128 by 128 frame with the 44, 78 and 92 squares to scale. Each outline carries its saved error and IoU. Solid madder outline is the square the error rule picked; dashed slate is the fixed 78; a small filled tab marks the IoU-best square (the label-using oracle).

## Measured chart
One dot strip of mean IoU over the 360 cohort images for seven arms (each square alone, fixed 78, selection, random pick, oracle best of three), every value from claims C3 and C4.

## Control states
Buttons and selects at least 44px, visible 3px focus ring in the accent, pressed state for the case filter buttons via aria-pressed, disabled export only while no case is selected (never in practice, since a case is preselected).

## Motion
One user-started walk through five saved cases (Play, Pause), finite at 5 steps, paused on a hidden tab, replaced by a static list under reduced motion.

## Copy tone
Plain and specific, denominators on every count, no hype. The first screen leads with the question and the paper's result; our differing result sits in the study section and is framed as a setup difference.

## References and the decision each informed
1. IEM paper, Figure 1 and Section 3 (arXiv 2012.07287v3): the seed squares and the error criterion became the signature plate.
2. The released code's default single 78 square (github.com/lolemacs/iem-code, read only): the fixed arm is dashed slate, the comparison every case shows.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no gradient hero, no icon grid, no badge pills, no centred stat wall; one chart.
4. Oxford 102 Flowers page (robots.ox.ac.uk): the data states no license, so the site shows no flower photographs, only saved per-image numbers.
