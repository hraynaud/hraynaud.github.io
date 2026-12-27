---
title: "diyqa: synthetic DIY repair Q&A with a calibrated LLM judge"
date: 2026-12-26
draft: false
description: "Generate, gate, hand-label, judge, analyze, iterate: the technical write-up."
tags: ["llm-evals", "llm-as-judge"]
---

Code, prompts and run data: [diy-question-answer-synthetic-data](https://github.com/hraynaud/diy-question-answer-synthetic-data).

<!-- ARTICLE-LINK (uncomment when the article is published):
The story behind this project: [TODO article title](/post/diyqa-judge-calibration/).
-->

Built 2026-12-13 to 2026-12-26. The original project brief isn't in the project repo; its targets are
listed in "Against the brief" below. Every prompt change is in [`iteration-log.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/iteration-log.md) and every
labelling rule in [`docs/decisions.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/docs/decisions.md).

## Summary

- **The failure rate dropped from 92% to about 21%**, a 77% reduction, short of the brief's
  80%. That's across three runs of the corrected generator, and one 60-item run swings about
  ±8 points (14% to 29% on the same configuration), so no single run settles it.
- **The judge agrees with my labels on at least 82% of items on every dimension** on the
  baseline it was calibrated against. On the blind final run, agreement on D1 (answer
  completeness) fell to 65%.
- **What the eval measures is narrower than the brief implies.** It checks whether an answer is
  consistent with itself and can be followed as written. It doesn't check whether the fix works
  on a real house: neither I nor either judge model knew enough about real hardware to tell.
- **Optimizing against the rubric made the answers twice as long**, because nothing in the
  rubric costs length. A final prompt change cut them by 38% at the same failure rate.

## What was built

A six-step pipeline in the `diyqa` package, run from the CLI (see the [README](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/README.md)):

1. **Generate** Q&A items for five repair categories with Instructor and Pydantic (Haiku 5.5).
2. **Gate** them: a schema check, eight cheap pre-checks (one or two per dimension: minimum
   lengths, generic safety and tip phrases, pro-only tools, a hand-off when a trigger word appears),
   deduplication, and a check that each category is 20% of the set.
3. **Label** items by hand on six pass/fail dimensions, in a CLI that hides the judge's scores.
4. **Judge** every item on the same six dimensions (Sonnet 5.5, a different model from the
   generator).
5. **Analyze**: pass rates per dimension and category, human/judge agreement per split, charts
   and per-item trace records (`runs/<run>/traces.<judge>.jsonl`, e.g. [in the v9 run](https://github.com/hraynaud/diy-question-answer-synthetic-data/tree/master/runs/gen-v9-concise)).
6. **Iterate**: Phase A calibrates the judge against my labels; Phase B improves the generator
   against the calibrated judge.

The six dimensions are D1 answer completeness, D2 safety specificity, D3 tool realism, D4 scope
appropriateness, D5 context clarity and D6 tip usefulness.

## Results

### Before and after, by dimension

Judge v11 pass rates. The baseline is `gen-v1.1-baseline` (prompt v1.1); the corrected runs use
v8 (`gen-v8-final`) and the kept prompt v9 (`gen-v9-concise`).

| Dimension | Baseline | v8 final | v9 (kept) |
|---|---|---|---|
| D1 answer completeness | 22% | 78% | 80% |
| D2 safety specificity | 32% | 100% | 98% |
| D3 tool realism | 100% | 100% | 100% |
| D4 scope appropriateness | 100% | 100% | 100% |
| D5 context clarity | 98% | 100% | 100% |
| D6 tip usefulness | 35% | 90% | 100% |
| **All six pass** | **8%** | **71%** | **78%** |
| Failure rate | 92% | 29% | 22% |

![Pass rate per dimension, v9 against the baseline](before-after.png)

![Judge pass rate by category and dimension, v9 run](segment-heatmap.png)

Every run's charts (pass rates, category-by-dimension heatmaps, agreement, category counts) are in [`visualizations/`](https://github.com/hraynaud/diy-question-answer-synthetic-data/tree/master/visualizations).

### Failure rate across all corrected runs

| Run | Prompt | Judge failure | Human failure |
|---|---|---|---|
| Baseline | v1.1 | 92% (55 of 60) | 93% (56 of 60) |
| B7 | v8 | 14% (8 of 59) | - |
| Final (blind) | v8 | 29% (17 of 59) | 25% (5 of 20) |
| B9 | v9 | 22% (13 of 60) | 20% (2 of 10) |
| **Pooled corrected** | v8 + v9 | **21% (38 of 178)** | **23% (7 of 30)** |

The B7 and final runs used exactly the same prompt and model. B7's 14% looked like the target was
met; the final run showed it was a low draw (Fisher p = 0.07 for the difference).

### Human/judge agreement

| Dimension | Baseline tune (45) | Baseline holdout (15) | Final, blind (20) | B9, blind (10) |
|---|---|---|---|---|
| D1 | 96% | 87% | **65%** | 100% |
| D2 | 96% | 93% | 95% | 90% |
| D3 | 100% | 93% | 100% | 100% |
| D4 | 100% | 87% | 100% | 100% |
| D5 | 98% | 93% | 100% | 90% |
| D6 | 82% | 93% | 95% | 100% |

On the baseline the judge meets the brief's ≥ 80% on every dimension. The final run's 65% on D1 is
the number that matters most: on 20 items labelled before reading the judge, the judge caught none
of my four D1 fails, and failed three items I had passed.

![Human/judge agreement per dimension on the blind final run](final-agreement.png)

### Agreement by category

The same agreement, split by repair category, over all human labels on each run (`analyze` prints
this table; it's in `agreement_by_segment` in each run's `step5_metrics.v11.json`, e.g. [v9's](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/runs/gen-v9-concise/step5_metrics.v11.json)):

| Run (labels per category) | Cells below 80% |
|---|---|
| Baseline (12 each) | Appliance D6 50%; every other cell 83–100% |
| Final, blind (3–5 each) | D1: general 50%, HVAC 33%, plumbing 67%. Appliance and electrical D1 80% |
| B9, blind (1–4 each) | General D2 and D5 75% (one item each) |

Two things show up here that the per-dimension totals hide:

- **The baseline's 82% on D6 averages one bad category with four good ones.** Appliance tips were
  where my labels and the judge's split most, at 50%; the other categories were 83–100%.
- **The final run's D1 miss isn't spread evenly.** Appliance and electrical held at 80%; general,
  HVAC and plumbing fell to 33–67%. With 3–5 labels per category, one item moves a cell 20–33
  points, so these are pointers to items worth reading, not measured rates.

## How the judge was calibrated (Phase A)

Eleven judge versions over ten iterations. The method that worked was to turn each judgement call
into a written rule, with examples, in [`docs/decisions.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/docs/decisions.md) (D-013 to D-019), then put the rule into
the judge prompt:

- **D2 went from "is the hazard clear?" to "the precaution names its harm in plain words"**
  (shock, fire, burns, cuts, flooding). Agreement reached 96% on tune.
- **D6 went from "would a first-timer think of it?" to four literal tests** (new, specific,
  complete, on the problem). Agreement went from below 58% to 98% on tune. The literal test changed
  my labels far more than the judge's: I re-labelled 32 of 60 items.
- **Judge changes came only from tune disagreements**, and the holdout was reported before any
  label corrections.

More on this in [`docs/blog-notes.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/docs/blog-notes.md).

## How the generator was improved (Phase B)

Eight prompt rounds and one fresh rerun, each round aimed at the largest group of failures in the
segment heatmap:

| Round | Change | Judge failure |
|---|---|---|
| B1 | Precautions name their harm | 88% |
| B2 | Describe terms, list every tool, steps for every fix | 73% |
| B3 | Tips pass the literal D6 test | 53% |
| B4 | Walk the steps for order and state | 42% |
| B5 | Every fix, check and part gets steps or a hand-off; check after each fix | 25% |
| B6 | Branches without step numbers; stop after each fix | 27% |
| B7 | Notes for plumbing and general; other categories as a control | 14% |
| Final | Same as B7, fresh run | 29% |
| B9 | Length pass: say each thing once, steps about 40 words | 22% |

Two other ideas were tested and dropped:

- **Opus 5.5 as the judge (J1).** Same rubric, stronger model. It was stricter on every dimension
  but agreed with my labels less (D1 55% on the final run). The judge stays on Sonnet.
- **Opus 5.5 as the generator (B8).** Not run, for the reason in the next section: a stronger
  generator scored by a judge that can't check real hardware wouldn't show much.

## What the numbers do and don't show

### The eval checks text, not houses

The failures fall into two kinds:

- **Checkable from the text**: a step that contradicts another, a count that doesn't add up, a
  fix with no steps, steps in the wrong order. A careful reader can settle these, and most of
  Phase B's gains were here.
- **Needs knowledge of real hardware**: whether the part described is what most homes have. These
  are the failures the judge never caught. Examples from the blind labels:
  - **030, window drafts**: the weatherstrip fix describes one kind of window, and the
    replacement it names (adhesive V-strip) can't go in a groove. I found this by looking at a
    window in my own house.
  - **048, recessed light**: the fix assumes an attic above the light, which a ground-floor
    light in a two-story house doesn't have, and gives no hand-off.
  - **055, ceiling-wall crack**: the steps are for a flat wall seam, not the ceiling-wall corner
    the question asks about, and miss truss uplift, the usual cause there.

Across the final run, my D1 fails, Sonnet's and Opus's barely overlap: one item between me and
Opus, none between me and Sonnet. Each labeler finds a different set of flaws, and with no
tradesperson's labels there's no ground truth to say which are real. So every failure rate here,
human or judge, undercounts.

I could get the right label for the wrong reason, too: on 055 I'd have failed D5 for the breaker
step alone, which my own earlier calls don't support; the reason that does (truss uplift) took
framing knowledge I didn't have.

### Run-to-run noise

One 60-item run moves about ±8 points with nothing changed. Several Phase B decisions were read
from single runs: B6's "no change" (25% to 27%) and B7's "target met" (14%) were both inside that
range. The per-category effects shrank the same way: B7's plumbing drop from 6 fails to 1 came back
to 6 of 12 on the final run.

### Length inflation

Every Phase B rule asked for more text, and no dimension penalized length:

| Median per item | Baseline | v8 final | v9 |
|---|---|---|---|
| Words | 420 | 924 | 573 |
| Words per step | 27 | 55 | 28 |
| Sentences | 18 | 46 | 35 |

Checking for contradictions means comparing sentences in pairs, so the work grows faster than the
length: about 150 pairs at baseline, about 1,000 on v8. Two costs followed:

- **More text gave more chances to contradict.** Contradictions became the largest group of D1
  fails on the v8 runs.
- **Human review got slower and less reliable.** A mismatch like 056's (3 cups of vinegar in the
  tools list, 5 in the steps) got past me.

B9 cut length by 38% with no loss in completeness, but contradictions didn't clearly drop (3, vs
3.5 per v8 run).

### Rules spreading to the wrong items

The safety rules from Phase B were written for electrical repairs. The generator now applies them
everywhere:

- **016, dryer vent**: pulls the dryer out to check the cord for scorching, pushes it back, then
  pulls it out again for the vent.
- **055, drywall crack**: hunts through the breaker panel for a drywall job, then leaves the
  room's light off for three days of drying.

Neither fails a dimension, but both make the repair longer and harder for no safety gain.

## Against the brief

| Requirement | Result |
|---|---|
| ≥ 50 items per run, all 5 categories, ≥ 95% pass schema | Met on every run (gate 98–100%; the final run dropped 1 item on schema; the eight pre-checks dropped none, and dedup removed none) |
| Each category ≥ 20% of the set | Met (12 per category) |
| ≥ 20 human labels per run | Met: 60 baseline, 20 final, 10 on B9 |
| Human/judge agreement ≥ 80% per dimension | Met on the baseline; missed on the blind final run (D1 65%). Per category, baseline appliance D6 is 50% |
| ≥ 80% of items pass all six dimensions (judge) | Missed: 71–78% on the corrected runs |
| > 80% reduction in failure rate | Missed: 77% pooled (76% on v9) |
| Drop in failure rate for both human labels and judge | Met: human 93% to 23%, judge 92% to 21% |

## What I'd do differently

- **Pick a domain where answers can be checked against a source**: documents, code, extraction from
  a known text. Then the source settles what's right, not anyone's expertise.
- **Pick the stronger model pair before calibrating the judge.** Changing the judge model after
  calibration means starting the calibration over.
- **Run each configuration at least twice.** One run can't tell 14% from 29%.
- **Set a length budget from the start, and track review time per item** next to the pass rate.
- **Let a stronger model do a first pass on the hand-checks**, so the human time goes to the items
  most likely to be wrong.

## Files

| Path | Holds |
|---|---|
| [`iteration-log.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/iteration-log.md) | Every prompt change: hypothesis, result, decision |
| [`docs/decisions.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/docs/decisions.md) | The labelling rules (D-001 to D-019) |
| [`prompts/judge/v11.yaml`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/prompts/judge/v11.yaml) | The calibrated judge |
| [`prompts/generator/v9-concise.yaml`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/prompts/generator/v9-concise.yaml) | The kept generator prompt |
| [`runs/gen-v1.1-baseline/`](https://github.com/hraynaud/diy-question-answer-synthetic-data/tree/master/runs/gen-v1.1-baseline), [`runs/gen-v8-final/`](https://github.com/hraynaud/diy-question-answer-synthetic-data/tree/master/runs/gen-v8-final), [`runs/gen-v9-concise/`](https://github.com/hraynaud/diy-question-answer-synthetic-data/tree/master/runs/gen-v9-concise) | Baseline and corrected runs: items, gate report, labels, traces |
| [`visualizations/`](https://github.com/hraynaud/diy-question-answer-synthetic-data/tree/master/visualizations) | Charts |
| [`docs/blog-notes.md`](https://github.com/hraynaud/diy-question-answer-synthetic-data/blob/master/docs/blog-notes.md) | Notes on judge calibration |
