# Unslop review

Source: the Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens reviewed as images: desktop home, tablet at 200% text, phone at 250% text (3 of 3 allowed). Mode: light slop, polish only, since the direction was set in UI-SPEC.md before the build.

## Signs found and fixed

- Type: table headers and the headline number rendered at bold weight; set to 500 so the page uses weights 400 and 500 only.
- Type: automatic hyphenation split words such as "sample" and "affiliated" on the desktop screen; hyphenation now applies only below 48rem, where 250% text needs it.
- Components: chart tick and axis labels stayed at a fixed SVG size, so at 200% text they read far smaller than the body; the chart now has a 36rem minimum width inside its scroll region, so its text grows with the page.
- Spacing: the label and value facts in the query panel squeezed values into a narrow column at 200% text ("156,272.4" broke onto two lines); the facts now stack label over value.

## Signs checked and not present

- No gradients, glows, blobs, glass cards or colored shadows; surfaces are one paper tone and one panel tone with hairlines.
- No uppercase tracked labels, no emoji, no icons, no badges, no exclamation marks, no hype words.
- One accent (street sign green) with one meaning: PASS and the exact share. ST is neutral grey.
- One chart with one series, muted grid, a single reference line at 1.
- Motion: one user-started, finite playback; no load or scroll animation.

## Left as is

- The three lead blocks sit side by side at equal width on desktop. They are text, not cards, and the middle one (our result) carries the accent rule, so the eye lands there first.

QA after the fixes: 41 of 41 checks passed (qa/qa-report.json); earlier reports are in qa/history/.
