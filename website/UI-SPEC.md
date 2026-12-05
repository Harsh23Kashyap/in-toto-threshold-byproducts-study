# UI spec: threshold and the Table 1 attacks in in-toto

## Audience and job

A security researcher, or the professor, who knows in-toto or software supply chains and has two minutes. The job: see what the paper set out to do, see that our local chain reproduces its Section 5.1 ordering, then open one attack case at threshold 1 and threshold 2, read which exception in_toto_verify raised, and export that pair as a file a checker accepts.

## Direction

- Product: a study page that shows which Table 1 key-compromise attacks a step threshold of 2 catches in in-toto 3.1.0, and lets a reader inspect each case.
- Character: procedural, exact, a little dry.
- World: a shipping waybill and the inspection desk. Each step of the chain leaves a signed link, which reads naturally as a ticket stub pinned to the step; the verifier is the inspector who stamps the sheet.
- Moments: the chain drawing for the selected case (tag, build, package, inspection, with one or two link stubs on the build step) and the ten-cell detection chart.
- Signature: a rectangular rubber-stamp verdict in stamp-ink blue, either "rejected" with the exception class or "accepted". It appears on the drawing and on the evidence sheet, nowhere else.

## Type pairing

- Headings and labels: Rockwell (slab serif, like a printed form header), fallback "Roboto Slab", Georgia, serif. Weight 400 and 700 for h1 only at large size.
- Text: Georgia, fallback "Times New Roman", serif. 1.05rem body, line height 1.55.
- Hashes, file names, exception classes and figures: "Courier New", ui-monospace, monospace, tabular figures.

## Palette with contrast

Light: paper #f7f5ef, ink #1d1c24, muted ink #555160, rule #8c877a (lines, 3:1 or more for ui), stamp ink #0c007f. Dark: #16151c ground, #ecebf2 text, #b9b6c4 muted, rule #77737f, stamp ink lifted to #b3adff. Every pair and its kind is in palette.json and checked by prt contrast. Detected and undetected never rely on colour alone: detected cells are filled squares with the word "detected", undetected are hollow squares with the word "missed".

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48. Page measure 72rem with a 42rem reading column. Panels pad 24; the evidence sheet rows share one 8px gap.

## Layout archetype

Waybill split. First screen: question, paper result, our finding and control on the left; one saved case (row 4, byte payload, threshold 2) drawn as the chain with its stamp on the right, with one action (open it in the bench). Then the paper half beside our half under headings that name their own setting. Then the case bench: case list, arm switch, evidence sheet, compare panel, walk-through and export. Then one ten-cell chart. Then closed disclosures for methods and limits, evidence, sources and licenses.

## Signature visualisation

An inline SVG chain drawn from the selected case's record: four step boxes joined by a line, the build step carrying one link stub at threshold 1 and two at threshold 2 (honest and attacker), the attacker stub marked with a dashed border, and the stamp at the end. Text inside the SVG is real text; the SVG has a title and the same facts appear in the evidence sheet for screen readers.

## Control states

Buttons and radio labels at least 44px, a 3px currentColor focus ring, hover darkens the surface one step, pressed state shown by aria-pressed and a filled background. Disabled is not used. Loading uses aria-busy on the status line; failure shows a sentence and a Retry button.

## Motion

One walk-through: user-started, five steps at 900 ms, pausable, stops on hidden tabs, and under reduced motion the play button is hidden and all steps show at once. No other animation.

## Copy tone

Plain sentences, numbers with denominators, sentence-case labels, no exclamation marks, exception class names in monospace exactly as in_toto_verify raised them.

## References used

1. A paper shipping waybill with stamp boxes: decided the slab heading face, the ruled sheet and the stamp as the one accent object.
2. in-toto paper Figure 1 (the supply chain of tag, build, package and client inspection): decided the four-box chain and its order.
3. Unslop signs list by Damir Sokolovsky (CC BY 4.0): decided quiet chrome, one accent, no uppercase tracked labels, no glows.
4. WCAG 2.2 contrast and target-size rules: decided the 44px controls and the non-colour detected marks.
