# Unslop review

Checklist: the signs list from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Reviewed on the QA screenshots of the built site: desktop-home.png from QA run 1 (read in full), then phone-text-250.png from the final run.

## Direction

- Product: a study page showing which in-toto Table 1 attacks a build-step threshold of 2 catches in in-toto 3.1.0, with every case open for inspection.
- Character: procedural, exact, a little dry.
- World: a shipping waybill and the inspection desk.
- Moments: the chain drawing with link stubs, and the ten-cell detection chart.
- Signature: the rubber-stamp verdict naming the exception class.

## Signs checked (group by group)

- Surfaces and color: no gradients, glows, blobs or glass. One neutral paper ramp, one accent (stamp ink) on the stamp, the finding figures, pressed buttons and the threshold 2 chart marks. Nothing found.
- Type: headings at weight 400, sentence case, no tracked uppercase labels, no italic emphasis, tabular mono figures. Found: the bold mono "6 of 6" broke across lines on desktop. Fixed with nowrap.
- Icons: none used; detected and missed marks are plain squares with text. Nothing found.
- Spacing: 4px steps throughout. Found: automatic hyphenation split words in body text ("in-spection", "proto-col"), which reads as broken on a page full of code names. Fixed by turning hyphenation off for paragraphs.
- Copy: no greetings, exclamation marks, hype or trailing periods on buttons. Nothing found.
- Components: one chart in two series (threshold 1 in ink, threshold 2 in stamp ink), no pills or badges. Nothing found.
- Landing and hero: the first screen is an asymmetric split with one primary action. Found: the saved-case drawing sat in a narrow column, so its stamp and stub labels were small. Fixed by widening the figure column.
- Visuals: one visual, the chain drawn from the selected case's record. Found: at phone width and 250% text the drawing scaled its labels below a readable size (QA run 1 flagged "attacker link"). Fixed by giving the drawing a minimum width inside a named, scrollable region on narrow screens.
- Motion: only the user-started walk-through. Found: under reduced motion the play button stayed visible because a button display rule overrode the hidden attribute. Fixed with a global hidden rule.
- Right to left: not applicable (English only).
- Template look: the slab headings, ruled sheet and stamp come from the waybill direction, not a default theme.

## Enlarged-text screenshots

phone-text-250.png is 390 x 25353 px, too tall to read as one image at review scale, so its text was not read by eye. The final QA run checks both enlarged-text views in code: no horizontal overflow and no text squeezed into a narrow column at 200% (tablet) and 250% (phone), both passing. tablet-text-200.png was not opened (3-screenshot limit). A by-eye read of both is unrun: open qa/screenshots/tablet-text-200.png and phone-text-250.png in sections.

## Result

All 6 findings above fixed. QA then took two more runs: run 2 found two chain regions with the same name (axe landmark-unique) and a footer layout shift (CLS 0.21 mobile); both fixed, and run 3 passed 41 of 41 checks. Remaining judgement call: the stamp is rotated a few degrees as the one decorative touch, kept because it is the signature.
