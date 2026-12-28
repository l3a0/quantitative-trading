# Candidate ranking

This document ranks every strategy tested in this repository, and every search
in the sibling [trading-strategies](https://github.com/l3a0/trading-strategies),
by after-cost evidence on data no search had loaded. It answers
[issue 774](https://github.com/l3a0/quantitative-trading/issues/774), which the
owner set on 2026-10-28 with a pass mark fixed before any row was filled in.
The paper ledger of [issue 775](https://github.com/l3a0/quantitative-trading/issues/775)
runs whatever this ranking registers, and a placeholder until it registers
something.

It is read at `6da0ee38` here and `7a26498` in the sibling. The fifteen rows
of [issue 777](https://github.com/l3a0/quantitative-trading/issues/777) were
charged later, by [src/chan/after_costs.py](../src/chan/after_costs.py) on
2026-12-28. Every figure is
either quoted from the test or sibling file that pins it, which the row names,
or derived from those figures in
[tests/test_candidate_ranking.py](../tests/test_candidate_ranking.py), which
pins the arithmetic.

## Contents

- [The result](#the-result)
- [The pass mark](#the-pass-mark)
- [How the variants were counted](#how-the-variants-were-counted)
- [The ranking](#the-ranking)
- [The registration screen](#the-registration-screen)
  - [The owner's rulings](#the-owners-rulings)
  - [The tests in the count](#the-tests-in-the-count)
  - [What the new mark changes here](#what-the-new-mark-changes-here)
- [The recommendation](#the-recommendation)
- [What the platform would have to add](#what-the-platform-would-have-to-add)
- [What paper trading can show](#what-paper-trading-can-show)
- [What this ranking cannot say](#what-this-ranking-cannot-say)

## The result

**No row passes, and this ranking recommends testing none of them.** The owner's
rule puts the short side of Entry 18 first. Charged what individuals paid in
commission in the early 1990s, its trades of 2006 to 2012 lose money. Every figure
on the rows is exploratory and in-sample.

Three terms come up throughout. A cost of 5 bp a side is 0.05 percent of the
amount traded, paid on each buy and each sale. A holdout is one test on years
nobody here has looked at. The pass mark is the score a rule has to reach there,
and it is high because many rules were tried before it.

On 2026-12-28, after this ranking was filled in, the owner changed the pass mark for one
kind of test. A rule's one test on unread years is now judged by how many such tests have
run, which puts the next one's mark at 2.77 rather than 5.200. This document keeps its
figures at 5.200, the mark it was written to, and
[What the new mark changes here](#what-the-new-mark-changes-here) says what moves. That
section recommends no row either.

1. **No row passes the pass mark.** It is t\* = 5.200, reached after costs on years
   no search had loaded. A t counts how many standard errors a rule's average
   return sits above zero. The only results written down first, run on later years and
   able to pass are [the tests in the count](#the-tests-in-the-count), and none passes at
   5.200 or at 2.77. Every other figure was computed on data already read, or was not registered as a
   test that could pass, so it cannot pass whatever its size.
2. **Ten of the fifteen rows that waited on an after-cost figure fall at 5.200.** Each
   needs more years than its unread history holds.
3. **Five rows still have the years at 5 bp a side and a mark of 5.200.** The owner's
   rule ranks them by years available over years needed.
4. **None of the five has its data confirmed.** Four trade at the open.
   [CRSP, the academic price file, has no opens from June 1962 to June 1992](#how-far-back-true-opening-prices-go),
   and no vendor page read says when its own true ones begin. The fifth needs daily
   closes back to 1996.
5. **The four that trade at the open are poor bets at the costs of their own years.**
   The gap rules lose money at
   [the commissions of 1991 to 1996](#what-the-unread-years-cost-to-trade), and the
   drift rows lose it through the eighths on the spread alone. Entry 32 is passed over for
   [other reasons](#what-is-left-without-it): it loses its edge one close later, and
   it loses from 2010 on.

**Table:** The five rows that keep the years, in the owner's order

| Row | What it does | Sharpe after costs | Years available | Years needed | Ratio | What is missing |
| --- | --- | --- | --- | --- | --- | --- |
| Entry 18, short side | shorts up to ten S&P 500 stocks that open far above yesterday's high, and buys them back at the close | 1.6175 | 42.72 | 10.34 | 4.13 | true opening prices, back to July 1989 at the very least |
| Entry 18, buy side | buys up to ten that open far below yesterday's low, and sells at the close | 1.3359 | 42.72 | 15.15 | 2.82 | the same, back to September 1984 |
| Entry 46, run B1 | trades stocks at the open after an earnings report, in the direction of the jump, and closes the same day | 0.9237 | 42.72 | 31.69 | 1.35 | opening prices and earnings times back to 1968 |
| Entry 12 | the same rule on Chan's own earnings file | 0.8905 | 42.72 | 34.10 | 1.25 | the same, back to 1965 |
| Entry 32 | holds a Canadian stock fund, EWC, against an Australian one, EWA, and bets that an unusual gap between them closes | 1.4971 | 14.85 | 12.06 | 1.23 | daily closes from 1996, which no vendor page has been checked for |

[The recommendation](#the-recommendation) says what to do next and what argues
against the leader, which the owner dropped on 2026-12-28. Nothing is registered.

The owner's private economic test applies on top of this one. A row that
passed here would be necessary rather than sufficient.

## The pass mark

The pass mark is the issue's, and the method that applies it was posted as
[a comment on the issue](https://github.com/l3a0/quantitative-trading/issues/774#issuecomment-6481756644)
before any row was computed. In short:

1. **The adjustment is Bonferroni.** A row passes when its after-cost t reaches
   the t whose one-sided normal tail equals the tail at t = 2 divided by N.
   That tail is 0.02275, so at N variants the hurdle is
   t\* = Φ⁻¹(1 − 0.02275 / N).
2. **The t is the entry's own pinned t at 5 bp a side.** Where only a Sharpe
   ratio is pinned, t is the annualized Sharpe ratio times the root of the
   span's years. Where no after-cost figure is pinned, the before-cost t is an
   upper bound.
3. **Only a span no search loaded counts.** A registered holdout counts when
   its rule and span were written down before it first ran. A figure on a span
   in-sample to the book that printed it fails, whatever its t.
4. **A row is registered only if a holdout test could pass.** That needs a
   positive after-cost Sharpe ratio, an unloaded span whose data exists or can
   be bought, and enough of that span for the Sharpe ratio, held exactly, to
   reach t\*.

**Since 2026-12-28 a one-time test on unread years has a mark of its own.** The formula in
rule 1 stays, and N in it becomes the number of such tests run, the test itself included.
The next test's mark is 2.77. Rule 3 decides which years qualify, so a figure on years
already searched keeps t\* = 5.200. [The owner's rulings](#the-owners-rulings) records the change.
[The tests in the count](#the-tests-in-the-count) names each test and lists what a new one
needs for the lower mark.

"No search loaded" here means no run in either repository, or in the platform, computed a
statistic from the instrument's or universe's data over that span. A file read
whole and cut before any statistic does not spend its other years, which is how
Entry 51's registered holdout read its own span. A span before a vendor file
starts counts, and so does a span after it ends. Where an instrument has
several such spans, they join into one holdout. The owner confirmed both
readings on 2026-10-28, and ruled that a span inside a rule's published record
does not count, as [The owner's rulings](#the-owners-rulings) records.

Bonferroni was chosen because it needs only N and holds under any dependence
among the variants. The price is power. Cells of one grid are strongly
correlated, so Bonferroni treats them as independent looks and can fail a real
but modest edge.

## How the variants were counted

**N = 228,274 variants across both repositories, which puts t\* at 5.200.**

A variant is one combination of rule, parameters, instrument or universe, and
span whose trading return was computed. A cell rerun at another cost is the
same variant. A computation that measures no return, such as a stationarity
test, is none. When it was unclear, the cell counted.

**Table:** Variants counted from each source

| Source | Variants | What dominates it |
| --- | --- | --- |
| This repository, Entries 1 to 52 | 221,302 | Entry 34's two scans, 220,104 between them |
| `trading-strategies` | 6,972 | walk-forward grids counted once per training window |
| **Both** | **228,274** | |

Entry 34's scans make up 96 percent of N. They searched 172,056 start and end
windows, and a grid of up to 48,048 parameter cells, for the run behind the
book's printed figures, rather than for an edge. The grid's count is the
product of the ranges the replication log states, since the log gives no count
of cells that ran. The counting rules still count both scans, because each
computed a return on each cell.

The per-entry counts are `REPO_VARIANTS` in
[tests/test_candidate_ranking.py](../tests/test_candidate_ranking.py). The
largest after Entry 34 are Entry 16 at 803, from a 400-cell grid scored on both
its training and test spans, and Entry 36 at 100, most of them scratch runs
before its rule was declared. Entries 44 and 50 count only the cells they add,
2 and 6, because each reruns cells an earlier entry counted.

The sibling's count is `SIBLING_SEARCHES` in the same file:

**Table:** Variants counted from each sibling search

| Sibling search | Variants |
| --- | --- |
| Support and resistance catalog | 384 |
| Real-chain covered call | 152 |
| Registered put credit spread | 142 |
| Structure campaign and LLM proposer | 82 |
| Factor panel | 63 |
| Generative search | 56 |
| Intraday breakout continuation | 46 |
| Covered call in R-multiples, and the NVDA and GLD coda | 42 |
| Proxy covered call | 36 |
| QQQ one-day wheel | 30 |
| Volatility premium | 20 |
| Volume-profile reversal | 20 |
| Gap E, Gap G and the call-spread exits | 16 |
| Cup-and-handle scan | 12 |
| Random-entry replication | 3 |
| **Once per instrument and span** | **1,104** |
| Walk-forward grids once per training window, adding | 5,847 |
| Conditioning splits | 21 |
| **Total** | **6,972** |

The two grids are the covered call's 141 cells, which become 2,952 evaluations
across their training windows, and the put credit spread's 138, which become
3,174. The ledgers were deduplicated on template, parameters and ticker, which
leaves the edge ledger's 63 cells all inside the idea ledger's 82. The 1,260 or
so placebo and random-entry draws are null runs rather than variants anyone
could pick, and are left out.

The pass verdict does not depend on these choices. Dropping Entry 34's scans,
and counting the sibling's grids once per instrument and span, leaves
N = 2,302 and t\* = 4.268. No row passes at that hurdle either. The largest
t at 5 bp a side is 5.77, Entry 19's Example 4.4, on the 2007 to 2011 span its
book chose. The lower hurdle does widen the
registration screen, which
[What this ranking cannot say](#what-this-ranking-cannot-say) states.

## The ranking

The columns are the seven the issue fixes, plus the row and where it stands.
"Book" means the Chan book whose example the row reproduces. "Not stated"
means neither the entry nor its source says. Column 4 gives the span no search
loaded, and
[The registration screen](#the-registration-screen) gives each one's years.

### Rows with an after-cost figure at 5 bp a side

Ranked by t after costs. Every Sharpe ratio converts to t over its span in
`TestTheAfterCostRows`.

**Table:** Rows with an after-cost figure at 5 bp a side

| Row | 1. Sharpe and t, before and after 5 bp a side | 2. Out of sample? | 3. Variants | 4. Span no search loaded | 5. Who pays, and why a fund cannot take it | 6. Capacity | 7. Holding and trades | Stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Entry 44, Khandani-Lo reversal at the open, Chan's S&P 600 file | 5.3052, t 5.2947. Then 2.0257, t 2.0217 | no, the book's 2006, on a survivor file | 2 new | the S&P 600 from its 1994-10-28 launch to 1994-12-31, outside the rule's published record | The book says most of the returns come from small and microcap stocks. Inference: traders who need to trade now pay the liquidity provider, and a large fund would pay more than 5 bp a side in small caps, which the log says a flat 5 bp flatters | no estimate, the file holds no market values | one day, rebalanced daily, turnover 1.4505 to 1.4729 a day | needs 6.59 of 0.18 years |
| Entry 50, the same rule on an S&P 600 rebuilt from Alpha Vantage | 4.5808, t 4.5717. Then 1.6903, t 1.6869 | no, 2006 | 6 new | as above | as Entry 44 | no estimate | one day, daily | needs 9.46 of 0.18 years |
| Entry 10, rule A, S&P 500 at the open | 2.3818, t 2.3771. Then 1.3997, t 1.3969. Without the forward fill 1.0335, and the three steps between rule B and rule A 1.0149 to 1.0314 | no, the book's 2006 | 13 | S&P 500 members from 1991 to 1994, between Jegadeesh and Titman's sample and Khandani and Lo's | The book attributes Khandani and Lo's returns to small caps. Not stated for the S&P 500 | no estimate | one day, daily | needs 13.80 of 4.00 years at its best |
| Entry 19, row 10, the first book's rule on the 2012 panel | 1.2219, t 2.7323. Then 0.3797, t 0.8490 | no, the second book's 2007 to 2011 | 6 | as Entry 10 | as Entry 10 | no estimate | one day, daily | needs 187.55 of 4.00 years |
| Entry 10, rule B, S&P 500 at the open | 4.4202, t 4.4114. Then 0.8293, t 0.8277 | no, 2006 | in Entry 10's 13 | as Entry 10 | as Entry 10 | no estimate | one day, daily | needs 39.32 of 4.00 years |
| Entry 50, Khandani-Lo at the open, S&P 400 | 3.4533, t 3.4464. Then 0.4884, t 0.4874 | no, 2006 | in Entry 50's 6 | the S&P 400 from its 1991 launch to 1994, and from 2007-09 to 2015 | as Entry 44 | no estimate | one day, daily | needs 113.36 of 11.87 years |
| Entry 50, the rebuilt S&P 600 at the close | 3.5194, t 3.5124. Then 0.0575, t 0.0574 | no, 2006 | in Entry 50's 6 | as Entry 44 | as Entry 44 | no estimate | one day, daily | far short |
| Entry 44, Chan's S&P 600 file at the close | 3.4086, t 3.4018. Then −0.3255 | no, 2006 | in Entry 44's 2 | as Entry 44 | as Entry 44 | no estimate | one day, daily | negative after costs |
| Sibling, volatility premium, SPY 0.25Δ short call, delta-hedged | Sharpe 0.52 (`docs/vol_premium.md:209`) and Newey-West t +2.54 gross. t −0.35 at 5 bp (`docs/vol_premium.md:147-148`) | no, exploratory | in the 20 | SPY chains from their 2005-01-10 listing to 2007-12-31, if bought. The sibling's first SPY walk-forward trained on chains from 2008 onward | the doc names an index correlation risk premium (`docs/vol_premium.md:178-180`). Why not a fund: not stated | not stated. t falls below zero between 2 bp and 5 bp | 30 days to expiry, about 11 cycles a year | negative after costs |
| Entry 50, S&P 400 at the close | 2.0338, t 2.0298. Then −1.4524 | no, 2006 | in Entry 50's 6 | as Entry 50 | as Entry 44 | no estimate | one day, daily | negative after costs |
| Entry 8, Khandani-Lo at the close, S&P 500 | 0.2510, t 0.2505. Then −3.2337 | no, the book's 2006 | 1 | as Entry 10 | as Entry 10 | no estimate | one day, daily | negative after costs |

"0.25Δ" names an option whose price moves 0.25 for each 1 the underlying moves.

### Rows with an after-cost figure only at a lower cost

None was run at 5 bp a side. A cost of 5 bp a side is at least as large as the
cost in each figure here, so each after-cost figure is an upper bound on its
figure at 5 bp.

**Table:** Rows with an after-cost figure only at a lower cost

| Row | 1. Sharpe and t, before and after the cost shown | 2. Out of sample? | 3. Variants | 4. Span no search loaded | 5. Who pays, and why a fund cannot take it | 6. Capacity | 7. Holding and trades | Stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sibling, generative search, SPY 0.05Δ short call, 30 days | Sharpe 0.688, Newey-West t +3.35 at a 1 bp hedge (`data/gen_ledger.jsonl:62`). The doc reads it as the best of about 131 noise draws (`docs/generative_search.md:57-61`) | no | 56 of its 70 cells, the ones that traded | as above | not stated | not stated | 30 days, about 12 a year | needs 57.12 of 2.97 years |
| Sibling, structure campaign, SPY 0.25Δ short call | t +2.17 (`data/idea_ledger.jsonl:26`) and Sharpe 0.436 (the regenerable `data/edge_ledger.jsonl:5`), at the 1 bp hedge cost the `short_vol` structure defaults to in `realchains/vol_premium.py`. e-LOND, the sibling's false-discovery control, flags 0 of 63 (`docs/edge_search.md:589-590`) | no | 82 with the proposer's 19 | as above | not stated | not stated | 30 days, about 12 a year | lower than the cell above |
| Sibling, LLM proposer, SPY short calls | t +2.17 at 21 days and 0.15Δ, +2.03 at 45 days and the money (`data/idea_ledger.jsonl:67`, `:60`), at the same 1 bp | no | inside the 82 | as above | not stated | not stated | 21 and 45 days | lower than the cell above |
| Entry 41, VX against ES on VX's roll return | 1.030894 before any cost, 1.002020 under the script's 1 bp | no, the book's 2010 to 2012 | 3 | VX from its 2004-03-26 launch to 2004-05-31, and VX and ES from 2012-05-09 | not stated | no estimate | one day a signal, 224 of 448 test days held | needs 25.44 of 14.57 years |
| Entry 16, Conditional Parameter Optimization on GLD and GDX minutes, the unconditional arm | 5.700 before costs, −7.614 at 1 bp a round trip. The conditional arm is 5.282 and −6.125 | no, the book's 2018 to 2020 | 803 | GLD and GDX minutes from 2021, which the archive holds and no run has computed on | not stated | no estimate | intraday, 46.7 round trips a day | negative after costs |
| Sibling, registered put credit spread | t −2.26 on SPY and −2.51 on IWM at 0.5 bp (`docs/put_credit_spread_results.md:32-35`) | yes, registered and computed | 142 | none | not stated | not stated | about 11 spreads a year | negative |
| Sibling, real-chain covered call | no cell above t +0.73, the hedged MSFT book at mid fills. The unhedged MSFT book is at Newey-West t −1.73 at bid and ask fills (`README.md:81`, `docs/explorations.md:289-292`) | walk-forward only | 152 | none | not stated | not stated | about 18 calls a year | below t\* before costs |
| Sibling, volume-profile reversal, S&P 400 over 10 days | the trade earns +6.45 bp gross over 2016 to 2026, −2.16 bp over 2016 to 2021 and +16.11 bp over 2022 to 2026. Against a random-entry control the excess is +9.50 bp at Newey-West t 6.41 (`data/volume_profile_universe_results.json`, the `sp400` pool's `prior_lb20_b48_va70_s1_h10d` reversion cells) | the 2022 to 2026 holdout was computed, and the full span includes it | in the 20 | before 2016, if intraday bars are bought | not stated | not stated | 10 days | a 10 bp round trip exceeds the 6.45 bp trade |
| Sibling, intraday breakout continuation | +6.5 bp at touch fills, below an 8 to 15 bp round trip. Mean R −0.22 net of 10 bp (`docs/explorations.md:1299-1320`, `:1384-1388`) | no | 46 | before 2016, if bought | not stated | not stated | intraday | negative after costs |

### Rows first listed as holdouts

This ranking first listed each row here as a registered holdout.
[The tests in the count](#the-tests-in-the-count) says which of them were registered tests on
unread years, and which were not. The sibling's put credit spread was one too, and its row
stands [with the rows whose after-cost figure is at a lower
cost](#rows-with-an-after-cost-figure-only-at-a-lower-cost). The largest is a bound of 3.70 before costs, on
a series whose other bound is −4.96. Each span is loaded now, so column 4 is
"none" throughout and is left out.

**Table:** Rows first listed as holdouts

| Row | 1. The statistic | 2. Span | 3. Variants | 5. Who pays, and why a fund cannot take it | 6. Capacity | 7. Holding and trades | Stands |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Entry 7, Example 7.6, the January effect on IJR's point-in-time members | mean January return after costs between −0.1057 and 0.0869, as the missing members are read low or high. iid t between −4.96 and 3.70 before costs | Januaries of 2009 to 2026 | in Entry 7's 32 | not stated | no estimate | one month a year | the bounds disagree, and the high one needs 35.55 of 9.21 years |
| Sibling, straddle secondary on IWM | t +1.42 gross, +1.28 at 0.5 bp. SPY +0.90 and +0.72 (`docs/vol_premium.md:323-326`) | 2010-12-01 to 2026-06-05 | in the 20 | not stated | not stated | 30 days | needs 255.97 of at most 10.51 years |
| Sibling, registered put wing | IWM t +1.00 gross, +0.91 at 0.5 bp. SPY +0.20 and +0.09 (`docs/vol_premium.md:278-281`) | 2010-12-01 to 2026-06-05 | in the 20 | the registration's prior is a skew premium (`docs/prereg_vol_premium.md:112-118`) | not stated | 30 days | needs 506.44 of at most 10.51 years |
| Entry 51, Example 2.5 on USD/CAD after 2012 | Newey-West t 0.2670 before costs, Sharpe 0.0715 on raw P&L | 2012-03-29 to 2026-10-12 | 1 | not stated | no estimate | a position every day | needs 5,514.21 of 36.54 years before costs |
| Sibling, volume profile, NVDA continuation, exploratory and never registered | t +0.03 gross on 2022 to 2026 (`docs/explorations.md:99-111`) | 2022 to 2026 | in the 20 | not stated | not stated | intraday | far short |
| Entry 7, Example 7.7 on IVV's members | Newey-West t −0.11 before costs | 2009-01 to 2026-09 | in Entry 7's 32 | not stated | no estimate | one month, 12 a year | negative |
| Entry 49, levered low beta against high beta on IVV | Newey-West t −0.4974 on the gap, before costs | 2009-01 to 2026-04 | 3 | not stated. The book's premise is that low beta earns a higher Sharpe ratio | no estimate | one month, 12 a year | negative |
| Sibling, registered trend gate | killed at its first stage, one-sided p 0.736 (`docs/trend_gate_results.md:123-126`) | 2010 to 2026 by ticker | 2 conditioning tests | not stated | not stated | conditions a short call | negative |

### The fifteen rows charged later

These had a Sharpe ratio before costs large enough for a holdout test and no
figure after them. Each is now charged 5 bp a side on the span its entry
already read. Every figure is exploratory and in-sample. The
`TestAfterCosts` class in each entry's test file pins it, and
`uv run python -m chan.after_costs` prints all fifteen.

The charge is 5 bp times the day's change in weight, summed over the legs,
where a weight is a leg's dollars over the gross dollars the entry's return
divides by. Three choices fix the rest.

1. **The first position pays to open.** Entries 28, 34 and 35 already hold one when
   their windows begin, and they pay for it on the first day.
2. **A futures roll pays two sides**, one to close the old contract and one to
   open the new. That decides Entry 36. Without the rolls its Sharpe ratio is
   1.4134, which needs 13.54 of 14.13 years. It does not decide Entry 28, whose
   file names no contract, so its rolls follow an assumed calendar. Without
   them it still needs 14.67 of 14.57 years.
3. **A position held from open to close pays two sides that day.**

Nothing here pays to borrow the shares sold short.

**Table:** The fifteen rows at 5 bp a side, ranked by t after costs

| Row | 1. Sharpe before costs, then after, with t | 2. Out of sample? | 3. Variants | 4. Span no search loaded | 5. Who pays, and why a fund cannot take it | 6. Capacity | 7. Holding and trades | Stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Entry 19, Example 4.4, open to close | 4.713284, then 2.5806, t 5.77 | no, the second book's 2007 to 2011 | in Entry 19's 6 | as Entry 10 | as Entry 10 | no estimate | open to close, twice a day | needs 4.06 of 4.00 years |
| Entry 18, buy on gap and its mirror | 1.5371, then 1.3359, t 3.26. The mirror 1.7853, then 1.6175, t 3.95 | no, the book's 2006 to 2012 | 4 | S&P 500 members before 1999-11-24 | not stated | no estimate | open to close | need 15.15 and 10.34 of 42.72 years, if opening prices reach that far |
| Entry 32, Kalman filter hedge on EWA and EWC | 2.36116164, then 1.4971, t 3.65 | no, the book's 2006 to 2012 | 3 | EWA and EWC from their 1996 launch to 2006-04-25, and from 2022-01-01 | not stated | no estimate | units change 875 times in 1,499 days | needs 12.06 of 14.85 years, so it qualifies |
| Entry 23, Johansen portfolio of EWA, EWC and IGE | 1.3913100883, then 0.9766, t 2.38 | no, the book's 2006 to 2012 | 1 | IGE's 2001-10-22 launch to 2006-04-25, and from 2012-04-10 | not stated | no estimate | re-set daily | needs 28.35 of 18.98 years |
| Entry 40, the opening gap on FSTX | 1.441620, then 0.7868, t 2.22 | no, the book's 2004 to 2012 | 10 | FSTX from its 1998-06-22 launch to 2004-07-06, and from 2012-05-18 | the book names stops triggered by the gap. The return that reproduces fades the gap | no estimate | open to close, long on 278 and short on 191 of 2,000 days | needs 43.68 of 20.41 years |
| Entry 35, VX calendar spread B3 | 1.457009, then 1.1352, t 2.13 | no, the book's 2008 to 2012 | 10 | as Entry 41 | not stated | no estimate | about monthly, reversing on 109 days | needs 20.98 of 14.57 years |
| Entry 36, TU on the lagged roll return | 1.803348, then 1.0647, t 2.03 | no, the book's file, declared after about 90 scratch runs | 100 | TU from 2012-08-14 | not stated | no estimate | 21 position changes in 913 days | needs 23.85 of 14.13 years |
| Entry 34, CL 12-month calendar spread | 1.278216, then 0.8667, t 1.86 | no, the book's 2008 to 2012 | 220,111 | CL from its 1983-03-30 launch to 1986-11-02, and from 2012-08-14 | not stated | no estimate | pairs held at least 63 days | needs 36.00 of 17.72 years |
| Entry 28, VX against ES | 1.393201, then 1.2937, t 1.73 | no, the book's 2010 to 2012 | 7 | as Entry 41 | not stated | no estimate | four positions in 449 days | needs 16.16 of 14.57 years |
| Entry 25, AUD.USD against CAD.USD | 1.6108902337, then 1.0457, t 1.63 | no, the book's 2009 to 2012 | 2 | both rates from the Australian dollar's float on 1983-12-12 to 2007-07-20 | not stated | no estimate | rebalanced daily | needs 24.73 of 23.60 years |
| Entry 47, buy on gap under a VIX filter | 1.417425, then 1.3777, t 1.20, on the 190 days its filter keeps. Counting the idle days too, 0.4898 | no | 11 | S&P 500 members from January 1990, when the VIX starts, to 1999-11-23 | not stated | no estimate | open to close | needs 112.71 of 9.89 years |
| Entry 46 and Entry 12, post-earnings drift | 1.2815 to 1.7045 across ten runs, and 1.4909. After costs, run B1 is the best of the six charged at 0.9237, t 1.06, and the lowest is B5 at 0.5300. Entry 12 is 0.8905, t 1.02 | no, the book's 2011 to 2012 | 18 | S&P 500 members before 1999-11-24, with earnings dates bought | not stated | no estimate | open to close, 25 to 55 positions on the busiest day | B1 needs 31.69 and Entry 12 34.10 of 42.72 years, if opening prices and earnings times reach that far |

### Rows with no after-cost figure

The before-cost Sharpe ratio is an upper bound on the after-cost one. Each row
here fails on that bound, on having no unloaded span, or on its sign, so none
needs an after-cost figure.

**Table:** Rows with no after-cost Sharpe ratio

| Row | 1. Sharpe before costs | 2. Out of sample? | 3. Variants | 4. Span no search loaded | 5. Who pays, and why a fund cannot take it | 6. Capacity | 7. Holding and trades | Stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Entry 19, Example 4.3, close to close | 1.259478 | no, 2007 to 2011 | in Entry 19's 6 | as Entry 10 | as Entry 10 | no estimate | one day | needs 17.05 of 4.00 years |
| Entry 31, CL reversal joined to momentum | 1.100368 | no | 11 | as Entry 34 | not stated | no estimate | in the market on 157 of 1,000 days | needs 22.33 of 17.72 years |
| Entry 33 and Entry 37, TU momentum, 250-day lookback and 25-day hold | 1.041462, and an iid t of 2.933253 on holds that overlap | no, the book's 2004 to 2012 | 52 and 1 | as Entry 36 | not stated | no estimate | 25 days in daily tranches | needs 24.93 of 14.13 years |
| Entry 11, commodity seasonals | one ratio per yearly trade: natural gas 1.0008 over 1994 to 2008, gasoline 0.7764 | no | 2 | natural gas from its 1990 launch to 1993-12-19, gasoline from 1985 to 1994-03-31, before the fill test's April 1994, and both from 2024-04-06 | not stated | no estimate | one trade a year | natural gas needs 27.00 of 6.20 years, gasoline 44.86 of 11.72 |
| Entry 52, `MomSeasonShort` from Open Source Asset Pricing | 0.8096 over 1965 to 2024. Monthly t 8.63 over 1965 to 2002 and 0.50 over 2002 to 2024 | 2002 on is after the book | 7 | none, since Open Source Asset Pricing publishes its returns from 1927 | not stated | no estimate | one month, 12 a year | no unloaded span |
| Entry 13, the PCA factor model | 0.5787 | no, the book's S&P 600 file | 11 | the S&P 600 from its 1994-10-28 launch to 2004-01-14 | not stated | no estimate | one day | needs 80.74 of 9.21 years |
| Entry 30, AUD.CAD with rollover | 0.5418018005 | no | 3 | as Entry 25 | not stated | no estimate | daily sign | needs 92.11 of 23.60 years |
| Entry 17, cross-sectional momentum | −0.4800 over every day of its three windows, 2007-05-15 to 2012-04-24 | no | 16 | S&P 500 members before 1999-11-24 | not stated | no estimate | 25 days in daily cohorts | negative |
| Entry 24, SPY against a 98-stock basket | 1.3193972970 | no, the book's 2008 to 2012 | 1 | none, Entries 3 and 4 load SPY from 1993 to 2026 | not stated | no estimate | re-set daily | no unloaded span |
| Entry 39, XLE against USO by contango | 1.046596 | no | 5 | none, the sibling's XLE chains load XLE through 2026 | not stated | no estimate | held through the window | no unloaded span |
| Entry 26, Bollinger bands on GLD and USO | 0.964673 | no | 2 | none, Entry 1 loads GLD through 2026, and the platform's one test read both funds to 2026-09-03 | not stated | no estimate | 162 changes in 5.9 years | no unloaded span. The platform later measured this pair at its own costs, exploratory and in-sample: [0.95 on 2006-06-21 to 2012-04-09, and 0.08 on 2012-07-03 to 2026-09-03](https://github.com/l3a0/ithildin-runtime/blob/bdf30964/docs/research-log.md) against a bar of 0.40, which failed |
| Entry 21, GLD and USO price spread | 0.589651 | no | 7 | none, as Entry 26 | not stated | no estimate | daily | no unloaded span |
| Entry 22, USD.CAD linear mean reversion | 0.1188463477 | no, 2008 to 2012 | 1 | 1971-01-04 to 2007-07-21 | not stated | no estimate | daily | needs 1,914.39 of 36.54 years |
| Entry 48 and Entry 45, low beta at a broker's leverage | Newey-West t 1.0715 and 1.2111 on the gap, before costs | no, the book's 2000 to 2007 | 5 | S&P 500 members before 1999-11-24 | not stated. The book's premise is that low beta earns a higher Sharpe ratio | no estimate | one month, 12 a year | needs 127.51 of 42.72 years at the higher t |
| Entry 4, risk parity against 60/40 | 60/40 at 0.4111, levered risk parity at 0.1942 | mostly after Qian's 1983 to 2004 sample | 13 | none, Entries 3 and 4 load SPY and AGG starts in 2003 | not stated | no estimate | constant weights, daily | no unloaded span |
| Entry 14, the momentum factor | plain t 0.4505 | no | 2 | S&P 500 members before 1999-11-24 | not stated | no estimate | one month | needs 921.53 of 42.72 years |
| Entry 7, Example 7.6 on IJR survivors | mean January 0.0098 after costs, t 1.15 before costs over 18 Januaries | after the book, but survivor-only | in Entry 7's 32 | the S&P 600 from its 1994-10-28 launch to 2004-01-14 | not stated | no estimate | one month a year | needs 368.03 of 9.21 years |
| Entry 7, Example 7.7 on Chan's file | −0.1243 | no | in Entry 7's 32 | S&P 500 members before 1999-11-24 | not stated | no estimate | one month | negative |
| Entry 35, VX calendar spread S | −0.563912 | no | in Entry 35's 10 | as Entry 35 B3 | not stated | no estimate | pairs held at least 63 days | negative |
| Entry 38, long GLD and short gold futures | −0.066564 over a 2 percent bill | no | 5 | none, as Entry 26 | the book: the roll return less GLD's financing, "close to zero" | no estimate | held through the window | negative |
| Entry 9, the survivorship toy | a one-year return from printed tables | no | 5 | not applicable | not applicable | not applicable | one year | a toy, not a strategy |
| Entry 3, Kelly leverage on buy-and-hold SPY | SPY at 0.4313 over a 4 percent rate | no | 6 | not applicable | the equity premium | not applicable | buy and hold | a benchmark, not a strategy |

Entries 1, 2, 5, 6, 15, 20, 27, 29, 42 and 43 measure no strategy return. They
compute stationarity tests, simulations, roll-return estimates and leverage
arithmetic, and count no variants.

### The sibling's other searches

**Table:** The sibling's other searches

| Search | 1. The best figure | 2. Out of sample? | 3. Variants | 4. Span no search loaded | 5. Who pays | 6. Capacity | 7. Holding | Stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Covered call in R-multiples | daily t +1.25 at most, with no hedge cost (`docs/explorations.md:680`, `:699`) | no | 42 with the coda | as the volatility premium | not stated | not stated | 30 days | needs 268.41 of 2.97 years |
| Gap G, portfolio combinations | t 1.54 against its better leg's 2.47, and 1.01 against 2.56 (`docs/explorations.md:403-410`) | no | inside Gap E, G and the exits' 16 | as above | not stated | not stated | 30 days | needs 176.84 of 2.97 years |
| QQQ one-day wheel | negative on all 48 cells. The hedged companion's +2.40 charges the hedge nothing (`docs/explorations.md:922-933`, `:978-988`) | no | 30 | not worked out | not stated | not stated | one day, about 124 sales a year | negative, and the companion is not screened |
| Factor panel, 63 information coefficients | Newey-West \|t\| 1.52, with no cost and on a coefficient rather than a return (`docs/factor_real_panel.md:44-45`) | no | 63 | not assessed | not stated | not stated | one day | below t\* before costs |
| Proxy covered call | Newey-West t +0.46 on simulated chains (`README.md:50-52`) | walk-forward only | 36 | not applicable | not stated | not stated | about 18 calls a year | below t\* |
| Support and resistance catalog | 0 of 384 cells beat random entry (`docs/explorations.md:1095-1107`) | no | 384 | not assessed | not stated | not stated | by horizon | no edge |
| Cup-and-handle scan | below the random null at every horizon (`docs/explorations.md:1503-1510`) | no | 12 | not assessed | not stated | not stated | by horizon | no edge |
| Exit and sizing studies, random-entry replication | expectancy in R rather than a t. The best is +0.0011R pooled over 195,900 trades (`docs/explorations.md:488-501`) | no | inside the 16, and 3 | not assessed | not stated | not stated | a median of about 40 days | no t to test |

## The registration screen

A holdout can pass only if the years it covers are enough for the row's Sharpe
ratio to reach t\*. Held exactly, a Sharpe ratio S reaches t\* after
(t\* / S)² years, and a t of t measured over Y years reaches it after
Y × (t\* / t)² years. `TestTheScreen` screens every positive row this way
except six kinds.

1. A row another row of the same search dominates, with a lower figure on the
   same span. That covers the structure campaign and the LLM proposer under the
   generative cell, Entry 37 under Entry 33, the SPY legs of the straddle and
   put wing under their IWM legs, and Gap G's 1.01 under its 1.54.
2. A figure that is not a return, or has no t: the factor panel's coefficient,
   and the exit, sizing and random-entry studies' expectancy in R.
3. A figure from simulated rather than traded prices, the proxy covered call.
4. A row that fails on cost by arithmetic, the volume-profile reversal.
5. The QQQ wheel's hedged companion, whose hedge is charged nothing and whose
   unloaded span has not been worked out.
6. A row with no unloaded span, which the tables mark "none" or "not
   applicable": Entries 3, 4, 9, 21, 24, 26, 39 and 52, and the sibling's
   real-chain covered call.

Entry 46's eight middle runs are not listed either. Four of them were charged,
and each keeps less than run B1. The four that read the owner's archive were not
charged.

Each Sharpe ratio is after 5 bp a side where one is pinned, and before costs
otherwise. The years needed and the last column are at t\* = 5.200.

**Table:** The registration screen, row by row

| Row | Sharpe | After costs? | Years available | Years needed | Stands |
| --- | --- | --- | --- | --- | --- |
| Entry 10, rule A at the open | 1.3997 | yes | 4.00 | 13.80 | short |
| Entry 10, rule A without the fill | 1.0335 | yes | 4.00 | 25.32 | short |
| Entry 10, third step from rule B to rule A | 1.0314 | yes | 4.00 | 25.42 | short |
| Entry 10, second step | 1.0307 | yes | 4.00 | 25.45 | short |
| Entry 10, first step | 1.0149 | yes | 4.00 | 26.25 | short |
| Entry 10, rule B at the open | 0.8293 | yes | 4.00 | 39.32 | short |
| Entry 50, S&P 400 at the open | 0.4884 | yes | 11.87 | 113.36 | short |
| Entry 19, row 10 | 0.3797 | yes | 4.00 | 187.55 | short |
| Entry 44, S&P 600 at the open | 2.0257 | yes | 0.18 | 6.59 | short |
| Entry 50, rebuilt S&P 600 at the open | 1.6903 | yes | 0.18 | 9.46 | short |
| Entry 19, Example 4.4 | 2.5806 | yes | 4.00 | 4.06 | short, on its published record |
| Entry 32, Kalman EWA and EWC | 1.4971 | yes | 14.85 | 12.06 | reaches |
| Entry 36, TU on the roll | 1.0647 | yes | 14.13 | 23.85 | short |
| Entry 18, short on gap | 1.6175 | yes | 42.72 | 10.34 | reaches, if opening prices do |
| Entry 46, drift run B1 | 0.9237 | yes | 42.72 | 31.69 | reaches, if opening prices and earnings times do |
| Entry 25, AUD.USD and CAD.USD | 1.0457 | yes | 23.60 | 24.73 | short |
| Entry 18, buy on gap | 1.3359 | yes | 42.72 | 15.15 | reaches, if opening prices do |
| Entry 12, drift | 0.8905 | yes | 42.72 | 34.10 | reaches, if opening prices and earnings times do |
| Entry 35, VX B3 | 1.1352 | yes | 14.57 | 20.98 | short |
| Entry 40, FSTX | 0.7868 | yes | 20.41 | 43.68 | short |
| Entry 47, buy on gap under VIX | 0.4898 | yes | 9.89 | 112.71 | short |
| Entry 28, VX against ES | 1.2937 | yes | 14.57 | 16.16 | short |
| Entry 23, EWA, EWC and IGE | 0.9766 | yes | 18.98 | 28.35 | short |
| Entry 46, drift run A_U | 0.5759 | yes | 42.72 | 81.53 | short |
| Entry 34, CL calendar spread | 0.8667 | yes | 17.72 | 36.00 | short |
| Entry 19, Example 4.3 | 1.259478 | no | 4.00 | 17.05 | short |
| Entry 31, CL | 1.100368 | no | 17.72 | 22.33 | short |
| Entry 33, TU momentum | 1.041462 | no | 14.13 | 24.93 | short |
| Entry 41, VX on the roll | 1.030894 | no | 14.57 | 25.44 | short |
| Entry 11, natural gas | 1.0008 | no | 6.20 | 27.00 | short |
| Entry 11, gasoline | 0.7764 | no | 11.72 | 44.86 | short |
| Sibling, generative 0.05Δ call | 0.688 | no | 2.97 | 57.12 | short |
| Entry 13, PCA factor model | 0.5787 | no | 9.21 | 80.74 | short |
| Entry 30, AUD.CAD | 0.5418018005 | no | 23.60 | 92.11 | short |
| Entry 22, USD.CAD | 0.1188463477 | no | 36.54 | 1,914.39 | short |

The rows pinned as a t, each in `TestTheScreen::test_each_row_pinned_as_a_t`, are all short. The nearest is Entry 48 at its second borrowing ceiling, which needs 127.51 of 42.72 years.

Four things bound the "years available" column.

1. **The S&P 500 spans are upper bounds.** Norgate sells point-in-time S&P 500
   membership with delisted stocks from March 1957
   ([its content table](https://norgatedata.com/data-content-tables.php)). Until
   2026-12-28 this ranking used 1967, from a forum post.
   The reversal rows keep only 1991 to 1994, and Entries 12, 18 and 46
   keep 1957 to 1999-11-23. All three trade at the open, and
   [no source is shown to hold true opens before June 1992](#how-far-back-true-opening-prices-go)
   that an individual can buy.
2. **The S&P 600 span is partly held and partly to be bought.** The Alpha
   Vantage `sp600` cross-section holds 1999-11-01 onward, survivors only.
   Entry 50 reads it whole and cuts it to 2006, and no run has computed a
   statistic on its years before 2004. No vendor has been found for 1994-10-28
   to 1999-10-31 with point-in-time members and opens. The reversal rows keep
   only 1994-10-28 to 1994-12-31.
3. **CL's early span assumes 12-month spreads.** NYMEX crude oil futures began
   on 1983-03-30, and whether contracts a year apart traded before 1986 is not
   checked.
4. **Several start dates come from outside this repository.** No file here
   records the launches of EWA, EWC, IGE, IWM, FSTX, CL, VX, natural gas
   futures, NVDA's listing, SPY's options, the S&P 600 or the S&P 400, nor the
   Australian dollar's float on 1983-12-12 or FRED's 1971 start for daily US
   dollar rates. IWM's span starts at the fund's launch, so its options' years
   are an upper bound.

### What each record and vendor leaves

The owner ruled that years inside a rule's published record do not count. One
test decides what counts here: a study counts when it trades the same signal by
the same rule. A study of a different rule on the same effect does not, and the
table says what would change if it did.

**Table:** The published records found, and what each one leaves

| Row | A study of the same rule | A study of a different rule on the same effect |
| --- | --- | --- |
| Entry 19, Example 4.4 | Jegadeesh and Titman trade Lo and MacKinlay's weights weekly over 1963 to 1990 ([working paper](https://escholarship.org/uc/item/3qk5r820), section III). That leaves 1991 to 1994, 4.00 of the 4.06 years needed | not needed, since the row falls |
| Entry 18, both sides | none found before 1999 | three studies of price reversals on the NYSE lie inside 1982 to 1989: [Stoll and Whaley](https://rpc.cfainstitute.org/sites/default/files/-/media/documents/book/rf-publication/1990/rf-v1990-n5-4429-pdf.pdf) on 1982 to 1986, Gosnell on 1983 to 1985, and Fabozzi and others on 1989. Dropping all eight years leaves 34.72, which is enough for both sides at 5 bp if opening prices reach back far enough. The short side then needs them from July 1981 and the buy side from September 1976 |
| Entries 12 and 46, drift | none found, and none searched for beyond Bernard and Thomas | Bernard and Thomas cover 1974 to 1986, as [Wikipedia's article](https://en.wikipedia.org/wiki/Post%E2%80%93earnings-announcement_drift) gives it. Dropping those years leaves 29.72, and both rows fall |
| Entry 32, the Kalman hedge | two write-ups that run past 2012. [One posted in 2018](https://letianzj.github.io/kalman-filter-pairs-trading.html) plots 2010 to 2018 and gives no exact start or end. [The other](https://medium.com/analytics-vidhya/implementing-a-simple-mean-reverting-pairs-trading-algorithm-in-the-quantconnect-platform-part-1-6f39c99e1233), whose page could not be opened, covers 2012 to 2021 by a search result. Dropping 2012-04-10 to 2021 leaves 14.85 years, and it needs 12.06 | Schizas, Thomakos and Wang trade pairs among 22 country funds over 1996 to 2009, as [Quantpedia](https://quantpedia.com/strategies/pairs-trading-with-country-etfs) gives it. Dropping those years as well leaves 4.74, and the row falls |

**The leader does not depend on that test.** Read the wider way, the drift rows
and Entry 32 fall, and Entry 18 keeps its place.

**Some results on unread years were seen in passing.** Search results described
what Stoll and Whaley and the other NYSE studies found, that early moves tend to
reverse, and how the EWA and EWC pair did in part of 2012 to 2021. No figure from
there is used here. The monograph was opened later, to find where its opening prices
came from. The reading on costs also met
[Harris's finding](https://ideas.repec.org/a/cup/jfinqa/v24y1989i01p29-45_01.html)
that the day's last trade on the NYSE tended to rise. A registration should say so,
and dropping 1982 to 1989 is the stricter choice for Entry 18.

**Table:** Who sells what the five rows need, read on 2026-12-28

| Source | What it holds | Price | Terms that matter |
| --- | --- | --- | --- |
| [Norgate Diamond](https://norgatedata.com/stockmarketpackages.php) | US stocks from 1950 with delisted ones, and S&P 500 members from March 1957. An open field, with no word on when true opens start | 433.13 dollars for six months, 787.50 for a year | [the data must be deleted](https://norgatedata.com/faq.php) when the subscription ends, and personal AI accounts must not be used with it |
| [Kibot](https://www.kibot.com/) | daily bars from 1962 with an open field. [Some delisted stocks are missing](https://www.kibot.com/faq.html), and no index membership is described | from 19 dollars for a custom daily order, and [free daily bars](https://www.kibot.com/free-historical-intraday-data.html) through a guest account | [the files are kept for good](https://www.kibot.com/license.html), AI tools are allowed, and price tables may not be published |
| [ISSM](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/issm/) | every NYSE and AMEX trade from 1983 to 1992 | not listed | every [account type](https://wrds-www.wharton.upenn.edu/pages/about/wrds-account-types/) belongs to an institution |
| [Alpha Vantage](https://www.alphavantage.co/premium/) | [one-minute bars](https://www.alphavantage.co/documentation/) from January 2000 | from 49.99 dollars a month | long daily history needs the paid plan too |
| [Tiingo](https://www.tiingo.com/about/pricing) | more than 30 years of daily bars, by its page. Whether EWA and EWC reach 1996 is not checked | free for up to 500 symbols a month, or 30 dollars a month | internal use only |

EWA and EWC both began on 1996-03-12, by
[iShares' page for EWA](https://www.ishares.com/us/products/239607/ishares-msci-australia-etf)
and [for EWC](https://www.ishares.com/us/products/239615/ishares-msci-canada-etf),
and the years here count from 1996-03-18, taken as their first trading day.

These prices, terms and dates are the vendors' own statements, and no test pins
them. The dates of the price steps, the ban on shorting and the fixed commissions
are not pinned either, and neither are the spreads and commissions quoted below.

### How far back true opening prices go

A true open is the price of the day's first trade. **No source that an individual
can buy is shown to hold them before June 1992.** The academic file has a gap there,
and one vendor claims real opens from 1985.

**Table:** Sources of opening prices before June 1992, read on 2026-12-28

| Source | What it says about opens | Kind of evidence |
| --- | --- | --- |
| CRSP | opens after June 15, 1992, and for NYSE stocks from December 1925 to June 1962. That is the gap this ranking had only second-hand | primary: CRSP's file guide, as [IIM Indore reproduces it](https://iimidr.ac.in/wp-content/uploads/2025/10/User-Guide-CRSP.pdf) under `DlyOpen` |
| Norgate | [the open is the first trade reported from any venue](https://norgatedata.com/data-package-faq.php), with no word on when true opens begin. In 2006 [Richard Dale of Norgate](https://forum.metastock.com/posts/m148207-Opening-vs-Closing-prior-to-1991) wrote that a sister product had opens back to 1985 that do not repeat the previous close. He gave two IBM days, one of them dated a Saturday | primary for the definition, a staff member's forum post for 1985 |
| Kibot | [daily bars from 1962](https://www.kibot.com/support.aspx), some delisted stocks missing, nothing on early opens | primary, silent on the question |
| CSI Data | [US stocks since 1962](https://www.csidata.com/?page_id=136), on its page for commercial buyers. [Individual plans](https://www.csidata.com/?page_id=450) give 5 to 30 years, with more history and delisted stocks at extra cost and no price shown. Nothing on early opens | primary, silent |
| Tiingo and EODHD | [both](https://www.tiingo.com/products/end-of-day-stock-price-data) [start in 1962](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes), nothing on early opens | primary, silent |
| Fitch's trade file | the opening trade's time, price and volume for each NYSE common stock, 1982 to 1986, as [Stoll and Whaley](https://rpc.cfainstitute.org/sites/default/files/-/media/documents/book/rf-publication/1990/rf-v1990-n5-4429-pdf.pdf) used it | second-hand, and no seller found |
| ISSM | every NYSE and AMEX trade from 1983 to 1992. [Its page](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/issm/) names someone to ask about prices, and does not say whether an individual can buy it | primary |
| NYSE's own file (TAQ), Tick Data, Sharadar | start in [1993](https://www.nyse.com/publicdocs/nyse/data/NYSE_Historical_Market_Data_Pricing.pdf), [1993](https://tickdata.com/product/us-equities) and [1997](https://sharadar.com/prices) | primary, too late |

Fitch and ISSM show that true opens were recorded from 1982 on. The forum thread shows how a vendor's file can hide a gap: a user's file from an unnamed vendor gave IBM an open equal to a close on every
day before November 1991. Nothing useful was found for First Rate Data, Global
Financial Data, Yahoo, Stooq, Datastream or Compustat, and whether newspapers of the
time printed opens is not settled.

**What it means for the years.** Opens from June 1992 leave 7.44 years, and at 5.200 no row
here qualifies on that. Opens from 1985-01-31, the date of Norgate's example, would
leave 14.81, enough at 5.200 for the short side at 5 bp a side and for no other row.
Dropping the years of the reversal studies as well leaves 9.89, which is not enough at
5.200. At 2.77 both sides of Entry 18's gap rule have enough years on opens from June 1992
alone.

### The owner's rulings

The owner ruled on three questions on 2026-10-28. Each decides rows, and the
method's text did not settle it.

1. **A span inside a rule's published record does not count.** Lo and
   MacKinlay published the contrarian weighting on weekly CRSP returns from
   1962-07-06 to 1987-12-31 ([NBER working paper 2977](https://www.nber.org/system/files/working_papers/w2977/w2977.pdf), section 2). Khandani and Lo ran it on daily
   returns of US stocks from January 1995 to August 2007 ([the paper's page](https://web.mit.edu/%7Ealo/www/Papers/august07.html)), reporting it
   at its strongest early and decaying towards 2007, and the first book quotes
   their 2006 figure of 4.47. Jegadeesh and Titman's sample, 1963 to 1990, was
   added on 2026-12-28. So the reversal rows keep only the years outside all
   three samples.
   - The S&P 500 keeps 1991 to 1994, 4.00 years.
   - The S&P 600 keeps 1994-10-28 to 1994-12-31, 0.18 years.
   - The S&P 400 keeps its 1991 launch to 1994, and 2007-09 to 2015, 11.87
     years.

   Before the ruling, Entry 44 had 9.21 years and Entry 10 had 32.89 as counted then, each
   enough. Now none of the six rows has the years it needs, which
   `TestTheScreen::test_the_published_record_leaves_the_reversal_rows_too_few_years`
   pins. This ranking reads the ruling as also covering Open Source Asset
   Pricing's published series, which leaves Entry 52 no span, because Open
   Source Asset Pricing publishes `MomSeasonShort`'s returns from 1927. The
   ruling applies to every rule. A row the screen fails anyway was not checked.
2. **A file read whole, with no statistic computed, does not spend its other
   years.** That was this ranking's reading, taken from Entry 51's registered
   holdout, and it stands. It had decided Entry 44, which ruling 1 removes.
3. **Separate unloaded spans join into one holdout.** That was this ranking's
   reading too. It decided that Entry 34 was worth charging. Before costs its 14.13
   years after 2012 fell short of the 16.55 it needed and its 17.72 joined years
   did not. After costs neither is enough, which
   `TestTheScreen::test_the_cl_row_turned_on_joining_spans` pins. It decides
   Entry 32 now, whose years lie on both sides of the span it read.

The owner also approved, on 2026-10-28, how
[issue 777](https://github.com/l3a0/quantitative-trading/issues/777) chooses
among rows that qualify. It registers the one with the largest ratio of years
available to years needed, which is the square of how far the row's expected t
on its holdout clears t\*. This ranking proposed that rule after the rows were
seen, and the owner's approval is what lets it stand.

On 2026-12-28 the owner ruled on what the next strategy has to fit, with "don't
look for fit. the platform should be extended to suit the strategy". So whether
[l3a0/ithildin-runtime](https://github.com/l3a0/ithildin-runtime) can trade a row
today neither drops it nor moves it
([the ruling](https://github.com/l3a0/quantitative-trading/issues/777#issuecomment-8156375900)).

Also on 2026-12-28 the owner ruled on the pass mark
([the ruling](https://github.com/l3a0/quantitative-trading/issues/852#issuecomment-8165073629)).
**A rule's one test on unread years is judged by the number of such tests, not by every
variant ever tried.** The question was "Judge a rule's one test on unread years by how many
such tests have run, not all variants tried?", and the answer was "Yes, count tests". Four
things follow.

1. The mark is t\* = Φ⁻¹(1 − 0.02275 / n), where n counts the tests run and the test itself.
   It rises with each further test.
2. A figure on years already searched keeps t\* = 5.200.
3. The ruling came before any price was loaded for the next test, and it holds for every
   later one.
4. It registers no rule and approves no purchase of data.

[Search for a new rule](rule-search.md#the-mark-for-one-test-on-unread-years) gives the case
for the change and the case against it.

### The tests in the count

**Seven tests have run, so the next is the eighth and its mark is 2.77.** The owner was told
the next would be the tenth, with a mark of 2.84, and ruled that this list settles the
number. The list gives a lower count, and so a mark that is slightly easier to pass.

The ten were the eight [rows first listed as holdouts](#rows-first-listed-as-holdouts),
`chan_bollinger` and the next test. Three of those rows drop out below. The sibling's put
credit spread, which that table leaves out, comes in.

A test counts when all of these hold.

1. Its rule, its years and what would pass were written down before it ran, as a test that
   decides something rather than an exploration.
2. It ran, or it has joined the table below.
3. Its years are not the ones its rule was found on, here or in the studies behind it. Years
   that something else had already read still count, because a doubtful case counts.
4. It could have passed by its own registration.

A registration counts once, however many instruments or side figures it reports. It names
the one result that decides a pass before it runs. Where any of several results could pass
it, each of them counts as a test.

**Being in this list does not earn a test the lower mark.** The list takes in doubtful cases
because each one raises the mark. A test is judged at the lower mark only when all of these
hold.

1. No search had loaded any of its years, and none of them is inside the rule's published
   record.
2. Before it loaded any of them, its registration wrote down the rule, the years and the one
   result that decides a pass.
3. It is the rule's one test. A second test of the same rule does not qualify, even on other
   unread years.
4. The result is a t after costs, and the registration wrote down those costs first.

A second test of a rule that meets the other three is judged at 5.200. A figure that misses any
of the other three cannot pass, whatever its t.

**A test takes its number by joining this table on `main` before it loads any of its years.** It
keeps that number, and it stays in the table whatever its result. That holds in this repository,
the sibling and the platform. So of two tests waiting, the first to join is the eighth, and the
other is the ninth, at 2.80.

The ruling speaks of a rule's one test on unread years and of the number of such tests run.
What else a test needs, and when it takes its number, comes from the rules of
[the pass mark](#the-pass-mark) or is this document's own reading.

**Table:** The seven tests that count

| Test | Where it was written down | Years tested | Result |
| --- | --- | --- | --- |
| Example 7.6, the January effect in small stocks | [issue 329](https://github.com/l3a0/quantitative-trading/issues/329) | Januaries of 2009 to 2026 | t between −4.96 and 3.70 before costs, so undecided |
| Example 7.7, S&P 500 stocks that did best in the same month a year before | [issue 336](https://github.com/l3a0/quantitative-trading/issues/336) | 2009-01 to 2026-09 | t −0.11 before costs |
| Entry 49, levered low beta against high beta | [issue 526](https://github.com/l3a0/quantitative-trading/issues/526) | 2009-01 to 2026-04 | t −0.4974 before costs |
| Entry 51, Example 2.5 on USD/CAD | [issue 607](https://github.com/l3a0/quantitative-trading/issues/607) | 2012-03-29 to 2026-10-12 | t 0.2670 before costs. It met its own bar, a profit above zero |
| Sibling, selling puts on SPY and IWM | [its registration](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/prereg_vol_premium.md) | 2010-12-01 to 2026-06-05 | t 0.09 and 0.91 at 0.5 bp |
| Sibling, selling put credit spreads on SPY and IWM | [its registration](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/prereg_put_credit_spread.md) | 2014-12-01 to 2026-05-29 | t −2.26 and −2.51 at 0.5 bp |
| `chan_bollinger`, the platform's first strategy | [l3a0/ithildin-runtime issue 922](https://github.com/l3a0/ithildin-runtime/issues/922) | 2012-04-10 to 2026-09-03 | Sharpe ratio 0.08 against a bar of 0.40 |

**Doubtful cases are in the list, because a doubtful case counts.** Something had already read
years that several of these tests ran on. The clearest is `chan_bollinger`. Parts of its
years had been read 23 times before, so
[its record](https://github.com/l3a0/ithildin-runtime/issues/922) calls the result in-sample.
The count of ten the owner was told included it.

Each of these was left out.

- **The sibling's straddle.** It is a side figure of the put registration, which puts it under
  [results "reported, never promoted"](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/prereg_vol_premium.md). So it could not pass by
  itself.
- **The sibling's volume-profile study.** Its holdout of 2022 to 2026 printed a t of 9 across
  915 stocks, and
  [its log](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/explorations.md) calls it "Exploratory, not a registered verdict", too
  small to pay its costs. The NVDA continuation is part of the same study, and the search that
  suggested it had already read its years.
- **The sibling's plans that were frozen before they ran and labelled exploratory.** Examples are
  [the cup and handle](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/cup_handle_scan_plan.md),
  [the QQQ wheel on one-day options](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/qqq_wheel_1dte_plan.md) and
  [Tharp's support and resistance](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/tharp_sr_replication_plan.md). Each plan says a good
  result earns at most a proposal to test further.
- **The sibling's trend gate.** [It stopped at a first stage](https://github.com/l3a0/trading-strategies/blob/7a26498/docs/trend_gate_results.md) that
  ran on records already studied. That stage could end the test and could not pass it, and the
  second stage never ran.
- **Example 7.6 on today's members only.**
  [Issue 333](https://github.com/l3a0/quantitative-trading/issues/333) fixed its rule, years
  and bar first and ran it on the Januaries of Example 7.6's test. It also said that a high
  result "gives no verdict", because leaving out dead companies could produce one.
- **[Entry 45](replication-log.md#entry-45-a-levered-low-beta-portfolio-against-an-unlevered-high-beta-one-chans-quantitative-trading).**
  It was registered on 2000 to 2007, and
  [its registration](https://github.com/l3a0/quantitative-trading/issues/275) says those years
  are no holdout for the claim, because the samples of the low-beta literature cover them.
- **A second holdout that [issue 607](https://github.com/l3a0/quantitative-trading/issues/607) also registered.** It moved to
  [issue 608](https://github.com/l3a0/quantitative-trading/issues/608) and has not run.
- **Conditional Parameter Optimization on daily closes.** The owner declined
  [issue 278](https://github.com/l3a0/quantitative-trading/issues/278), so it never ran.

**Other ways of counting give other marks.** These are examples, not limits.

**Table:** The next test's mark, by what is counted

| What is counted | The next test | Its mark |
| --- | --- | --- |
| All but `chan_bollinger` | seventh | 2.72 |
| The list above | eighth | 2.77 |
| The list, with SPY and IWM apart in the sibling's two tests | tenth | 2.84 |
| The list, with NVDA, the trend gate and [issue 333](https://github.com/l3a0/quantitative-trading/issues/333) | eleventh | 2.87 |

The mark is 3.05 at a twentieth test and 3.32 at a fiftieth.

**The price is a higher chance of a false pass.** A worthless rule passes the eighth test about
once in 350, against once in about ten million at 5.200. Those chances add up with each test
and have no ceiling. The eighth to the fiftieth together add about 4 in 100.

Set beside the new mark for comparison, none of the seven passes. Only one figure is above
2.77, the high bound of 3.70 on Example 7.6, and it is before costs with a low bound of −4.96
beside it.

### What the new mark changes here

**Eighteen rows of [the screen](#the-registration-screen) now show enough unread years for a
one-time test, where five did.** The bar is lower, so each row needs fewer years. Fifteen of
them do so after costs, as the five did. One more row, which has a pinned t and no Sharpe
ratio, also has the years before costs. It is Entry 48 at its second borrowing ceiling, which
needs 36.06 of 42.72 years.

**Fourteen of the eighteen keep enough years if opening prices start in June 1992.** Seven rows
trade US stocks at the open, and
[no source is shown to hold true opens before then](#how-far-back-true-opening-prices-go) that
an individual can buy. The last column counts only the later years for those seven.

The order says what to read first. Testing any row, or buying its data, still needs the owner's
ruling on that row, and the owner has already dropped the first.

**Table:** The rows of the screen with enough unread years at 2.77, in the owner's order

| Row | Sharpe | After costs? | Years available | Years needed at 2.77 | Ratio | Ratio with opens from June 1992 |
| --- | --- | --- | --- | --- | --- | --- |
| Entry 18, short on gap | 1.6175 | yes | 42.72 | 2.92 | 14.62 | 2.55 |
| Entry 18, buy on gap | 1.3359 | yes | 42.72 | 4.28 | 9.97 | 1.74 |
| Entry 46, drift run B1 | 0.9237 | yes | 42.72 | 8.96 | 4.77 | 0.83 |
| Entry 12, drift | 0.8905 | yes | 42.72 | 9.64 | 4.43 | 0.77 |
| Entry 32, Kalman EWA and EWC | 1.4971 | yes | 14.85 | 3.41 | 4.35 | same |
| Entry 19, Example 4.4 | 2.5806 | yes | 4.00 | 1.15 | 3.48 | 2.22 |
| Entry 25, AUD.USD and CAD.USD | 1.0457 | yes | 23.60 | 6.99 | 3.38 | same |
| Entry 28, VX against ES | 1.2937 | yes | 14.57 | 4.57 | 3.19 | same |
| Entry 31, CL | 1.100368 | no | 17.72 | 6.32 | 2.81 | same |
| Entry 35, VX B3 | 1.1352 | yes | 14.57 | 5.93 | 2.46 | same |
| Entry 23, EWA, EWC and IGE | 0.9766 | yes | 18.98 | 8.02 | 2.37 | same |
| Entry 36, TU on the roll | 1.0647 | yes | 14.13 | 6.75 | 2.09 | same |
| Entry 41, VX on the roll | 1.030894 | no | 14.57 | 7.20 | 2.03 | same |
| Entry 33, TU momentum | 1.041462 | no | 14.13 | 7.05 | 2.00 | same |
| Entry 46, drift run A_U | 0.5759 | yes | 42.72 | 23.06 | 1.85 | 0.32 |
| Entry 34, CL calendar spread | 0.8667 | yes | 17.72 | 10.18 | 1.74 | same |
| Entry 40, FSTX | 0.7868 | yes | 20.41 | 12.35 | 1.65 | same |
| Entry 10, rule A at the open | 1.3997 | yes | 4.00 | 3.90 | 1.02 | 0.65 |

**Enough years is not a reason to test a row, and none is recommended here.** Every ratio above
is in-sample, and holding it exactly is the generous case. A ratio of 1 means a rule passes half
the time if its Sharpe ratio holds. If the Sharpe ratio halved, even odds would take a ratio of
4, and none of the thirteen rows that are new here has it.

1. **The main arguments against the first five do not depend on the mark.** The gap rules
   lose money at the 66 bp individuals paid in 1991 to 1996. The drift rows lose money on the
   spread alone while prices moved in eighths of a dollar, until June 1997. Entry 32 loses its
   edge one close later and loses from 2010 on.
2. **Two smaller arguments do fall.** Opens from June 1992 now leave both gap rules enough
   years. Entry 32's 9.98 years of decimal prices are enough too, since it now needs 3.41.
3. **The other thirteen have been screened on years and little else.** Nobody has read, row
   by row, what their unread years cost to trade or whether their data can be bought. Years
   inside a rule's published record do not count, and only Entries 10 and 19 had theirs cut
   for that. So the years of the other eleven are upper bounds.
   [Issue 855](https://github.com/l3a0/quantitative-trading/issues/855) reads them.
4. **One or two of those thirteen stand ahead of the closed-end fund rule.** That rule, the first
   in [the search for a new rule](rule-search.md#what-comes-next), has 3.3 times the years it
   needs at a middle guess of its costs. Entry 25 has 3.38. Entry 19's Example 4.4 has 3.48 only
   if its opens reach back to 1991, and 2.22 if they start in June 1992.

Odds, years needed, cutoff dates and break-even costs elsewhere in this document are at 5.200.
At 2.77 the short side of Entry 18 would have even odds up to a commission of about 21 bp a side
with opens from May 1975, where 5.200 allows under 9. The 21 is read off a straight line between
the ratios at 12 and 66 bp. Entry 32's holdout would pass almost surely if 1.4971 held exactly,
and 55 times in 100 at half of it.

## The recommendation

**Do not buy data for the short side of Entry 18, and look for a new rule.** The owner
dropped the row on 2026-12-28
([the ruling](https://github.com/l3a0/quantitative-trading/issues/777#issuecomment-8160147657)),
so no data is bought for it and no test of it is registered.
[Issue 848](https://github.com/l3a0/quantitative-trading/issues/848) searched for the
new rule, and [Search for a new rule](rule-search.md) records what it found.

The number that decides it is the commission. Even with opens back to May 1975 and an
exit that pays no spread, the short side has even odds at 5.200 only if a trade cost less than
9 bp a side in commission, and at the new mark of 2.77 only up to about 21. The individuals measured in 1991 to 1996 paid 66 to 77.

One reading keeps the row alive. Charge the unread years 5 bp a side, as the ranking
charges every row, and ask only whether the pattern existed. If the ratio held
exactly, the odds are then 85 in 100 with opens from 1985, or 46 without the years of
the reversal studies. At half the ratio the 85 becomes 2. The case against is what a pass would mean. A pattern that cost more to trade than it
earned could last because nobody could profit from it, so a pass would not show that
it lasts once trading is cheap.

### What the unread years cost to trade

The ranking charges 5 bp a side, as the owner approved, and most of the unread
years cost more. US shares moved in eighths of a dollar
[until June 1997](https://ideas.repec.org/a/eee/jfinec/v59y2001i2p253-278.html)
and then in sixteenths until decimal prices came in on 2001-01-29. A trade that
crosses the narrowest possible spread pays half of one step.

**An order to buy at the close paid no spread against the closing price, on the NYSE
from August 1990.** Such an order was a market order to be filled
[in its entirety at the closing price](https://pages.stern.nyu.edu/jhasbrou/Research/Working%20Papers/NYSE.PDF)
(Hasbrouck, Sofianos and Sosebee, section 14, quoting NYSE Rule 13). An excess of
buyers was filled at the offer, and that fill set the closing price for everyone. No
size limit was found.

- The procedure began in September 1986, for about fifty large stocks on expiration
  days. It reached ordinary days on 3 August 1990, and the paper names no limit on
  which stocks that covered.
- Before that, by the same paper, these orders were filled against waiting orders
  instead. What a small buyer then paid against the closing price was not found, so
  half a spread is the safe assumption.
- Nasdaq had [no official closing price until April 2003](https://www.govinfo.gov/content/pkg/FR-2003-04-17/pdf/03-9476.pdf),
  so its few index members had no such order.

**For a small order, the commission cost more than half the spread.** The ranking had
left commissions out. Each figure below covers the years and trades its source did, not
the whole period.

**Table:** What one side of a trade cost, by period

| Years | Half the quoted spread, large NYSE stocks | Commission an individual paid, any stock |
| --- | --- | --- |
| May 1975 to 1983 | not found for these years alone. About 30 bp on Dow stocks in the 1980s, when their spreads were [near 0.60 percent](https://business.columbia.edu/sites/default/files-efs/pubfiles/4048/A%20century%20of%20Market%20Liquidity%20and%20Trading%20Costs.pdf) (Jones, pages 5 and 6) | not found. The average over all NYSE trades was 90 bp in 1974 and then halved every seven or eight years (Jones, page 9) |
| 1983 to 1992 | [30 bp](https://www.bauer.uh.edu/rsusmel/phd/lot_1999RFS.pdf) for the largest tenth of stocks in 1988 to 1990 (Lesmond, Ogden and Trzcinka, table 1) | 80 to 210 bp: 25 to 64 dollars on 100 shares at 30 dollars in 1984, by a [newspaper](https://csmonitor.com/1984/0316/031612.html) seen only as a search result |
| 1992 to June 1997 | [9 cents a share](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr207.pdf), measured over 1988 to June 1997 (table 1) | [77 bp to buy and 66 bp to sell](https://faculty.haas.berkeley.edu/odean/Papers%20current%20versions/Individual_Investor_Performance_Final.pdf) at one large discount broker in 1991 to 1996, weighted by trade size (Barber and Odean, table I) |
| June 1997 to January 2001 | 6 cents a share, from the same table | [7.50 to 47 dollars for 100 shares](https://pages.stern.nyu.edu/%7Ebakos/ebrokers.pdf) in the summer of 1999. That is 19 to 118 bp at 40 dollars a share, and less on a larger order where the fee was flat |

Large institutions paid less. Jones cites 20 bp for 1991 to 1993 and 12 bp for 1997,
the lowest figure found.

**The short sale itself was allowed.**
[SEC Rule 10a-1](https://www.govinfo.gov/content/pkg/CFR-2000-title17-vol3/pdf/CFR-2000-title17-vol3-sec240-10a-1.pdf)
barred a short below the last sale, or at it unless the last change in price was up. A
stock opening above the previous close passes that at its opening price, by this
reading of the text. If it then traded down, the short had to wait for a rise, so
fills would have missed some of the stocks that fell at once. Index members were
[almost always cheap to borrow](https://www.johnhcochrane.com/s/davolio_borrowing_stock_JF.pdf)
in 2000 and 2001, by D'Avolio's lender data. Whether an individual could borrow them
earlier was not found.

The next table charges the spread alone, on the prices of the span each entry
already read.

**Table:** Sharpe ratio after costs when the entry pays half of an old price step

| Row | 5 bp on both sides | Sixteenths, exit pays the same | Sixteenths, exit pays 5 bp | Eighths, exit pays the same | Eighths, exit pays 5 bp |
| --- | --- | --- | --- | --- | --- |
| Entry 18, short side | 1.6175 | 1.3341 | 1.4778 | 0.8524 | 1.2446 |
| Entry 18, buy side | 1.3359 | 1.1049 | 1.2226 | 0.6357 | 0.9984 |
| Entry 46, run B1 | 0.9237 | 0.0195 | 0.4721 | −1.6230 | −0.3759 |
| Entry 12 | 0.8905 | 0.1699 | 0.5324 | −1.1692 | −0.1407 |

Next, the case most generous to the rule: the exit pays no spread in any year,
the entry pays half a price step, and both pay a commission.

**Table:** The gap rules with an exit at the closing price, and the odds of a pass

| Row | Commission a side | Sharpe, eighths | Sharpe, sixteenths | Odds with opens from May 1975 | Odds with opens from 1985 |
| --- | --- | --- | --- | --- | --- |
| Short side | none | 1.3341 | 1.5643 | 94 in 100 | 53 in 100 |
| Short side | 12 bp, what institutions paid in 1997 | 0.8953 | 1.1381 | 26 | 5 |
| Short side | 66 bp, the lower discount-broker rate of 1991 to 1996 | −1.1829 | −0.9457 | none | none |
| Buy side | none | 1.1049 | 1.3260 | 65 | 21 |
| Buy side | 12 bp | 0.5875 | 0.8217 | 1 | none |
| Buy side | 66 bp | −1.7129 | −1.4800 | none | none |

Four things follow.

1. **The gap rules cannot count on their oldest years.** Until May 1975 the NYSE
   set a minimum commission of
   [1 to 2 percent of a trade](https://en.wikipedia.org/wiki/1975_Stock_Brokerage_Commission_Deregulation),
   by a secondary source, and the short side breaks even at 48 bp a side. Those
   years are 18.15 of the 42.72, which leaves 24.56.
2. **Commissions sink the short side even when its exit pays no spread.** With opens
   back to May 1975 it has even odds only up to a commission between 8 and 9 bp a
   side, and with opens from 1985 only below 1 bp. Through the eighths it earns
   nothing at 35 bp. No average found for those years is as low as 9 bp, and the
   individuals measured in 1991 to 1996 paid about twice 35.
3. **The buy side does worse.** It falls with the short side.
4. **Both drift rows lose money through the eighths** on the spread alone. No
   commission was charged to them.

These odds assume the ratio holds exactly and that prices swung as much in those
years as in 2006 to 2012, so they are rough. Many stocks quoted
wider than one step, which would lower them. One commission is applied to every year,
and the years before the 1990s cost more.
The prices are adjusted for later splits and dividends, which moves the charge
too. These costs were also worked out after the rows' results were seen, so using
them is a new variant that a registration has to name.

### What else argues against the leader

1. **It is this repository's reading of one sentence.** The book gives the short
   side no script. It prints a yearly return of 46 percent and a Sharpe ratio of
   1.27, and the reading gives 12.2 percent and 1.7853. Entry 18 did not
   reproduce the book here.
2. **It trades at the price it reads.** The rule needs the opening price to choose
   its stocks and assumes it sells them at that same price. Nothing here measures
   a fill a minute later.
3. **Few days carry it.** At 5 bp a side ten days earn 53 percent of the profit,
   and 2009 earns almost nothing. At half an eighth on both sides ten days earn
   92 percent, and 2009 and 2012 lose. It holds a position on 338 of 1,500 days.
4. **Its stocks survived.** They are those that were still in the index in late
   2011.

Two things count for it. At 5 bp a side no year from 2006 to 2012 loses, and
leaving out the weeks in 2008 when the SEC barred shorting financial stocks leaves
a Sharpe ratio of 1.5150. If 1.6175 held exactly, a holdout from May 1975 on would
pass almost surely at 5 bp. At half of that ratio it would pass 12 times in 100.

### What testing it at 5 bp would take

1. **Settle the cost with the owner.** Without a ruling that a holdout is charged
   5 bp, nothing below is worth doing.
2. **Settle the opens.** Ask Norgate where its opens before 1992 come from, which
   needs the owner to write. ISSM's contact could say whether an individual can buy its
   trades from 1983. Kibot's free guest login would show, on a few long-listed
   stocks, the share of days whose open is zero or repeats the previous close. Under
   the owner's second ruling, reading a file with no statistic spends no years. If
   true opens start after July 1989 the row falls at 5.200.
3. **Replay it a minute after the open, on the years already read.** One
   month of Alpha Vantage at 49.99 dollars gives one-minute bars. Write the fill
   time and the cost down first, because each setting tried is one more variant.
   An earlier check of Chan's tickers against that vendor, on daily bars of 2011
   and 2012, did not match 35 stocks behind 72 of the rule's 725 trades, and 73
   more trades are under a new ticker. Leaving out the 72 lifts the Sharpe ratio
   to 1.7805, so the replay has to count what it cannot find and compare the same
   trades with and without the delay.
4. **Register it, then run the holdout once.** Write down the rule, the span, the
   data source and the cost. Merge that before any statistic, as
   l3a0/ithildin-runtime did for its first strategy. Norgate's terms keep its data
   out of [personal AI accounts](https://norgatedata.com/faq.php), so on that
   vendor a person would have to run this step.

### What is left without it

The buy side and both drift rows fall with it, since they trade at the open too and
keep less after costs. Entry 32, the Kalman hedge, is what remains, and it is weaker
evidence.

1. **It loses its edge one close later.** Holding the same shares from the next
   day's close cuts the Sharpe ratio from 2.3612 to 0.4372 before costs and to
   −0.5120 after them.
2. **It loses from 2010 on.** After costs the ratio is 2.85, 1.43, 3.16 and 1.01 in
   2006 to 2009, then −0.30, −0.63 and −3.28 over the 67 days of 2012.
3. **It has 0.8 bp to spare.** Its span needs a ratio of 1.35, which the rule falls
   below between 5.8 and 5.9 bp a side. At 10 bp it reads 0.5673. It trades 73
   percent of its gross on an average day.
4. **Its years before 2001 had the old price steps.** If its trades pay half a
   sixteenth a side, the ratio is −0.4602. At half an eighth it is −3.9884. The
   9.98 years after them are too few at 5 bp, which needs 12.06. They are enough
   only if it trades at the narrowest spread there is. At half of one cent a side the ratio is 1.9574, which
   needs 7.06, and at half of two cents it is 1.5360, which needs 11.46.
5. **Its settings are in dollars.** The filter's two variances are fixed numbers,
   so the same returns at prices 20 percent lower read 1.2881, below 1.35. A
   vendor's dividend adjustment moves that level.

At 5 bp and exactly 1.4971 its holdout would pass about 72 times in 100 on all its
years and 32 on the decimal ones. At half of that ratio it would pass about once
on all of them. The first two points are the reason to pass it over.

### Why the next step is a new rule

**No row here is recommended for a test.** This ranking first said that
what has to change is the list of candidates, not the pass mark. The search it asked for
then found no published rule shown to reach 5.200, and the owner
[changed the mark for a one-time test](rule-search.md#the-mark-for-one-test-on-unread-years).
[Issue 855](https://github.com/l3a0/quantitative-trading/issues/855) reads the rows here that
have enough years at the new mark, and could put one of them first. A better candidate trades less often, so that cost matters
less, or has its unread years after 2001, when prices were in decimals. The price
of a new rule is the research and an unread span to test it on. More variants
barely move 5.200, and each further test on unread years raises the mark of the next.

**Table:** What each choice costs

| Choice | Data | Platform work | What it can show |
| --- | --- | --- | --- |
| Entry 18's short side at 5 bp | one message to Norgate, 49.99 dollars for the replay, then 433.13 dollars or more for the holdout | none until it passes | whether the pattern existed, and not whether anyone could have earned it |
| Entry 18's buy side | the same prices | the same, without borrowing shares | the same, at worse odds |
| Entry 32 | 49.99 dollars for a month, then daily closes from 1996 | a model that remembers its past, and two funds | whether the edge held outside 2006 to 2012, mostly in 1996 to 2006 |
| Look for a new rule | [the search's answer](rule-search.md#what-the-data-costs) | [the search's list](rule-search.md#what-the-platform-would-have-to-add) | nothing yet, because no rule found is yet worth its one test, and paper's first sample waits |

Storing any of these prices needs the owner's decision first. The design doc keeps
licensed series in the owner's archive with their hashes committed, and says
[a later series needs its own decision](design.md). Norgate's deletion term means a
result on its data could be checked again only while the subscription runs.
Whether the strategy is worth the owner's capital is a question for the owner's
board, and this ranking does not answer it.

## What the platform would have to add

This is the scope of the work that follows a pass, and it plays no part in the
ranking. It was read in l3a0/ithildin-runtime at `7e03b20e` and
[l3a0/marketlake](https://github.com/l3a0/marketlake) at `fdea963f`.

For the short side of Entry 18:

1. **A way to act on the open.** Alpaca, the current broker, documents orders for
   the opening auction and
   [rejects them after 9:28](https://docs.alpaca.markets/us/docs/orders-at-alpaca),
   before the opening price exists. So the rule either chooses on an estimate made
   before the open or sends a market order just after it. The platform can send a
   market order during the day and one for the closing auction, and none for the
   opening auction. The replay has to test whichever is chosen.
2. **Prices for about 500 stocks.** Each morning the rule reads every member's open,
   the previous high and 90 days of closes. The price store covers four tickers,
   GLD, QQQ, SPY and USO.
3. **The index's current members**, with changes on the day they happen, and splits
   for each stock. A strategy names a fixed list of tickers today, and any change
   to that list makes a new version of the strategy.
4. **A check that shares can be borrowed**, stock by stock, and a record of the fee.
5. **Cost, limit and stress records for any member.** Today a person writes them for
   each ticker.

The buy side needs the same list without the fourth item. Three things exist
already. A strategy sets its own decision times, an order for the closing auction
handles the exit, and the first strategy's registration, one-time test and
held-out window can be adapted. The window has to name the new span before any
code could load it.

## What paper trading can show

The span after today is the one span no search can have loaded, so it is the
one every row has. It is slow. Held exactly, a row's after-cost Sharpe ratio
reaches t\* after (t\* / Sharpe)² years of forward data:

**Table:** Years of forward data each row needs

| Row | After-cost Sharpe | Years to reach t\* = 5.200 |
| --- | --- | --- |
| Entry 19, Example 4.4 | 2.5806 | 4.1 |
| Entry 44, S&P 600 at the open | 2.0257 | 6.6 |
| Entry 50, rebuilt S&P 600 at the open | 1.6903 | 9.5 |
| Entry 18, short on gap | 1.6175 | 10.3 |
| Entry 32, Kalman EWA and EWC | 1.4971 | 12.1 |
| Entry 18, buy on gap | 1.3359 | 15.2 |
| Entry 19, row 10 | 0.3797 | 187.6 |

So the paper ledger of [issue 775](https://github.com/l3a0/quantitative-trading/issues/775)
can kill a candidate quickly and confirm one only over years. That holds for
every row here.

The 2.77 mark does not apply to a ledger watched as it runs, because looking again and again
gives luck more chances. The ruling does not mention forward years. This ranking reads it as
covering a rule registered before they begin and judged once, on an end date it names. The next
such test would need 28 percent of the years above.

## What this ranking cannot say

1. **Whether any row works at the price an order would get.** Entry 18 trades at the
   open it reads. Entry 32 trades at the close it reads, or a whole day later.
2. **Whether the counting rules are right.** N moves by two orders of
   magnitude between the rules and the narrowest reading, and t\* moves from
   5.200 to 4.268. No row passes at either hurdle. The lower one would give five
   more rows the years, which `TestTheScreen::test_what_the_narrow_hurdle_adds`
   pins: Entry 19's Example 4.4, and Entries 25, 28, 31 and 35. Entry 31 has no
   after-cost figure. It would also let opens from June 1992 alone test Entry 18's
   short side. The late close and the other checks added here are a handful of
   variants more than N counts, and they do not move t\* at the precision given. None of
   this bears on a one-time test on unread years, whose mark no longer counts variants.
3. **Whether a row that passed would be worth trading.** The owner's economic
   test, capacity at the owner's size and costs above 5 bp a side all sit
   outside this pass mark.
4. **Anything about the sibling after `7a26498`.** Its searches continue, and a
   later count would move N. Re-measure against a newer commit rather than
   editing a cell.
