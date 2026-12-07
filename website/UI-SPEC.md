# UI spec: DAS against the best neuron partition

Written before any markup. The research object is a 16-unit hidden layer that two methods try to split into the two equality variables of the hierarchical equality task. The page is designed around that layer.

## Audience and job

Readers are interpretability researchers, the paper's authors among them, who know interchange interventions and want three things in a few minutes: what the paper showed, how close our reimplementation came, and whether DAS still leads when the neuron baseline is the best of all 8 plus 8 splits instead of a heuristic. The job of the page is to let them check one network at a time against the stored evidence and take away a file they can verify.

## Direction

- Product: a study page that shows how a learned rotation (DAS) and the best plain split of the neurons each carry the two equality variables in the same small network.
- Character: exact, mechanical, a little warm.
- World: an audio patch bay. A panel of 16 numbered jacks, a ruled paper designation strip where an engineer pencils which channel goes where, and two cord colours.
- Moments: the designation strip for one saved network on the first screen, and the nine-network chart of d in the bench.
- Signature: the designation strip. Sixteen numbered cells, one per hidden unit; the partition's V1 units are pencilled solid, its V2 units hatched; under it a thin cord gauge in ultramarine shows how much of the DAS subspace sits on its best 8 units. The results store which share and how many of those units fall in the partition's V1, not which units they are, so the strip marks DAS by a gauge and a count, never by unit. It appears on the first screen and twice in the bench, once per compared network.

## Type pairing

System stacks only, no font downloads.

- Headings and panel legends: Avenir Next Condensed, weight 500 only, sentence case (fallback Arial Narrow, sans-serif). It reads like engraved panel text without going to heavy weights.
- Text: Palatino (fallback Palatino Linotype, Book Antiqua, serif), 1rem, line height 1.55.
- Figures, unit numbers and evidence paths: SF Mono (fallback Menlo, ui-monospace, monospace) with tabular figures.

Scale: 0.875, 1, 1.0625, 1.25, 1.625 and 2.25rem.

## Palette with contrast

One neutral ramp tinted toward brushed aluminium, one accent. Ratios come from `python3 -m prt contrast website/palette.json`.

- Light: panel #f2f1ed, strip #fbfaf6, ink #1c1d20, muted ink #4d5057, control edge #6b6e75, accent (ultramarine cord) #3f0bda.
- Dark: panel #15161a, strip #1e2025, ink #ecebe6, muted ink #b3b1aa, control edge #8d9099, accent #a898ff.
- The accent marks DAS and the selected network only. The partition is drawn in ink. Hairlines that carry no meaning sit at low contrast and are not declared.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48 and 64px. Space inside a group is smaller than space between groups. Page edge 24px on phones, 32px from tablets up; strip and card padding 20px.

## Layout archetype

Patch panel split. First screen: the question, what the paper showed, our finding with its denominator and the control result on the left; one saved network's designation strip with its two test IIAs on the right; one action, "Open the network bench". Below it the paper half and our half face each other as two columns under headings that each name their own setting; each half shows its main claims, and the per-network, precision, mechanism, baseline-gap and check claims sit in the closed disclosures under their own setting-named headings, so the page stays short at 200% and 250% text. Then the network bench: a 3 by 3 jack grid for the network, a compare picker, the two networks' strips side by side and one comparison table in a named scroll region, then the one measured chart, step-through and export. Then closed disclosures for application, extension, reproduction, methods and limits, evidence, and sources and licenses. Every two-column row stacks into one column when text grows (base.css `.stack-grid`, `.pair-list` and `.scroll-region`).

## Signature visualisation

The designation strip, drawn from the stored partition (`partition_v1`, `partition_v2`), the DAS concentration (`concentration_v1`) and the DAS overlap (`das_top_v1_overlap_with_partition_v1`) of each network. The one measured chart is a horizontal strip of the nine per-network d values on one axis, with the 0 line, the 0.02 margin, and the 90% interval around the mean drawn as a band; the selected network's mark is the only accent mark. Labels on the chart use numbers from claims.json only (0, 0.02, 0.043, 0.079, 0.116) plus the network numbers 1 to 9.

## Control states

- Network list: nine radio buttons in a 3 by 3 jack grid labelled 1 to 9 under the legend "Network"; default, hover (strip surface), focus (3px accent outline), checked (ink edge, strip surface and the accent radio dot), all at least 44px tall. Arrow keys move through the group.
- Compare picker: a native select with the same edge and focus ring.
- Step-through: Play, Pause, Reset buttons with a text state line ("stopped", "playing", "paused", "done"). Hidden under reduced motion.
- Export: one button; after a download the status line names the file.
- Loading: a status line with `aria-busy`; error: a plain sentence and a Retry button.

## Motion

None on load. The step-through is user-started, moves through the 9 networks once at 1.2 s a step, pauses on a hidden tab, and is replaced by the static list under reduced motion. Hover changes colour only.

## Copy tone

Plain and specific. Every claim sentence is the claims.json text, word for word, written into the page at build time with its id and label, under a heading that names its setting. Every other number in the page text is a display value of a claim (the Table 1 line uses C11's values) or a structural number in claims-allow.txt. The bench shows the per-network rows that C3, C7 and C19 cite as evidence, projected from the validated results. Labels in sentence case, no trailing periods on buttons, no exclamation marks.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md: quiet chrome, one accent used once or twice per screen, sentence-case labels, no glow, a chart with one highlight colour. This set the single ultramarine accent and the ink-only partition marks.
2. Audio patch bay designation strips (the ruled paper strip above a row of jacks where channel names are pencilled): the shape of the signature, 16 numbered cells with a hand-marked assignment.
3. The paper's description of DAS as a learned rotation of the hidden layer followed by interchange interventions on the rotated subspaces (arXiv 2303.02536v4): why the strip shows DAS only as an underline on its most weighted units, since a rotated subspace does not own whole neurons.
4. The site starter's base.css (stack grids, pair lists, scroll regions, 44px controls): every row in this layout is built on those classes so it holds at 200% and 250% text.
