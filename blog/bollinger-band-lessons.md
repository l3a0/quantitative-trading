# Mean reversion using Bollinger band on GLD and USO

*Reproduces to six digits, and its threshold makes the divisor matter.*

## Why trade the same spread with a band

The [post on Example 3.1](https://github.com/l3a0/quantitative-trading/blob/main/blog/price-spread-ratio-lessons.md) traded the gold ETF GLD against the oil ETF USO on a price spread, `USO − h·GLD`. The **hedge ratio** `h` is refitted every day by a regression over the last 20 days. The **spread** is the price of one unit of a portfolio that holds one share of USO and `−h` shares of GLD. The **z-score** is how many 20-day standard deviations the spread sits from its 20-day average.

That post’s rule, called the **linear rule** here, holds a number of units equal to minus the spread’s z-score. So it buys more as the spread falls further below its average and sells more as the spread rises further above it. From the first day the z-score exists, it is in the market every day, and its size changes every day.

Ernest Chan’s second book, *Algorithmic Trading*, offers the **Bollinger band**, a rule for practical trading on the same z-score (Chan, 2013, Kindle edition, p. 112). The rule is named for a band drawn a set number of standard deviations either side of the spread’s moving average, and this post calls the rule itself the band. It opens a position only when the spread moves beyond an edge of that drawn band, the **entry threshold**. It closes the position when the spread crosses a second threshold, which Example 3.2 sets at the average. At any time it holds “either zero or one unit (long or short) invested”, which Chan says makes it “very easy to allocate capital to this strategy or to manage its risk”.

The reason is the cap. The band only ever holds −1, 0 or 1 unit. The z-score decides when it trades and never how much, unlike the linear rule, whose units grow with the z-score. On 2008-05-21, for example, the z-score was −2.70 and the band held one unit. At a z-score of −1.50 it would have held the same one unit. That unit’s gross value, the dollar size of its two legs added together, was \$261. So the capital to set aside is one unit’s gross value, and the worst loss to plan for is one unit’s gross value. That value still moves with the prices and the hedge ratio, so “very easy” means bounded rather than fixed. Lesson 4 shows what a unit looks like in whole shares.

His Example 3.2 trades the GLD and USO spread with that band and reports an **APR** of 17.8 percent and a **Sharpe ratio** of 0.96, “quite an improvement from the linear mean reversal strategy” (Chan, 2013, p. 114). The APR is the compounded annual return. The Sharpe ratio divides the average daily return by its standard deviation and scales it to a year, so it measures return per unit of risk.

The band later failed a test on prices from 2012 to 2026. Its Sharpe ratio after trading costs was 0.08, against a pass mark of 0.40 written down before the test loaded those prices. Earlier work had already used some prices from those years, so this was not a test on unseen data. The test has a section of its own after the five lessons.

### How the APR and the Sharpe ratio are computed

Both figures start from the daily returns. Write `rₜ` for day `t`’s return, which is that day’s profit divided by the gross dollars held at the previous close. `N` is the number of days, 1,480 on Chan’s file, and a day with no position counts as a return of zero. The script takes a year as 252 trading days.

The APR multiplies the daily growth factors, `1 + rₜ`, into the total growth, then rescales that growth to one year.

```math
\text{APR} = \left( \prod_{t=1}^{N} (1 + r_t) \right)^{252/N} - 1
```

On Chan’s file, \$1 grows to \$2.6205 over the 1,480 days, which is about 5.87 years. Raising 2.6205 to the power `252/1480` and subtracting 1 gives 0.178, the 17.8 percent.

The Sharpe ratio divides the average daily return, `r̄`, by the standard deviation of the daily returns, `s`, then multiplies by `√252`.

```math
\begin{aligned}
\text{Sharpe} &= \sqrt{252} \cdot \frac{\bar{r}}{s} \\
\bar{r} &= \frac{1}{N} \sum_{t=1}^{N} r_t \\
s &= \sqrt{\frac{1}{N-1} \sum_{t=1}^{N} (r_t - \bar{r})^2}
\end{aligned}
```

On Chan’s file, the daily returns average 0.0721 percent, and their standard deviation is 1.1872 percent. The first divided by the second is 0.0608, and multiplying by `√252`, about 15.87, gives 0.96.

The usual Sharpe ratio first subtracts the risk-free rate, such as the return on a Treasury bill, from the average return. Chan’s script subtracts nothing, so neither does any Sharpe ratio in this post.

### Why the Sharpe ratio multiplies by `√252`

The `√252` turns a ratio of daily figures into a ratio of yearly ones. It takes two steps. The first is a claim about the returns, and it can fail. The second is algebra, and it always holds.

**Adding up a year.** Over 252 days the average return adds up 252 times. The variance, which is the square of the standard deviation, also adds up 252 times, as long as the daily returns are uncorrelated with each other. That is **Bienaymé’s identity**, which says the variance of a sum of uncorrelated variables is the sum of their variances. The yearly standard deviation is the square root of the yearly variance:

```math
\begin{aligned}
\text{yearly return} &= 252 \cdot \bar{r} \\
\text{yearly deviation} &= \sqrt{252 \cdot s^2} \\
&= \sqrt{252} \cdot s
\end{aligned}
```

So the standard deviation grows by only `√252`. In finance this is called the **square-root-of-time rule**.

**Dividing the two.** The yearly return over the yearly standard deviation leaves `252/√252` in front of `r̄/s`, and that fraction equals `√252`. The same holds for every positive number `x`. Its square root is defined as the positive number that gives `x` when multiplied by itself, so `x = √x · √x`, and one copy cancels:

```math
\frac{x}{\sqrt{x}} = \frac{\sqrt{x} \cdot \sqrt{x}}{\sqrt{x}} = \sqrt{x}
```

For example, `9/√9 = 9/3 = 3`, which is `√9`. The result has no name of its own. It is also a case of the quotient rule for exponents, which subtracts the exponents when one power of a number is divided by another:

```math
\frac{x^{1}}{x^{1/2}} = x^{1 - 1/2} = x^{1/2}
```

It needs the same number above the line and under the root. For example, `100/√25` is 20, while `√25` is 5. At `x = 0` the fraction is `0/0`, which is undefined.

On Chan’s file, the yearly return is 252 times the daily average, or 18.18 percent, and the yearly standard deviation is `√252` times the daily one, or 18.85 percent. Their ratio is the same 0.96.

**When the first step fails.** If the daily returns are correlated with each other, their variances no longer simply add, and `√252` misstates the yearly figure. For a positive Sharpe ratio, correlations that are positive on balance make the `√252` figure too high, and correlations that are negative on balance make it too low. The reproduction follows Chan’s script and does not test for this.

### What the reproduction found

Chan published the script, `bollinger.m`, and the data file it reads. The repository behind this post keeps the file’s contents, as one CSV per ETF, and ran a Python transcription of the script on them. The transcription reproduces both figures the script prints to six decimals, an APR of 0.178249 and a Sharpe ratio of 0.964673.

**Every result here is exploratory.** Chan chose the pair, the thresholds and the 20-day lookback, which he calls “near-optimal” with “the benefit of hindsight” (Chan, 2013, p. 108), and the reproduction tests them on the same days he did. It can say whether his numbers follow from his file and nothing about whether the trade pays today.

The five lessons below say what the reproduction does teach. Two sections follow them. The first tests the band on later prices, and the second asks how many dollars to put behind it. The code is open source at [l3a0/quantitative-trading](https://github.com/l3a0/quantitative-trading).

## The rule and the file

The band keeps everything from Example 3.1 except how many units it holds.

1. **The spread and its z-score.** These are Example 3.1’s, unchanged: the hedge ratio is refitted each day over the last 20 days, and the z-score measures the spread against its own 20-day average and standard deviation.
2. **The entries.** Buy one unit when the z-score falls below −1. Sell one unit short when it rises above 1.
3. **The exits.** Close a long when the z-score rises above 0, which is where the spread crosses back through its average. Close a short when the z-score falls below 0.
4. **The days between.** A day with no entry and no exit carries yesterday’s units forward. Chan’s script does this with a helper called `fillMissingData`. Since an entry sets the units to one, long or short, and an exit sets them to zero, the units are only ever −1, 0 or 1, however far the z-score runs past a threshold.
5. **The return.** Each day’s profit on yesterday’s positions, divided by the gross dollars those positions held, as in Example 3.1. No transaction cost is charged, so the return leaves out commissions, the bid-ask spread and the cost of borrowing shares to sell short.

Each comparison is strict, so a z-score of exactly −1 enters nothing and one of exactly 0 exits nothing. No day on Chan’s file has a z-score of exactly −1, 0 or 1, so the band’s APR and Sharpe ratio cannot tell a strict comparison from an inclusive one.

At these thresholds a unit can also turn to the other side in a single day. The band decides once a day, at the close, because its z-score is computed from daily closes. A threshold crossed during the day counts only if the z-score is still past it at the close, so however many times the spread crosses a threshold in one day, the band changes its units at most once. While a long is held, a z-score that moves from below 0 to above 1 between two closes passes both the long’s exit test and the short’s entry test, so the backtest makes both trades at the later close’s price. A held short turns long the same way, when the z-score moves from above 0 to below −1.

![An animated whiteboard sketch titled “Sixteen days of the band”, drawn slowly stroke by stroke and held for twelve seconds when finished. It is drawn to one scale from the run, one dot for each traded day. A red dashed line labelled “+1”, a grey line labelled “0” and a red dashed line labelled “−1” cross the board. Sixteen black dots for the z-score appear, with the dates “2006-07-27 to 2006-08-17” at the top right. The first dot sits just below 0. The next nine sit near −1, seven of them below it and two just above it. The eleventh rises to just below 0, and the twelfth jumps above +1. The one after stays just above +1, then the last three step down, to just above 0, to between 0 and −1, and to far below −1. Under the dots, a strip labelled “units held” starts as a thin grey line marked “flat” and turns into a thick green bar marked “long” at the second dot. The label “enters below −1” appears, ending just past that dot, then a grey bracket under the two dots just above −1, with “back inside the band, still long” beneath it. A brown ring circles the twelfth dot, the first above +1, and “one close: long exits, short enters” appears beside it. There the green bar ends and a thick red bar marked “short” runs for three days. A thin grey line marked “flat” follows for one day, and “exits below 0” appears left of that day’s dot, between 0 and −1. Last comes a green bar marked “long” on the last day, and “enters below −1” appears left of the last dot, far below −1.](../docs/figures/bollinger_sketch_one_close.gif)

*Drawn to one scale from the run on Chan’s file. Each dot is one day’s z-score, and the strip under the dots is the units held at each day’s close.*

A turn takes one order for each leg rather than two trades. On 2006-08-11, the day the sketch above rings, the band turned from long to short. With a unit of 100 USO shares, it held 100 USO long and 68 GLD short after the close before. It wanted 100 USO short and 54 GLD long, so the orders were:

- **USO:** sell 200 shares. The first 100 close the long, and the next 100 open a short, which needs shares borrowed.
- **GLD:** buy 122 shares. The first 68 close the short, and the next 54 open a long.

Both orders can fill in the same closing auction, at one price. The exit and the entry are two rules that fire together, and their sum is one change of position. Chan’s file has 9 such turns in 1,480 days.

### Two cases of look-ahead bias

**The backtest reads a close and trades at that same close.** That is a mild case of **look-ahead bias**, which Marcos López de Prado, in *Advances in Financial Machine Learning*, defines as “using information that was not public at the moment the simulated decision would have been made”. It is one of the “Seven Sins of Quantitative Investing” in a Deutsche Bank study he cites (López de Prado, 2018, section 11.2). The decision reads a closing price that nobody knows until the market has closed, while an order to trade at that price has to be sent before then. Chan lists the bias first among the common pitfalls of backtesting, and his example of it is a larger version of the same mistake, using “a day’s high or low price to determine the entry signal during the same day” (Chan, 2013, p. 24). A live order can only come near the backtest, for example by computing the z-score from prices a few minutes before the close and trading at the closing price.

**The 20-day lookback is the second case**, by Chan’s count. He chose it with hindsight on these same days. He counts tuning a setting on the data the backtest then runs on as look-ahead bias too, and calls it “a more egregious error” than leaving out trading costs (Chan, 2013, p. 104). López de Prado’s list files the same mistake separately, as data snooping. Either way, what the hindsight is worth is one of the questions at the end that this replication cannot answer.

### The prices, the days traded and the script

The data is [one file](https://github.com/l3a0/quantitative-trading/blob/main/data/README.md), the same one Example 3.1 reads. It is Chan’s own MATLAB file `inputData_ETF.mat`, saved on 2012-04-10, which this repository split into one CSV per ETF. It holds 67 ETFs over 1,500 trading days, from 2006-04-26 to 2012-04-09, and the script reads two of them.

Like Example 3.1, the script throws away its first 20 days, the window the first hedge ratio is fitted on, so its returns run over the 1,480 days from 2006-05-24. The z-score’s 20-day standard deviation is taken of the spread, so it needs 20 spreads and first exists on 2006-06-21. The band enters its first position that day, and the position earns its first return on 2006-06-22, the same day as Example 3.1’s. So the first 20 of the 1,480 days, from 2006-05-24 to 2006-06-21, earn nothing, and they count as days of zero return in the APR and the Sharpe ratio.

This repository transcribed the script from a public copy of Chan’s code, [ericnberwick/EpchanPreview](https://github.com/ericnberwick/EpchanPreview) at commit `e4bc46f`. A second public copy holds the same `bollinger.m` and `fillMissingData.m`, byte for byte.

## Lesson 1: the APR and the Sharpe ratio match to six digits, and the book rounds them correctly

`bollinger.m` records the two figures it prints, to six decimals, in a comment just under the line that prints them. The table below sets the computed figures beside that comment and beside the book.

```math
\small\begin{array}{l|r|r}
\text{The band} & \text{APR} & \text{Sharpe ratio} \\ \hline
\text{Computed} & 0.178249 & 0.964673 \\
\text{Script's comment} & 0.178249 & 0.964673 \\
\text{Book} & 17.8\% & 0.96
\end{array}
```

Both computed figures match the script’s comment to the last digit printed. The book’s figures are the script’s figures rounded, 0.178249 to 17.8 percent and 0.964673 to 0.96. So the computation, the script and the book agree at every digit each one prints.

### The z-score, the units and the return, redrawn

The chart below redraws the band. The top panel is the z-score it trades on, with its entry lines at −1 and 1 and its exit line at 0. The middle panel is the units it holds. The bottom panel sets its cumulative return beside the linear rule’s. The book prints the band’s alone, as Figure 3.3. Only the band’s cumulative return, the bottom panel’s solid green line, is a line `bollinger.m` plots, and this repository adds the rest. Nothing compares this chart with the one in the book, so it shows what the script computes rather than a checked copy of Chan’s Figure 3.3.

![Three charts stacked on one shared date axis from May 2006 to April 2012. The top chart is the 20-day z-score of the price spread USO minus h times GLD. It swings back and forth across dashed red lines at −1 and 1 and a solid line at 0, reaching beyond both dashed lines many times a year. The middle chart is the units held, a step line that moves between short −1, flat 0 and long 1. Its heading says the band is short on 547 days, flat on 334 and long on 599, and that its units change on 162 days where the linear rule’s change on 1,460. The bottom chart is the compounded cumulative return of three runs, unlevered and before costs. The band, a solid green line, rises unevenly and ends well above the linear rule, a solid brown line. A dashed green line for the band with the moving standard deviation divided by n runs close to the solid green line throughout. The legend sets each run’s APR and Sharpe ratio: 0.178249 and 0.964673 for the band, 0.108335 and 0.589651 for the linear rule, and 0.183306 and 0.984872 for the band with the deviation divided by n, which the legend calls a diagnostic. The title reads “The band enters at ±1, exits at 0, and ends above the linear rule”. The note opens with “Exploratory”, names Chan’s file and says the 20-day lookback was chosen with hindsight.](../docs/figures/bollinger_band.png)

*The z-score the band trades on, the units it holds, and its cumulative return beside the linear rule’s, redrawn on Chan’s file over the 1,480 days its returns run over. The dashed green line in the bottom panel is the band’s run with the moving standard deviation divided by `n` rather than `n − 1`, a change Lesson 3 explains.*

## Lesson 2: the same spread, a different rule, better figures

Chan calls the band “quite an improvement” on the linear rule, so the reproduction compares the two measures he names. The APR rises from 0.108335 to 0.178249, by 0.069915. The Sharpe ratio rises from 0.589651 to 0.964673, by 0.375022. Both rules trade one spread, built by the same code, with one 20-day lookback. So any difference in their figures comes from the rule alone.

The reproduction checks Chan’s claim with an automated test in its code. That test was written after the first transcription had run, and it asks only that both figures be higher, by any amount. A test chosen after its numbers are seen proves less than one written down first, so this one shows only that his sentence holds on his file.

A third measure, the drawdown, points the same way as the APR and the Sharpe ratio, though the book prints it for neither rule. A drawdown is a fall from the highest value reached so far. On the compounded cumulative return, the comparison runs as follows.

1. **The band.** Its deepest drawdown is −21.83 percent, with its trough on 2009-05-21. Its longest spell below a high lasts 252 trading days, from 2008-12-08 to 2009-12-07.
2. **The linear rule.** Its deepest drawdown is −34.24 percent, with its trough on 2009-01-06. Its longest spell below a high lasts 640 trading days, from 2008-12-08 to 2011-06-22.

Both spells start the day after the same high, on 2008-12-05. The band falls less far and regains its high in less than half the time.

The chart below draws both rules’ drawdowns on every day.

![A chart on a date axis from May 2006 to April 2012 of how far each rule’s compounded return sits below its highest value so far, unlevered and before costs. Its axis is marked from 0 down to −30 percent. The band is a green line and the linear rule a brown line. Both dip below 0 many times and climb back, and the brown line usually sits lower. In late 2008 both fall sharply. The brown line’s lowest point, near −34 percent, is marked “trough 2009-01-06”, and the green line’s, near −22 percent, is marked “trough 2009-05-21”. The green line climbs back to 0 near the end of 2009. The brown line comes close to 0 in May 2010 without reaching it, and reaches it in the middle of 2011. Below the lowest tick, a green bar labelled “the band's longest spell below a high” runs from December 2008 to December 2009. A brown bar labelled “the linear rule's longest spell below a high” starts on the same day and runs to June 2011. The title reads “The band falls less far than the linear rule and recovers sooner”. The note opens with “Exploratory”, names Chan’s file and says the 20-day lookback was chosen with hindsight.](../docs/figures/bollinger_drawdown.png)

*Each rule’s drawdown on Chan’s file, day by day. The two bars start on the same day, and the brown one runs more than twice as long. The brown line nearly touches 0 on 2010-05-21, but it stays 0.48 percent below its high until 2011-06-23.*

## Lesson 3: a fixed threshold makes the divisor matter

Lesson 5 of [the Example 3.1 post](https://github.com/l3a0/quantitative-trading/blob/main/blog/price-spread-ratio-lessons.md) pointed ahead to this example. A choice of helper that left Example 3.1’s figures unchanged can move Example 3.2’s. Among the helper functions Chan’s code includes for a standard deviation, two compute it over the last `n` days, and Example 3.2 sets `n` to 20, the same lookback its hedge ratio uses. A standard deviation over `n` days adds up each day’s squared distance from the average, divides that sum by a number called the divisor, and takes the square root. The plain `movingStd` uses a divisor of `n − 1`, and `smartMovingStd`, which skips missing values, uses `n`.

Both divisors divide the same sum. Here `t` counts trading days, and each day’s figures come from a window of 20 closes, day `t` and the 19 trading days before it. Write `yₜ` for the spread on day `t`, `ȳₜ` for its average over day `t`’s window, `Sₜ` for the sum of the window’s squared distances from that average, and `σ⁽ⁿ⁾ₜ` and `σ⁽ⁿ⁻¹⁾ₜ` for day `t`’s standard deviation with each divisor.

```math
\begin{aligned}
S_t &= \sum_{k=0}^{19} \left(y_{t-k} - \bar{y}_t\right)^2 \\
\sigma^{(n)}_t &= \sqrt{S_t/20} \\
\sigma^{(n-1)}_t &= \sqrt{S_t/19} \\
\left(\sigma^{(n-1)}_t\right)^2 &= S_t/19 \\
S_t &= 19\,\left(\sigma^{(n-1)}_t\right)^2 \\
\sigma^{(n)}_t &= \sqrt{\tfrac{19\,\left(\sigma^{(n-1)}_t\right)^2}{20}} \\
 &= \sqrt{\tfrac{19}{20}}\;\sigma^{(n-1)}_t
\end{aligned}
```

Over 20 days, the standard deviation with divisor `n` equals the one with divisor `n − 1` multiplied by `√(19/20)`. A z-score divides by the standard deviation, so every z-score built with divisor `n` is the one built with `n − 1` multiplied by `√(20/19)`. The fraction turns over because the standard deviation is the denominator. The numerator, `dₜ`, is the spread’s distance from its 20-day average, and it is the same under both divisors. Dividing by a product is dividing by each factor in turn. With `z⁽ⁿ⁾ₜ` and `z⁽ⁿ⁻¹⁾ₜ` for day `t`’s z-score with each divisor:

```math
\begin{aligned}
z^{(n)}_t &= \frac{d_t}{\sigma^{(n)}_t}
 = \frac{d_t}{\sqrt{\tfrac{19}{20}}\,\sigma^{(n-1)}_t} \\
 &= \frac{1}{\sqrt{\tfrac{19}{20}}}\cdot\frac{d_t}{\sigma^{(n-1)}_t} \\
 &= \frac{1}{\sqrt{\tfrac{19}{20}}}\; z^{(n-1)}_t \\
 &= \frac{1}{\sqrt{19}/\sqrt{20}}\; z^{(n-1)}_t \\
 &= \frac{\sqrt{20}}{\sqrt{19}}\; z^{(n-1)}_t \\
 &= \sqrt{\tfrac{20}{19}}\; z^{(n-1)}_t \approx 1.0260\, z^{(n-1)}_t
\end{aligned}
```

That makes the z-score larger in size, whatever its sign. The linear rule holds minus the z-score in units, so the factor `√(20/19)` scales every position. Its return is profit over gross dollars, and the factor multiplies both, so it cancels.

To see it cancel, write `u⁽ⁿ⁾ₜ` for the units the linear rule holds at day `t`’s close with divisor `n`, and `r⁽ⁿ⁾ₜ` for its return that day. Write `Pₜ` for the profit one unit makes on day `t`, and `Gₜ₋₁` for one unit’s gross dollars at the close before. Both come from the prices and the hedge ratio alone, so they are the same under either divisor. The day’s profit is earned on the units held at the close before, and the gross dollars count those units without their sign:

```math
\begin{aligned}
u^{(n)}_t &= -z^{(n)}_t \\
 &= -\sqrt{\tfrac{20}{19}}\; z^{(n-1)}_t \\
 &= \sqrt{\tfrac{20}{19}}\; u^{(n-1)}_t \\
r^{(n)}_t &= \frac{u^{(n)}_{t-1}\, P_t}{\left|u^{(n)}_{t-1}\right| G_{t-1}} \\
 &= \frac{\sqrt{\tfrac{20}{19}}\; u^{(n-1)}_{t-1}\, P_t}{\sqrt{\tfrac{20}{19}}\, \left|u^{(n-1)}_{t-1}\right| G_{t-1}} \\
 &= \frac{u^{(n-1)}_{t-1}\, P_t}{\left|u^{(n-1)}_{t-1}\right| G_{t-1}} \\
 &= r^{(n-1)}_t
\end{aligned}
```

The factor is positive, so it comes out of the absolute value unchanged. It then sits above and below the line, and the two copies cancel. Every daily return is the same under both divisors, which is why the two helpers gave Example 3.1 the same figures.

Only the bottom of that fraction takes the absolute value, because the top and the bottom measure different things.

- **The top is a profit**, so it needs the sign of the units. Units held short are negative, and they lose money when one unit gains.
- **The bottom is an amount of money**, so it takes only their size. Two units short hold as many gross dollars as two units long.

Suppose the rule is two units short, one unit’s gross dollars are \$250, and one unit then gains \$5. The position loses \$10 on \$500, a return of −2 percent. With no absolute value, −10 divided by −500 would show that loss as a gain of 2 percent. An absolute value on the top as well would show the same false gain.

The size of the units therefore cancels, and only their sign is left. Here `sign(uₜ₋₁)` is 1 for a long and −1 for a short, under either divisor:

```math
\frac{u_{t-1}\, P_t}{\left|u_{t-1}\right| G_{t-1}} = \operatorname{sign}(u_{t-1})\, \frac{P_t}{G_{t-1}}
```

So the linear rule’s return on a day depends on which side it holds and not on how many units. The factor `√(20/19)` changes how many units it holds and never the side.

The band compares the z-score with fixed numbers instead. Multiplying by 1.0260 never changes a z-score’s sign, so the exit test at 0 passes on the same days under either divisor. The same factor can push a z-score across ±1, though. A z-score just inside 1 with divisor `n − 1`, such as 0.99, moves just outside it with divisor `n`, and that day can enter a position.

### What dividing by `n` changes

The dashed line in the first chart’s bottom panel is the run with divisor `n`. On Chan’s file the z-score exists on 1,461 of the 1,480 days. It sits beyond ±1 on 756 of them with divisor `n − 1` and on 777 with divisor `n`. Twelve of the 21 extra days fall while a unit is already held on the side they would enter, so they change nothing. On each of the other nine, the run with divisor `n` opens a position from flat while the run with divisor `n − 1` stays flat that day.

Although the exit test passes on the same days, the exits can still differ, because an exit needs an open position to close. All 76 exits with divisor `n − 1` fall on the same days with divisor `n`, but the run with divisor `n` has a 77th, on 2007-06-07. It closes a short entered on 2007-05-29 that the run with divisor `n − 1` never opened.

The units differ on 15 days. On seven of them, the run with divisor `n` holds that short. On the other eight, it enters a position one day before the run with divisor `n − 1` does. Those 15 days are enough to move both figures.

1. **The APR** becomes 0.183306, up by 0.005057. The book’s rounding would print it as 18.3 percent.
2. **The Sharpe ratio** becomes 0.984872, up by 0.020199. The book would print 0.98.

![An animated whiteboard sketch titled “One close, two divisors”, drawn slowly stroke by stroke and held for twelve seconds when finished. It is drawn to one scale from the run, two dots for each of 11 traded days. A red dashed line labelled “+1” crosses the board, with “short above +1” under its right end, and a grey line labelled “0” runs below it. Black dots for each day’s z-score appear, labelled “left dots: divide by n − 1”, with the dates “2007-05-24 to 2007-06-08” at the top right. Brown dots then appear just right of the black ones, labelled “right dots: divide by n”, each level with its black neighbour to the eye. The dots start at about 0.3, sit between about 0.8 and +1 from the second day to the seventh, then fall, and the last two sit below 0. A brown ring circles the third day’s pair. There the black dot sits just under +1 and the brown just over it, too close to the line to tell apart by eye, and “0.9867 × 1.0260 = 1.0124” appears beside the ring. Below, a thin grey strip labelled “n − 1 (bollinger.m)” is marked “flat throughout”. Under it, a strip labelled “n” is a thin grey line marked “flat” for two days, a thick red bar marked “short” from the ringed day for seven days, and a thin grey line marked “flat” for the last two, with “a 77th exit, on 2007-06-07” beneath where the red bar ends. Last, “the units differ on 7 days here and 15 in all” appears at the lower left.](../docs/figures/bollinger_sketch_two_divisors.gif)

*Drawn to one scale from the run on Chan’s file. A day’s two z-scores differ by too little to see at this scale, so each pair sits side by side and the ring’s label gives the ringed day’s two z-scores. The two strips are the units each run holds at each day’s close.*

Swapping the moving average as well, for Chan’s `smartMovingAvg`, which also skips missing values, moves nothing further. The spread has no missing values for it to skip, so the two averages differ only in the order they add up a window. That leaves them less than 10⁻¹³ apart on every day, so no day’s return changes.

`bollinger.m` calls `movingStd`, so the transcription divides by `n − 1`, and that divisor is the one that matches Chan’s figures. A transcription of this script that reached for the other helper would miss both. In Example 3.1 a matching figure said nothing about which helper was right, because the factor cancels out of the return. Here the figures tell the two helpers apart, because with a fixed threshold the factor changes which days the band trades.

## Lesson 4: one unit at most, and fewer trades

The band holds one unit or none, as Chan says on p. 112. Over the 1,480 days its returns run over, it is short on 547, flat on 334 and long on 599. The 334 flat days include the 19 before the z-score first exists.

The Example 3.1 post reports the hedge ratio below zero on 334 days of the same 1,480. On those days `−h` is positive, so one unit is long both ETFs. The count of 334 matches the band’s flat count, which could suggest the band sits out exactly those days. It does not. The band is flat with the hedge ratio below zero on only 62 days.

Position changes are also far rarer. The band’s units change on 162 days, against 1,460 for the linear rule, which changes its units every day after its first. Those 162 changes come in three kinds.

1. **77 entries**, from flat to a unit.
2. **76 exits**, from a unit to flat. The run starts flat and ends holding a unit, so it has one more entry than exit.
3. **9 turns**, from one side to the other in a single day, as the rule section described.

The count of 162 understates how much the band trades. One unit holds `−h` shares of GLD for each share of USO, and `h` is refitted every day. So a held unit’s GLD leg is resized every day, even on a day the unit count stands still. The reproduction charges neither rule a cost for any of it.

On p. 112 Chan adds that a shorter lookback and smaller thresholds bring “more round trip trades and generally higher profits”. Nothing here tests that sentence properly. That would take a search over lookbacks and thresholds, followed by a check of its findings on data the search had not seen. One run on Chan’s own file with a 15-day lookback lost money after costs. Another, entering at ±0.75 rather than ±1, left the Sharpe ratio almost unchanged, at 0.96 against 0.95. A separate trading platform made both runs. It charges costs and counts fewer days, so its own run at ±1 scores 0.95, where Chan’s script scores 0.96. The section on later prices describes it.

### One unit in whole shares

The backtest’s unit is one share of USO and `−h` shares of GLD, and `h` is rarely a whole number. On 2008-05-21 it was 1.6633. An account that trades only whole shares cannot hold 1.6633 shares of GLD.

The answer is a bigger unit. A unit is a bundle in a fixed proportion, and −1, 0 or 1 says only whether the bundle is held short, not at all or long. Multiplying both legs by the same number keeps the proportion, and the larger the number, the less rounding to whole shares distorts it.

- **With one share of USO**, the GLD leg rounds from 1.66 shares to 2, which is off by 20 percent.
- **With 38 shares of USO**, it rounds from 63.21 shares to 63, which is off by 0.3 percent. That bundle’s gross value was \$9,909, so it is about what an account setting aside \$10,000 would have traded that day.

The table below reruns the band with a fixed number of USO shares in each unit and the GLD leg rounded to whole shares every day. The top row is the backtest as Chan wrote it, with nothing rounded.

```math
\small\begin{array}{l|r|r}
\text{USO shares} & \text{APR} & \text{Sharpe ratio} \\ \hline
\text{Not rounded} & 17.8\% & 0.96 \\
\text{1,000} & 17.8\% & 0.96 \\
\text{100} & 17.8\% & 0.96 \\
\text{38} & 17.9\% & 0.97 \\
\text{10} & 18.5\% & 0.99 \\
\text{1} & 30.4\% & 1.17
\end{array}
```

At 38 shares or more, rounding hardly moves either figure. The one-share row looks best because it is a different trade. Its GLD leg rounds to zero whenever the hedge ratio is below 0.5 in size, and that happens on 685 of the 1,146 days the band holds a unit. On those days it holds USO alone, with no hedge. Like the rest of the reproduction, the rerun is exploratory and charges no costs, so it shows how little rounding matters at a moderate size and not which size is best.

## Lesson 5: an exact reproduction checks the arithmetic, not the edge

That the APR and the Sharpe ratio match to six digits says the code, the data and the script’s comment agree. It says nothing about whether the band pays, for four reasons.

1. **Nothing shows the parameters were fixed before these days were seen.** On p. 112 Chan calls the entry threshold “a free parameter to be optimized in a training set”, and says the lookback “can be a free parameter to be optimized, or it can be set equal to the half-life of mean reversion”. The half-life is how long the spread takes, on average, to close half of its distance from its mean. On p. 114 Chan sets the thresholds at 1 and 0 without saying how they were chosen. The 20-day lookback is the one Chan says on p. 108 was set with “the benefit of hindsight”.
2. **No cost is charged.** The band trades less often than the linear rule, but Lesson 4 shows it still resizes its GLD leg on every day it holds a unit.
3. **The pair shows no cointegration.** A cointegration test asks whether some fixed mix of two prices is stationary, meaning it keeps returning to the same average rather than wandering off. The [post on testing a price spread](https://github.com/l3a0/quantitative-trading/blob/main/blog/price-spread-mean-reversion.md) explains how it works. The Example 3.1 post found that GLD and USO fail it on Chan’s file and that the 20-day hedge ratio changes sign. The band trades the same spread, so its profit too rests on a 20-day fit rather than on a relationship known to persist.
4. **A confirming test needs rules fixed first.** Reproducing Chan’s figures on the days he used tests his arithmetic. A result that could confirm the edge would need thresholds and a lookback fixed in writing first, and data the rule had never seen. The next section describes a test whose rules were fixed in writing first, but on prices that had been used before.

So the reproduction is exploratory. It shows that Chan’s figures follow from his file and his script, and that the band beats the linear rule on the sample where their shared lookback was chosen.

## The band on later prices: one test, and it failed

The band was due to be the first strategy on [ithildin-runtime](https://github.com/l3a0/ithildin-runtime), the trading platform this project is building. It would have spent years in **paper trading**, which sends real decisions to an account that holds no real money. Prices for the years after Chan’s file already existed, so one test on them came first. It ran on 2026-12-28, and the band failed.

### What was fixed before the test loaded any price

[The written rules](https://github.com/l3a0/ithildin-runtime/blob/main/research/chan_bollinger/later_years.md) went into the platform’s public repository before the test loaded any price. These four matter most here.

1. **The rule.** It is Chan’s, unchanged: a 20-day hedge ratio, a 20-day z-score, entries at ±1 and exits at 0.
2. **The prices.** They are Yahoo Finance’s daily closes of GLD and USO from 2012-04-10, the day after Chan’s file ends, to 2026-09-03, and the test could load them once. The copy was downloaded on 2026-11-22 and is adjusted for USO’s one-for-eight reverse split of 2020. In the test, the platform decides once a day, at the close, and reads 60 days of prices each time. So the first of the 3,563 decisions falls on 2012-07-03.
3. **The measure.** It is the Sharpe ratio after trading costs, with a day that holds nothing counted as zero.
4. **The pass mark.** The band had to reach a Sharpe ratio of 0.40. A rule’s **edge** here is the Sharpe ratio it would earn over a very long run, so a rule with no edge has one of zero. In simulations built from the 2006 to 2012 results, a rule with no edge reaches 0.40 by luck 5 percent of the time. That rate assumes that neither ETF drifts up or down on average. It would be 1 percent if both drifted as they did from 2006 to 2012, and 17 percent if they drifted the opposite way.

The pass mark has to come first because one chosen afterwards can always be set just below the score. Setting it early also lets simulations show how often the test would fail a rule that works. A rule with an edge of 0.95, the platform’s own result on Chan’s file, passes 99 percent of the time. A rule with half that edge passes only 60 percent of the time. Those rates describe rules with exactly those edges. The band’s own edge may be well below 0.95, because Chan picked the 20-day lookback with hindsight. So its own chance of passing was probably lower than 99 percent.

### The figure to compare with is 0.95, not Chan’s 0.96

Before the test, the platform ran the band on Chan’s own file, the run this section calls the backtest, and got a Sharpe ratio of 0.95 after costs. The later test used the same rule, cost rates and measure, so 0.95 is the figure to set beside its result. The platform’s run differs from Chan’s script in four ways.

1. **It sizes every position to the same dollar amount.** The rest of this section calls that amount the position’s size. Chan’s script holds one share of USO and `−h` shares of GLD, whatever they cost.
2. **It charges costs.** They are the fees expected in January 2027 and an assumed gap between the quoted price and the price an order gets, charged at the same rates in every year. Together they take about 0.5 percent of the position’s size a year. Chan’s script charges nothing.
3. **It has limits.** The platform refuses or shrinks an order that would take the position past a limit on shares or dollars, and it stops trading after a large loss in one day. No limit changed a trade on Chan’s file. On the later prices, 28 of the 3,563 decisions were not carried out and 2 more were shrunk. Whether that raised or lowered the result is not known, because finding out would have been another use of those prices.
4. **It counts 1,461 days rather than 1,480**, because it starts on the day the z-score first exists. The later test waited for 60 days of prices before its first decision.

Only the day count and the costs move the ratio on Chan’s file. The day count lifts it from 0.96 to 0.97, and the costs bring it down to 0.95. The sizing moves nothing, because Chan’s script already divides each day’s profit by the dollars held.

### What came out

The band’s Sharpe ratio on the later prices was 0.08, so it failed. Costs are not the reason, because the ratio before costs was 0.11, still below 0.40.

![A chart of two horizontal lines on one axis, the Sharpe ratio after trading costs, marked from −0.5 to 1.5. A thin vertical line marks 0. The upper line, in green, is labelled “2006 to 2012, Chan's file”. It runs from 0.33 to 1.59 with a dot at 0.95, all to the right of 0. The lower line, in red, is labelled “2012 to 2026, the one test”. It runs from −0.43 to 0.58, across 0, with a dot at 0.08. A dashed brown line labelled “the pass mark, 0.40” crosses the lower line alone, well to the right of its dot. The title reads “On later prices the band misses its pass mark, and its range holds zero”. The note opens with “Exploratory and in-sample” and says that the ranges take no account of how the settings were chosen, and that borrowing and financing are not charged.](../docs/figures/bollinger_later_years.png)

*Each run’s Sharpe ratio after trading costs, with its 90 percent range. The platform rebuilt each run 10,000 times out of its own positions, drawn at random with repeats, and the range holds the middle 90 percent of the ratios that came out. So the range shows how far luck in which positions came up could move the ratio. It treats each position as independent of the others, and it takes no account of how the settings were chosen.*

The later range holds zero and leaves out the backtest’s 0.95. That does not settle whether the band got worse, because Chan picked the 20 days with hindsight and the 0.95 is likely too high to begin with.

The table sets the two runs side by side. A position runs from the day the band leaves flat to the day it is flat again. A turn from long to short, or from short to long, does not start a new one. The last of the backtest’s 77 was still open when Chan’s file ends. Profit is after costs. Profit and the deepest fall are percentages of the position’s size, which stays fixed, so both add up daily results without compounding. The APR of 17.8 percent and the drawdown of Lesson 2 do compound, so neither should be set beside this table. The last row is what the five best positions made, as a percentage of the whole profit.

```math
\small\begin{array}{l|r|r}
 & \text{2006 to 2012} & \text{2012 to 2026} \\ \hline
\text{Profit a year} & 17.9\% & 1.5\% \\
\text{Deepest fall} & 23.0\% & 58.2\% \\
\text{Positions} & 77 & 191 \\
\text{Won} & 46 & 92 \\
\text{Best five} & 64\% & 480\%
\end{array}
```

- **The wins** came less often, 48 percent of positions against 60. An average win stayed at about 4 percent of the position’s size, while an average loss grew from 3.1 to 3.7 percent.
- **The deepest fall** is more than twice the backtest’s. Part of that is length, because the later run covers about 14 years against 6, and a longer run has more time to fall. Before the test, the platform had worked out how deep a fall should switch the band off for good in paper trading. That was 45 percent of the position’s size, measured at closing prices, and the later run fell past it. The test did not apply that limit.
- **The best five positions** made 4.8 times the whole profit, so the other 186 lost money between them. The multiple is that large partly because the whole profit is small.

### What the failure does and does not say

1. **It does not prove that the band has no edge.** A rule with half the backtest’s edge would fail this test about 4 times in 10, and the later range still holds half of 0.95. An edge has to be about 0.62 before the test finds it 4 times in 5. So the failure speaks against an edge that large, though the test would still miss it 1 time in 5. It could easily have missed a smaller one.
2. **It is not a test on unseen data.** When the test ran, the platform’s records listed 23 earlier uses of prices from those years. Eight of the band’s settings on the platform came from them, such as the size of a position and the limits on it. None of the eight is one of Chan’s own numbers, the 20 days, ±1 and 0. One of the 23 had worked out this pair’s 20-day z-scores over all of those years. None of the 23 had run a strategy on USO, or on the pair, in those years. So the result counts as exploratory and in-sample. In-sample means that some of the prices had already played a part in choosing the settings. Such settings can flatter a result, so a failure can count against the band and a pass could not have counted for it.
3. **It leaves some costs out.** The fee to borrow the ETF sold short and the interest on borrowed cash are not charged. The interest that the short sale’s proceeds earn is left out too, and it would count in the band’s favor.
4. **It fills orders at prices a live order may not get.** Each trade fills at the close its decision read, which no live order can do. The assumed gap in the costs above is charged as a small percentage of the price. It stands for half the difference between the highest price a buyer offers and the lowest price a seller asks. That difference was at least one cent in those years, so half of it was at least half a cent a share. The charge came to less than that on 2,931 of the 3,563 days for GLD and on 1,939 for USO. If an order pays half the difference, the trades of those days flatter the result. An order in the closing auction may pay less, and no real order has measured it.

The test does not say why the band failed. The platform’s earlier work on Chan’s file had already found a weak point. With the hedge ratio and the z-score both on 15 days rather than 20, the Sharpe ratio after costs falls from 0.95 to −0.20. With both on 25 days, it falls to 0.07. Moving either threshold by 0.25 changed it by less than 0.2. So the weak point is the lookback. A good result whose near neighbours are poor is more likely to be an accident of its sample than one whose neighbours are good too. That is a reason to doubt the 0.95, and it does not show why the later test failed.

### What happened next: the band is retired

The written rules said that a failure would hold the paper trading back until a decision was made about the band. The decision came the same day. The band is retired, and another strategy will take its place on the platform. The cost of that choice is that the new strategy’s research starts from the beginning. In return, no years of paper trading go to a rule whose later profit cannot be told from zero.

## Sizing the unit with the Kelly criterion

The band says when to hold a unit and leaves open how many dollars to put behind it. Setting aside one unit’s gross value, as the opening of this post does, is a position of 1 times the capital. The **Kelly criterion** asks which multiple makes capital grow fastest over many bets.

[The post on the Kelly leverage on SPY](https://github.com/l3a0/quantitative-trading/blob/main/blog/kelly-leverage-on-spy.md) derives the rule from Chan’s first book. Here it is applied to the band’s daily returns on Chan’s file, with no risk-free rate, as in the Sharpe ratio above. Chan does not do this in Example 3.2. The figures are exploratory like the rest. They rest on the average return of 2006 to 2012, which the later prices did not repeat. So this section shows how the rule works and does not say what size to trade.

### The Kelly size is a ceiling

Write `f` for the gross position as a multiple of the bankroll. With the average daily return `r̄` and the standard deviation `s` from above, the bankroll grows each day at about:

```math
g(f) = f\,\bar{r} - \frac{f^2 s^2}{2}
```

The first term is the average gain, which rises with `f`. The second is the cost of swings, which rises with `f²`. Swings cost growth because a bankroll that loses 10 percent and then gains 10 percent ends at 99 percent of its start, and larger swings cost more. So growth peaks at one size, marked with a star below, and falls back to zero at twice that size:

```math
f^{*} = \frac{\bar{r}}{s^2} = \frac{0.000721}{0.01187^2} \approx 5.12
```

Holding all of that size is called **full Kelly**. On a bankroll of \$100,000 it is about \$511,860 of gross position. At the prices of 2008-05-21 that is 1,959 shares of USO long and 3,258 shares of GLD short.

A size above the whole bankroll takes borrowing, which looks wrong for a rule known for avoiding ruin. Two facts explain it.

1. **The size counts the dollars held, not the dollars lost.** A day that loses one standard deviation takes 1.187 percent of the position. At full Kelly that is 5.12 × 1.187 percent, or 6.1 percent of the bankroll.
2. **The protection belongs to the exact Kelly rule.** That rule compounds every possible outcome, so it never picks a size at which one of them takes everything. It can still pick a size above 1 when no outcome loses the whole position. The formula above is a shortcut that reads only `r̄` and `s`. It does not check the worst loss, so that check has to be made separately, as the second table below does.

If `r̄` and `s` were known exactly, 5.12 would be the size never to exceed. Past it, growth falls while the swings keep getting larger. A little below it, growth is nearly as fast and the falls are shallower.

### Edge over odds, and why this size passes 1

Kelly is also written as **edge over odds**. Take a bet that wins `b` dollars per dollar staked with probability `p`, and loses the dollar with probability `q = 1 − p`. The edge is the average profit, `bp − q`, and the odds are `b`. There a loss takes the whole stake, so the answer never passes 1. When a loss takes only a fraction `a` of the stake, the formula becomes:

```math
f^{*} = \frac{p}{a} - \frac{q}{b}
```

Setting `a` to 1 gives `p − q/b`, which is `(bp − q)/b`, the edge over the odds.

The band’s formula is what this rule gives when a day is simplified to two outcomes. Treat the band’s day as a bet that wins or loses the same share of the position, its standard deviation `s`. Then `a` and `b` are both `s`, and the formula becomes `(p − q)/s`. The average day of that bet is `r̄ = (p − q)·s`, so `p − q` is `r̄/s`, and the size is `r̄/s²` again. Matching the band’s average day takes a `p` of 53.04 percent.

The table sets that bet beside a coin with the same chance of winning that pays even money, for a bankroll of \$100,000.

```math
\small\begin{array}{l|r|r}
 & \text{Coin} & \text{The band} \\ \hline
\text{Loss per dollar bet} & 100\% & 1.187\% \\
\text{Kelly size, in bankrolls} & 0.061 & 5.12 \\
\text{Stake or position} & \text{\$6,080} & \text{\$511,860} \\
\text{Dollars lost on a loss} & \text{\$6,080} & \text{\$6,080} \\
\text{Bankroll lost} & 6.1\% & 6.1\%
\end{array}
```

Both bets lose 6.1 percent of the bankroll when they lose. Kelly sets that loss, and the position is whatever size produces it. The less each dollar of position loses, the larger the position.

The two stop matching when the band loses more than one standard deviation. The coin can never lose more than its \$6,080, and the band can. The next table shows what three losses on the position would cost the same bankroll, at full Kelly and at **half Kelly**, which is half that position.

```math
\small\begin{array}{l|r|r}
\text{Loss on position} & \text{Full Kelly} & \text{Half Kelly} \\ \hline
1.19\% & \text{\$6,080} & \text{\$3,040} \\
6.57\% & \text{\$33,610} & \text{\$16,800} \\
19.54\% & \text{\$100,000} & \text{\$50,000}
\end{array}
```

- **The first row** is a loss of one standard deviation. Of the band’s 545 losing days, 408 were smaller.
- **The second row** is the worst day on Chan’s file, 2008-09-17. It would have taken a third of the bankroll at full Kelly.
- **The third row** is 1 divided by the Kelly size, the loss that takes the whole bankroll at full Kelly. No day on the file was that bad, and the formula says nothing about whether one could come.

### A fraction of Kelly, and its drawdown

No fraction gives both the highest return and the smallest drawdown. Up to full Kelly, a larger fraction raises the return and deepens the drawdown together. The table runs the band at nine fractions of Kelly. Each run resets the position to the same multiple of the bankroll every day. Its columns are:

- **Kelly** is the fraction of the full Kelly size.
- **Size** is the gross position as a multiple of the bankroll. A size of 1 is the backtest above, with its APR of 17.8 percent.
- **Growth** is the APR at that size.
- **Fall** is the deepest drawdown.
- **Halved** is the chance of ever falling to half the starting bankroll. It comes from a formula and not from a run on the file. The formula assumes that each day’s return is independent of the last, and that `r̄` and `s` are known exactly.

```math
\small\begin{array}{r|r|r|r|r}
\text{Kelly} & \text{Size} & \text{Growth} & \text{Fall} & \text{Halved} \\ \hline
0.10 & 0.51 & 9.2\% & -11\% & {<}0.1\% \\
0.20 & 1.02 & 18.2\% & -22\% & 0.2\% \\
0.25 & 1.28 & 22.6\% & -28\% & 0.8\% \\
0.33 & 1.71 & 29.5\% & -36\% & 3.1\% \\
0.50 & 2.56 & 41.8\% & -51\% & 12.5\% \\
0.75 & 3.84 & 54.6\% & -68\% & 31.5\% \\
1.00 & 5.12 & 58.7\% & -81\% & 50.0\% \\
1.50 & 7.68 & 38.2\% & -95\% & 79.4\% \\
2.00 & 10.24 & -10.2\% & -99\% & 100.0\%
\end{array}
```

Up to half Kelly, growth divided by the fall stays between 0.81 and 0.83, so that ratio cannot choose a fraction. Above half it gets worse. Going from half to full Kelly adds 17 points of growth and deepens the fall from 51 percent to 81 percent. The chance of ever losing half the bankroll goes from one in eight to one in two.

Past full Kelly, growth itself falls. At twice full Kelly the formula gives no growth, and the file gives a loss of 10.2 percent a year. The formula is an approximation that leaves out how much the largest daily moves cost at high leverage.

One way to choose is by the drawdown. Set the deepest fall that would be bearable, and read off the largest fraction that stayed within it. On this file, rounded down, those are:

- **A fall of 10 percent** allowed 0.08 of Kelly, or 0.4 times the bankroll.
- **A fall of 20 percent** allowed 0.17 of Kelly, or 0.9 times the bankroll.
- **A fall of 30 percent** allowed 0.27 of Kelly, or 1.4 times the bankroll.
- **A fall of 50 percent** allowed 0.49 of Kelly, or 2.5 times the bankroll.

These limits fit one history, the same days the size was computed from. The same days in another order would have a different deepest fall. So a limit that held here can be broken later, even if future days resemble these. The later prices brought a deeper fall, as the section on later prices shows.

### Why the fraction should be smaller still

The 5.12 is a loose estimate. The average daily return comes from only 1,480 days, so the band’s long-run average could be well above or below it. Allowing for that alone, and treating the days as independent, a 95 percent confidence range for the Kelly size runs from 0.8 to 9.4.

If the true Kelly size is at that low end, a quarter of 5.12 is already larger than it. The chance of ever halving at that position is then 82 percent, not the 0.8 percent in the table. A position of 0.16 of 5.12, or 0.8 times the bankroll, is the largest that does not exceed the true size even there.

Three more things point the same way.

1. The lookback was tuned on these same days.
2. No cost is charged for trading or borrowing.
3. A future drawdown can be deeper than the deepest one in a backtest.

The later prices do not pin the size down either. The later run’s profit after costs, 1.5 percent of the position’s size a year, has a 90 percent range from −7.8 to 11.2 percent. That range holds zero, where the Kelly size is zero too.

The range of 0.8 to 9.4 allowed only for luck within Chan’s years. It could not allow for a lookback picked with hindsight, or for years unlike those.

## What this replication cannot say

Five questions are beyond it.

1. **Whether the reversion is real.** The band trades the same spread as Example 3.1, and nothing here separates a real short-term reversion between gold and oil from a pattern that refitting the hedge ratio every day on the last 20 days creates by itself. The later test found too little profit to tell from zero, which does not settle the question either.
2. **What costs would take.** The reproduction charges none, and does not measure how much the GLD leg is resized while a unit is held. The platform’s runs put fees and an assumed gap between the quoted price and an order’s price at about 0.5 percent of the position’s size a year. That gap is assumed from quotes and has not been measured on real orders. The 0.5 percent also leaves out borrowing and financing.
3. **Whether 1, 0 and 20 were fair choices.** The 20-day lookback was set with hindsight on this sample, and the book does not say how the thresholds were chosen. The later test ran these three values and no others, so it cannot say whether another choice would have done better. On Chan’s own file, moving the lookback five days either way removed most or all of the platform’s profit, as the section on later prices shows.
4. **What the timing costs a live order.** The backtest decides on a close and trades at it. A live order would decide a few minutes before the close, and measuring that gap needs prices from within the day, which the file does not hold.
5. **Whether the file’s closes are the prices an order at the close would get.** An order to trade at the close goes to the closing auction of the exchange that lists the ETF (Chan, 2013, pp. 32–33). All 1,500 of the file’s GLD closes equal Yahoo Finance’s close for the same day to the cent, in a copy downloaded on 2026-08-27, and Yahoo does not say which close it reports. USO was not checked. A consolidated close is the last trade on any exchange or other venue (Chan, 2013, pp. 32–33). Chan writes that the closes in his chapter on stocks and ETFs, whose Example 4.2 reads SPY from this same file, are “all consolidated opens and closes” (Chan, 2013, pp. 136–138). So the file’s closes are probably consolidated too. The match with Yahoo cannot settle which close Yahoo reports, because the two kinds of close agree on every day that no trade elsewhere sets the last price. On most days a consolidated close is probably the auction’s own price, because the auction’s trade is normally the last one the consolidated record counts, though nothing here measures it. On the days a small trade elsewhere sets a different last price, Chan warns that a mean-reversion backtest looks better than it would trade (Chan, 2013, pp. 32–33). The listing exchange also changed during the sample, so a check has to follow each ETF from one exchange’s auction to another’s. GLD moved from the NYSE to NYSE Arca on December 13, 2007, and USO from the American Stock Exchange to NYSE Arca on November 25, 2008, as their [2020](https://www.sec.gov/Archives/edgar/data/1222333/000119312520301561/d74464d10k.htm) and [2008](https://www.sec.gov/Archives/edgar/data/0001327068/000114420409011688/v140550_10k.htm) annual reports say. Counting the days the two prices differ needs each listing exchange’s own closing price for every day, which Chan says Bloomberg carries (Chan, 2013, p. 33), or trade records that mark each exchange’s closing trade.

## What this means for a trader

One habit for each lesson, and one for the test after them.

1. **Check the script before the prose.** Here the two agree to every digit the book prints, which is worth knowing before arguing with the result.
2. **Compare two rules on one spread.** When the spread, the lookback and the code are shared, a difference in the figures belongs to the rule. A drawdown is worth comparing beside the two figures the book prints.
3. **Find every place a z-score meets a fixed threshold.** A rule that compares a z-score with a fixed threshold can trade on different days when the divisor of its standard deviation changes, so a transcription into another language has to use the helper its script called.
4. **Count what a position change hides.** A unit held unchanged can still trade one of its legs every day, so a count of changed units is the least the rule trades, not all of it.
5. **Treat an exact reproduction as a check on arithmetic.** Whether the band pays needs costs, thresholds and a lookback fixed in writing before the test, and data the rule has not seen.
6. **Write the pass mark down before the test, along with what a miss leads to.** Here it was a Sharpe ratio of 0.40, the band scored 0.08, and the written rules held its paper trading back until a decision was made, which was to retire it.

## References

1. Chan, E. P. (2013). *Algorithmic Trading: Winning Strategies and Their Rationale*. Wiley. Example 3.2 and the common pitfalls of backtesting, with pages 24, 32 to 33, 104, 108, 112, 114 and 136 to 138 cited. The page numbers are the Kindle edition’s, which differ from the print edition’s.
2. López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Section 11.2, which defines look-ahead bias and lists the seven sins of quantitative investing from Luo, Y., et al. (2014), “Seven Sins of Quantitative Investing”, Deutsche Bank.
3. `bollinger.m` and `fillMissingData.m`, at commit `e4bc46f` of [ericnberwick/EpchanPreview](https://github.com/ericnberwick/EpchanPreview), a public copy of Chan’s code.
4. The later test, in [ithildin-runtime](https://github.com/l3a0/ithildin-runtime): its [written rules](https://github.com/l3a0/ithildin-runtime/blob/main/research/chan_bollinger/later_years.md), its [figures](https://github.com/l3a0/ithildin-runtime/blob/main/research/chan_bollinger/later_figures.json), and the [research log](https://github.com/l3a0/ithildin-runtime/blob/main/docs/research-log.md), whose Entry 1 holds the backtest after costs and Entry 2 the test. The saved run stays private, because it holds Yahoo Finance’s prices.

*Not investment advice. Code: [the band](https://github.com/l3a0/quantitative-trading/blob/main/src/chan/bollinger.py), [its Kelly size](https://github.com/l3a0/quantitative-trading/blob/main/src/chan/bollinger_kelly.py), [the later test’s figures and chart](https://github.com/l3a0/quantitative-trading/blob/main/src/chan/bollinger_later.py), [the spread it trades](https://github.com/l3a0/quantitative-trading/blob/main/src/chan/price_spread.py), [the charts](https://github.com/l3a0/quantitative-trading/blob/main/src/chan/bollinger_figures.py) and [the whiteboard sketches](https://github.com/l3a0/quantitative-trading/blob/main/src/chan/bollinger_whiteboard.py), with the checks behind [the band’s numbers](https://github.com/l3a0/quantitative-trading/blob/main/tests/test_bollinger.py), [the Kelly figures](https://github.com/l3a0/quantitative-trading/blob/main/tests/test_bollinger_kelly.py), [the later test’s figures](https://github.com/l3a0/quantitative-trading/blob/main/tests/test_bollinger_later.py), [what the charts draw](https://github.com/l3a0/quantitative-trading/blob/main/tests/test_bollinger_figures.py) and [what the sketches draw](https://github.com/l3a0/quantitative-trading/blob/main/tests/test_bollinger_whiteboard.py), [the book notes](https://github.com/l3a0/quantitative-trading/blob/main/research/book-notes/algorithmic-trading.md) that record every sentence quoted from Chan with its location, and the [replication log](https://github.com/l3a0/quantitative-trading/blob/main/docs/replication-log.md#entry-26-bollinger-bands-on-gld-and-uso-chans-algorithmic-trading) that sets each of Chan’s figures beside the one reproduced here.*
