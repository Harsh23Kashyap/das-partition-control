# Unslop review

Method: the sign list in Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e, skills/unslop/references/signs.md), applied to the built site on 2026-12-02. Credit and license are in THIRD_PARTY_NOTICES.md.

## Direction

- Product: a study page that shows how a learned rotation (DAS) and the best plain split of the neurons each carry the two equality variables in the same 16-unit network.
- Character: exact, mechanical, a little warm.
- World: an audio patch bay: numbered jacks, a ruled designation strip, cord colours.
- Moments: the designation strip on the first screen and in the bench, and the nine-network d chart.
- Signature: the designation strip with its ultramarine cord gauge for the DAS concentration.

## Screens looked at

Three looks, as images:

1. desktop-home.png from the first QA run (1440 wide, full page).
2. tablet-text-200.png from the second QA run (768 wide, 200% text, full page, viewed scaled down).
3. A crop of tablet-text-200.png from the third QA run, rows 6,300 to 9,300 (the bench at 200% text), viewed at full size and then deleted.

## Signs found and fixed

- Layout, equal cards side by side: the first bench had two identical evidence sheets side by side, each with the same strip, gauge and 11-row list. Replaced by two strips side by side over one comparison table (network A and network B as columns) in a named scroll region.
- Layout, big empty area: the paper half and our half were stacked in one narrow column with the right half of the page empty, because the halves had no grid rule. They now face each other as two columns and stack when text grows.
- Layout, a chart scaled past its type: the d chart stretched to the full 1,376px content width, so its labels grew to about twice the body size. Capped at 760px.
- Spacing, empty space inside a card: the saved-example card had a 30rem minimum height for the loading state, leaving a gap under the content. Lowered to 26rem.
- Type, heavy weights: headings, the legend, table heads and the action link were at weight 600. All type now uses 400 and 500.
- Spacing, off-grid value: summary padding was 10px. Now 12px.
- Color, accent spread: the checked network jack used the accent edge as well as the accent radio dot, the DAS gauge and the selected chart mark. The jack edge is now ink, so the accent marks DAS and the selected network only.
- Type, broken words: table values hyphenated "rota-tion" in the mono column. Hyphenation is off in table cells.

## Signs checked and not present

No gradients, glows, blobs or glass surfaces; the only patterned fill is the hatch that marks V2 cells. No gradient text, uppercase tracked labels, italic emphasis or negative tracking. No emoji or icons. No pills or badges. One primary action on the first screen. No motion on load; the step-through is user-started, finite and hidden under reduced motion. The chart has one highlight colour, muted guides and mono labels. Copy has no exclamation marks, hype words or trailing periods on buttons.

## Kept on purpose

- Two strips side by side in the bench: they are the comparison itself, the same layout so that the two partitions can be read cell by cell.
- The solid black V1 cells: they are the strip's pencilled marks and the densest element on the screen by design.

## Enlarged text

The 200% tablet capture is 12,851px tall and was read in two looks (scaled whole, and the bench at full size): text wraps, the 16 cells wrap to 12 plus 4, the jack grid stays 3 by 3 and the table fits without scrolling. The 250% phone page is 28,879px tall. Chromium's full-page capture repeats the top of the page after 16,384px, so phone-text-250.png shows the page correctly only down to that row; below it the file repeats the first screen. The DOM checks for that page (no horizontal overflow, no text squeezed into a narrow column) ran on the whole page and passed. A tiled visual check of the phone page below 16,384px was not done.

## QA runs

- Run 1: 37 passed, 3 failed (text squeezed at 200% and 250%, reduced-motion path still showing the play button). Fixed with px page edges and card padding, a smaller phone h1, a one-column label list at narrow widths and a `[hidden]` rule.
- Run 2: 40 of 40 passed.
- Run 3, after the bench was rebuilt around one comparison table and the halves were shortened: 40 of 40 passed.
- Run 4, after the fixes above: 40 of 40 passed; Lighthouse localhost lab, mobile and desktop: performance 100, accessibility 100, CLS 0.

Earlier reports are in qa/history.
