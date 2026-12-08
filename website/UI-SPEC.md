# UI spec: PASS and query width

## Audience and job

A database researcher who knows approximate query processing, reading for five minutes. The page has one job: show where PASS beats stratified sampling (ST) on NYC taxi SUM queries and where it does not, then let the reader open one saved query and check it.

## Visual direction from the research object

The object is one month of taxi trips laid end to end by pickup time, 7,696,617 rows, cut into 64 pieces. Every query is a bracket over that line. PASS answers the fully covered pieces from exact totals and samples only the two ragged ends; ST samples everything inside the bracket. The page draws that line once, as the signature: a strip of 64 equal-depth strata with the query bracket on top and, under it, a split bar showing how much of the true answer came from exact totals and how much had to be estimated.

- Character: exact, unhurried, street-level.
- World: the trip record and the city street grid. The accent is the dark green of a New York street name sign, used for PASS and for the exact share, nowhere else.
- Moment: the strip and split bar inside the application. Everything around it stays neutral.

## Type pairing

Headings in a serif text stack (Charter, Iowan Old Style, Georgia), weight 500, sentence case. Body in the system sans stack at 17px with line height 1.6. Figures use `font-variant-numeric: tabular-nums` in the body face; no mono labels.

## Palette with contrast

Declared in `palette.json` and checked by `prt contrast`.

- Light: paper `#fbfaf7`, ink `#1f2421`, muted ink `#4f5652`, accent `#476e20`, hairline `#d9dbd5`, ST series `#5f6762`.
- Dark: ground `#151816`, ink `#e6e8e4`, muted `#a9b0aa`, accent `#9cc46a`, ST series `#a9b0aa`.
- Text pairs at 4.5:1 or above; chart lines and control borders at 3:1 or above.

## Spacing

4px grid: 8, 16, 24, 32, 48. Page column max 44rem for prose, 60rem for the application and chart. Section gap 48, inside a section 16.

## Layout archetype

A single reading column, report style, with one wider instrument panel (the application) set inside it. First screen: question, the paper's claim, our finding with its denominator, the control result, one saved example and one link to open it. Everything else sits in disclosures below.

## Signature visualisation

The 64-stratum strip: 64 cells across the month's trips, the query bracket drawn over the cells it touches, and a two-part bar under it (exact total in accent, sampled part in a hatched neutral). The one measured chart is the ST to PASS error ratio for the three query widths with 95% intervals, plotted against the median exact share, log scale, one reference line at 1.

## Control states

Buttons and selects at 44px minimum height, 1px hairline border, 3px focus outline in ink. Hover darkens the surface one step. Disabled play button shows at 50% and is skipped by reduced motion (the button is hidden and all three synopses show at once).

## Motion

One user-started playback that steps through the 3 synopsis seeds for the chosen query, 1.2 s a step, stops after the last, pauses on a hidden tab. No load animation, no scroll effects.

## Copy tone

Plain sentences, numbers with denominators, settings named in each heading. No exclamation marks, no hype. Our result is framed as a difference in setting (query width), not as a correction of the paper.

## References used

- PASS paper, arXiv 2103.15994v1, the partition tree figure: decided the strip of leaves as the signature and the exact versus sampled split.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): headings at 500, sentence case, one accent used for one meaning, hairlines instead of shadows.
- New York street name signs: decided the dark green accent and the warm paper ground.
- Dot and interval plots in statistical reporting: decided points with interval whiskers on a log ratio axis instead of bars.
