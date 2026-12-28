# Search for a new rule

This document records the search of
[issue 848](https://github.com/l3a0/quantitative-trading/issues/848) for a trading
rule worth one registered test on years nobody here has read. The owner asked for it
on 2026-12-28, after dropping the last candidate in
[the ranking](candidate-ranking.md#the-recommendation). It was done on that day, from
published figures alone. No price was loaded and no candidate's return was computed.
[Issue 854](https://github.com/l3a0/quantitative-trading/issues/854) then looked up two facts
about the closest rule, under the same limits: whether a study of 2010 to 2015 had already run it,
and what its funds cost to trade.

[tests/test_rule_search.py](../tests/test_rule_search.py) pins the arithmetic. `TestTheBar`
holds the pass marks and `TestTheClosedEndFundRule` the closest rule's odds.
`TestWhatTheLookUpsFound` holds what the later look-ups added.
`TestThePerpetualRule` and `TestTheOtherCandidates` hold the rest. Every
other figure links its source and says how it was read:

- **read** means the source was opened and the figure seen there.
- **second-hand** means a search result or another page quoted it.
- **not checked** means nothing confirmed it.

Every published ratio and every odds figure here is exploratory. A replication or a search
can suggest a test, and only a registered test confirms anything.

## Contents

- [The answer](#the-answer)
- [Why 5.200 is out of reach](#why-5200-is-out-of-reach)
- [The closest rule](#the-closest-rule)
- [The two behind it](#the-two-behind-it)
- [What was ruled out](#what-was-ruled-out)
- [The mark for one test on unread years](#the-mark-for-one-test-on-unread-years)
- [What comes next](#what-comes-next)
- [What the platform would have to add](#what-the-platform-would-have-to-add)
- [What this search cannot say](#what-this-search-cannot-say)

## The answer

**No published rule was shown to qualify at the mark this search was held to, t\* = 5.200.**
A t counts how many standard errors a rule's average return sits above zero. That mark is
high because it allows for all 228,274 variants tried in both repositories
([how they were counted](candidate-ranking.md#how-the-variants-were-counted)).

**The owner then ruled, on 2026-12-28, that a rule's one test on unread years is judged by
how many such tests have run, not by every variant ever tried.** Seven have run, so the next
is the eighth and its mark is 2.77.
[The ranking names each one](candidate-ranking.md#the-tests-in-the-count). A figure on years
already searched keeps 5.200.
[The section on the mark](#the-mark-for-one-test-on-unread-years) gives the case on both
sides.

The closest rule trades closed-end funds, whose price can sit well below or above the value
of what they hold. For each fund it forecasts next month's return from today's gap and from
how that fund's return has followed the gap before. Once a month it buys the fifth of funds
with the highest forecasts and shorts the fifth with the lowest. This is the regression
version. A simpler one, the plain sort, buys the deepest discounts and shorts the highest
premiums. Their source names nobody who pays for the edge.

It has at most 14.75 unread years. A study of 2010 to 2015 appears to have tested something
else, but its full text could not be read. If it ran this rule too, 10.75 years are left.

**Table:** The chance in 100 that the closest rule passes, at a middle guess of its costs

| Version, and how much of its published edge is left | 14.75 years at 5.200 | 10.75 years at 5.200 | 14.75 years at 2.77 | 10.75 years at 2.77 |
| --- | --- | --- | --- | --- |
| Regression version, all of it | 42 | 17 | 99 | 93 |
| Regression version, about three quarters | 2 | under 1 | 64 | 46 |
| Regression version, half | under 1 | under 1 | 9 | 6 |
| Plain sort, all of it | 14 | 5 | 91 | 78 |

**The new mark does not make this rule a good bet by itself**, because an edge that shrank
by a quarter would leave it between 46 and 64 chances in 100 at that middle guess. The look-ups
since found spreads of about 0.28 percent, which assumes a 10 dollar share, and 0.48. At those two
spreads it has 66 to 92 chances with the 1 percent borrowing fee the search assumed, and 30 to 64
with the 3.6 percent average on the one list found
([what the look-ups found](#what-the-look-ups-found)). Cheaper funds would do worse. The spread
alone does not stop the search, and the fee is still open. So the next step is to ask a data
seller two questions, before paying for any data. [What comes next](#what-comes-next) gives the
order.

### What a rule had to meet

These five were [posted on the issue](https://github.com/l3a0/quantitative-trading/issues/848)
before any source was opened.

1. **Evidence.** A source states the rule fully, gives a reason someone keeps paying, and
   reports a Sharpe ratio.
2. **Unread years.** Neither repository has computed on them, and no published study of the
   same rule covers them.
3. **Cost.** The rule is judged at what those years cost to trade.
4. **Data.** A named source, its price, and terms that allow this use.
5. **Power.** If the ratio held exactly, the unread years would be enough to pass.

## Why 5.200 is out of reach

A Sharpe ratio is a rule's average yearly return over cash divided by how much that
return varies. The longer the test, the lower the ratio that can pass.

**Table:** The Sharpe ratio after costs a test needs, by its length

| Unread years | Even odds of passing at 5.200 | Four chances in five at 5.200 | Even odds at 2.77 | Four in five at 2.77 |
| --- | --- | --- | --- | --- |
| 5 | 2.33 | 2.70 | 1.24 | 1.61 |
| 10 | 1.64 | 1.91 | 0.87 | 1.14 |
| 15 | 1.34 | 1.56 | 0.71 | 0.93 |
| 20 | 1.16 | 1.35 | 0.62 | 0.81 |
| 25.67, every year since decimal prices | 1.03 | 1.19 | 0.55 | 0.71 |
| 40 | 0.82 | 0.96 | 0.44 | 0.57 |

The search found rules with published ratios above 1, and three things stop them.

1. **The long records are already published.** Trend, carry, value and momentum across
   many markets have been studied for up to a century, so no years are left.
2. **The highest ratios are before costs, or trade so often that a cent of slippage
   ends them.**
3. **Published edges shrink.** McLean and Pontiff followed 97 stock-return predictors
   and found returns [26 percent lower outside the original sample and 58 percent lower
   after publication](https://www.gwern.net/doc/economics/2016-mclean.pdf) (read). A
   rule that only just has enough years at full strength fails after such a fall.

## The closest rule

### What it does and who pays

A closed-end fund issues a fixed number of shares, so its price can drift from the value
of the assets it holds. The gap is the discount, or the premium when the price is above.
Patro, Piccotti and Wu tested rules on it in
[Exploiting Closed-End Fund Discounts](https://www.gc.cuny.edu/sites/default/files/2021-07/Exploiting-Closed-End-Fund-Discounts_CUNY-talk.pdf)
(2014 working paper, read, and published in the Journal of Financial Research in 2017).
Two versions matter here. Both trade once a month and weigh every fund equally.

1. **The plain sort** buys the fifth of US funds at the deepest discount and shorts the
   fifth at the highest premium.
2. **The regression version** first fits, for each fund, how its next month's return has
   followed its premium. It buys the fifth with the highest forecast and shorts the
   lowest. It uses all of a fund's history so far.

The paper names nobody who pays. It cites the mood of investors as one reason a premium
drifts and then comes back.

**Table:** What the paper reports for February 1998 to December 2011, before any cost

| Version | Yearly return | Sharpe ratio | t | Turnover a year |
| --- | --- | --- | --- | --- |
| Plain sort (table V) | 14.9 percent | 1.519 | 5.667 | 2.335 |
| Regression version (table VI) | 17.3 percent | 1.862 | 6.946 | 2.939 |

Both results use only funds with at least 120 months of history. A third version scores 1.918, but its text leaves choices open, so it cannot be coded
without guessing.

### What it costs to trade

The paper charges nothing. The search found no spread for 2012 or later, so the three cases
below are guesses built on older measurements.
[The next section](#what-the-look-ups-found) sets later figures beside them.

- **Spread.** Twenty-four funds averaged
  [0.72 percent on 15 January 2003](https://hughen.com/research/NAV2005.pdf) (read), which
  its authors call probably too low for a rule that trades on discounts. Over 1985 to 2001
  Sean Flynn measured 1.3 percent at an ordinary discount and 2.3 percent at a discount of
  about 30 percent ([working paper](https://www.vassar.edu/sites/default/files/2021-07/economics-VCEWP69.pdf), read).
- **Turnover.** The paper does not say whether its figure counts one side of a trade or
  buys and sells together. That doubles or halves the cost.
- **Borrowing the short leg.** The search found no fee. The 1 percent a year used here is an
  assumption.
- **Commission.** Fidelity charges
  [nothing on online US stock trades](https://www.fidelity.com/trading/commissions-margin-rates)
  (read).

**Table:** The odds on 14.75 unread years, 2012-01-01 to 2026-09-30, by cost

| Version and cost | Sharpe after costs | Years needed at 5.200 | Odds at 5.200 | Odds at 2.77 | At 2.77, edge down 26 percent | At 2.77, edge halved |
| --- | --- | --- | --- | --- | --- | --- |
| Regression, kind | 1.63 | 10.1 | 86 in 100 | 100 | 95 | 47 |
| Regression, middle | 1.30 | 16.0 | 42 | 99 | 64 | 9 |
| Regression, harsh | 0.93 | 31.1 | 5 | 79 | 15 | under 1 |
| Plain, kind | 1.35 | 14.9 | 49 | 99 | 81 | 31 |
| Plain, middle | 1.07 | 23.4 | 14 | 91 | 44 | 6 |
| Plain, harsh | 0.80 | 42.4 | 2 | 62 | 11 | under 1 |

The kind case charges a spread of 0.72 percent, reads the turnover as buys and sells
together, and borrows for free. The middle case reads the turnover as one side and pays 1
percent to borrow. The harsh case also raises the spread to 1.3 percent. At a spread of 2.3
percent the regression version passes 5 times in 100 even at 2.77. Every case charges the
turnover on both legs, because the paper's figure is the average of the two.

The last two columns shrink the return before costs, because a weaker edge still pays the
full cost. The 26 percent is McLean and Pontiff's fall outside the original sample. At their
58 percent fall the regression version at the middle cost passes 3 times in 100 at 2.77.

At 5.200 only the regression version at the kind cost has the years it needs, and borrowing for
free flatters it. With the assumed 1 percent fee it needs 11.6 years rather than 10.1, and its 86
in 100 becomes 75. With a quarter off its edge it passes 22 times in 100 borrowing for free, and
12 with the fee.

### What the look-ups found

**The average fund's spread is under 1 percent at 5 dollars a share or more, and borrowing these
funds may cost more than the 1 percent a year assumed above.** The two pull in opposite
directions. At the average spread and the average fee, a fund priced at 10 dollars costs the same
as the middle case.
A cheaper fund costs more and a dearer one less. So the middle case stays as a guess, which the
look-ups neither confirm nor replace.

US exchanges must publish what orders paid, stock by stock, under the SEC's Rule 605.
[Cboe's reports](https://www.cboe.com/markets/us/equities/regulation/605/bzx) (read) give the
average effective spread in cents, which is twice the gap between the price paid and the middle
of the quote. They were downloaded on 2026-12-28 and hold no share price. The figures below
cover 220 funds on two of Cboe's exchanges, BZX and EDGX, in January and July from July 2018 to
July 2026. They count orders of 100 shares or more that asked to trade at once.

**Table:** The spread paid on closed-end funds, averaged over each January and July from July 2018 to July 2026

| Fund | Cents a share | Percent at 5 dollars | Percent at 10 dollars | Percent at 20 dollars |
| --- | --- | --- | --- | --- |
| The middle fund | 2.03 | 0.41 | 0.20 | 0.10 |
| The average fund | 2.82 | 0.56 | 0.28 | 0.14 |
| Dearer than nine in ten | 5.29 | 1.06 | 0.53 | 0.26 |

At the average, only a fund priced below 2.82 dollars pays 1 percent. Two second-hand figures are
also under 1 percent.

- [A public research project](https://github.com/8W9aG/open-familyoffice/tree/83fe98a7b40b0a8ff4ff184052016a4920acae1d/registry/tickers)
  lists a spread for each of the same 220 funds, averaging 0.24 percent. One of its pages calls
  that half the spread, which would make it 0.48. It does not say which months it used. Its other
  pages print results of a discount rule on the unread years, so whoever writes a registration
  should not open them.
- A later draft of the rule's own paper gives a median of 0.678 percent for its sample, which
  ends in 2011. The file is no longer online.

The same project copies the borrowing fees Interactive Brokers listed for 2026-12-27
(second-hand). They average 3.6 percent a year with a median of 1.4, and 42 of the 220 funds cost
5 percent or more. The rule shorts the funds with the lowest forecasts, and nobody has checked
whether those are the dear ones.

**Table:** The chance in 100 that the regression version passes at 2.77, by spread and borrowing fee

| Spread | Fee a year | 14.75 years, full edge | 14.75 years, edge down 26 percent | 14.75 years, edge halved | 10.75 years, edge down 26 percent |
| --- | --- | --- | --- | --- | --- |
| 0.28 percent | 1 percent | 100 | 92 | 39 | 79 |
| 0.48 percent | 1 percent | 100 | 83 | 22 | 66 |
| 0.72 percent, the middle case | 1 percent | 99 | 64 | 9 | 46 |
| 0.28 percent | 3.6 percent | 99 | 64 | 9 | 46 |
| 0.48 percent | 3.6 percent | 96 | 45 | 3 | 30 |
| 0.72 percent | 3.6 percent | 87 | 24 | 1 | 16 |

Every row reads the turnover as one side. The 0.48 and the 3.6 are second-hand, and the 1 percent
fee is assumed.

**The spread alone does not stop the rule, but the two costs together could.** The search was to
stop at a spread of 1 percent, where the regression version passes 38 times in 100 with a quarter
off its edge. That line assumed the 1 percent fee. At a fee of 3.6 percent the same odds come at a
spread of 0.56 percent.

Seven limits apply.

1. The months from 2012 to June 2018 were not measured.
2. No share price was loaded, so what these funds pay in percent rests on an assumed price.
3. The 220 funds are the project's list. All of them traded in July 2018 and still trade, so funds
   that closed, funds launched later and some others are missing. Funds that closed may have cost
   more.
4. Traders pick moments when the spread is narrow, and a rule that must trade at month end may
   pay more.
5. Funds at deep discounts cost more. Flynn's two older figures above differ by a factor of 1.77,
   which would take 0.48 percent to 0.85.
6. Cboe's files for July 2026 hold no Nasdaq-listed stock, so six funds have 16 months rather than
   17. Leaving that month out moves the average by less than a tenth of a cent. Cboe has withdrawn
   its reports for the three months after it as inaccurate.
7. The fees are one day's list, years after most of the span a test would use.

### What argues against it

1. **Its borrowing fee is unknown for the years it would be tested on**, and the tables above
   show that costs decide the result. The spread is measured only in cents, from July 2018, on
   funds that survived.
2. **The regression version has the higher t at only one of five settings.** The paper varies
   how many months of history a fund needs, from 36 to 240 (table VIII). That one is 120, the
   setting quoted here.
3. **Nobody is named as the one who pays**, which the first item of the bar asks for.
4. **The short leg's supply and price are unknown.** Another Flynn paper says closed-end funds
   are [almost never held by the large lenders](https://www.vassar.edu/sites/default/files/2021-07/economics-VCEWP63.pdf)
   (read), though it still found heavy short selling, and more of it at premiums. The one list of
   fees found covers a single day in 2026.
5. **The paper trades at a price nobody could act on.** It reads the month-end gap and trades
   at that same month-end price, while a fund publishes its asset value after the close. This is
   the search's reading of the method.
6. **Its own tables disagree.** The regression version returns 17.3 percent in table VI
   and 15.8 percent at the same setting in table VIII.
7. **It has been public since 2014**, so some of the edge has probably gone.
8. **Another study may still cover part of the years.** Alexander and Peterson studied
   [short selling and fund premiums over 2010 to 2015](https://ideas.repec.org/a/eee/finmar/v33y2017icp124-142.html)
   (abstract read). The abstract asks what heavy short selling does to a fund's premium over the
   next five days, which is a different test. The text sits behind
   [the publisher's login](https://doi.org/10.1016/j.finmar.2016.08.001), so a side test of this
   rule is still possible. In that case 10.75 years are left, and at 2.77 and the middle cost the
   regression version passes 93, 46 and 6 times in 100 rather than 99, 64 and 9.
9. **Different rules on the same discounts do cover the span.** Examples are
   [a long-only fund from 2012](https://fundresearch.fidelity.com/mutual-funds/summary/85520V434)
   (second-hand),
   [a study of 1995 to 2023](https://jfi-aof.org/index.php/jfi/article/download/10610/11385)
   (read), and the public project above, which ran its own weekly rule through December 2026. If
   "the same rule" were read that widely, nothing would be unread. These pages show results on the
   unread years, so whoever chooses the version to test should not open them.
10. **It holds little money.** The funds the regression version traded averaged about 307
    million dollars (table VI).

### What the data costs

The test needs daily unadjusted prices, distributions and asset values for US closed-end
funds since at least 2002, including funds that later closed. A registration would also have
to fix the date each asset value became public, whether later corrections are used, and the
last payout of a fund that closed. The paper's own fit uses years before 2002, so a test on
less history is a variant of the published rule.

- **Prices have a known cost.** Sharadar sells them, closed funds included, from December
  1997 for [39 dollars a month or 299 a year](https://sharadar.com/prices) (read). Its
  [terms](https://sharadar.com/terms) let a buyer keep the files only after an annual plan or
  twelve monthly payments, so the real price is 299 dollars. They also limit what a hosted AI
  service may be shown to short excerpts (read).
- **Asset values of closed funds are the gap.** CEFData sells
  [prices and asset values, and takes individuals](https://cefdata.com/data-page) (read). It
  sends a price guide and a trial file on request, which the owner would have to ask for. The
  page does not say whether it keeps funds that closed.
- **Borrowing fees for past years were not found from any seller.**
- **Storing either series needs its own ruling.** Neither seller lets its files be republished,
  and [the design doc](design.md) asks the owner to decide on each licensed series.

## The two behind it

### The gap between a coin and its perpetual future

A perpetual future never expires, and a regular payment between its two sides pulls it
back to the coin's price. He, Manela, Ross and von Wachter trade the gap when it is wider
than fees allow ([Fundamentals of Perpetual Futures](https://arxiv.org/pdf/2212.06888),
version 7, read). Traders who want leverage pay for it. After fees and spread they report
a Sharpe ratio of 3.27 on bitcoin and 4.45 on ether, over January 2020 to 11 March 2024.

Only 2.55 years are unread. The printed ratio for bitcoin would need 2.53, but it is
scaled up from hours. The paper's own t of 5.85 over 4.17 years implies about 2.86, which
needs 3.3 years. That t is on the part of the return that market factors do not explain.
Ether and BNB come out the same way, so it falls short at 5.200. At 2.77 each coin
would pass about 96 times in 100, and 31 or 32 at half the ratio after fees.

Against it, the paper finds the gap shrinking through its sample. It assumes resting
orders fill at hourly prices, and it leaves out a failed exchange. Two studies of other rules
on the same gap run to May 2025 (second-hand), and a third, by Dai, Li and Yang, was found with
no dates. Whether a US person may use the exchange was not checked. Binance's
[price archive is free](https://github.com/binance/binance-public-data) (read), under terms
that limit passing it on.

### Commodity curve momentum

This rule goes long one contract and short another on the same commodity, by which of the
two has done better, and holds a month. A 2023 paper reports 0.82 to 0.99 after costs over
1992 to June 2019 ([Bianchi, Fan, Miffre and Zhang, table 5](https://arxiv.org/pdf/2308.00383),
read). An earlier one starts in 1989 (second-hand).

It would have 16.25 unread years. Nine are 1980 to 1988, from where Norgate's futures begin
([270 dollars a year](https://norgatedata.com/futurespackage.php), read), and those cost more
to trade. It needs 27.6 to 40.2 years at 5.200, and 7.8 to 11.4 at 2.77. At 2.77 it would pass
71 to 89 times in 100, and 13 at half the lower ratio. Its 7.25 years since 2019 are too
few on their own at either mark. This repository has already computed on gasoline spreads to
April 2024, so a test would leave gasoline out. Who pays was not read.

## What was ruled out

The twelve families were
[posted on the issue](https://github.com/l3a0/quantitative-trading/issues/848) before any
source was opened. "Needs" is the years
needed at 5.200 if the ratio held exactly. A row that has years enough at 2.77 but not at
5.200 says so. The study dates in the last column are mostly second-hand.

**Table:** Rules looked at in each family, and what stopped them

| Family | Rule and source | Sharpe | Needs | What stopped it |
| --- | --- | --- | --- | --- |
| 1. Trend | [A century of trend following](https://fairmodel.econ.yale.edu/ec439/hurst.pdf) | 0.76 after costs and fund fees, about 1.13 without the fees | 46.8, or 21.0 | published from 1880 to 2016, and a sister series runs on |
| 1. Trend | [Trend on less-traded markets](https://quantpedia.com/?p=4233) (second-hand) | 1.60 before costs | 10.6 | at most 8.74 unread years, from 2018. They are enough at 2.77 on this ratio, which leaves costs out |
| 2. Carry | [Carry across asset classes](https://research-api.cbs.dk/ws/files/57294842/lasse_heje_pedersen_et_al_carry_acceptedmanuscript.pdf) | 1.2 before costs | 18.8 | a published series starts in 1926 |
| 3. Commodity curve | [Forecast slope spreads](https://arxiv.org/pdf/2308.00383) | 1.04 at the cheapest cost, 0.44 at the other two | 25.0, or 139.7 | 19.25 unread years, enough at 2.77 only at the cheapest cost, and 0.20 after the 2008 crisis |
| 3. Commodity curve | [Basis momentum](https://conference.nber.org/conf_papers/f89296/f89296.pdf) | 0.88 before costs | 34.9 | 7.25 unread years |
| 4. Stock factors | [Value, momentum and profitability](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf) | 0.88 after costs | 34.9 | US factor series are published to the present |
| 4. Stock factors | [Value and momentum everywhere](https://pages.stern.nyu.edu/%7Elpederse/papers/ValMomEverywhere.pdf) | 1.45 before costs | 12.9 | its authors publish the series from 1972 to now |
| 5. Calendar | [The day before a Fed meeting](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf) | 1.14 before costs | 20.8 | studied from 1960 on |
| 6. Volatility | [Short calls, hedged daily](https://abramofranchetti.github.io/FireSWR/covered_call/Covered%20Calls%20Uncovered.pdf) | 1.0 before costs | 27.0 | its study reads 1996 to 2014. Index options start in 1983, and the 13 years up to March 1996 would be enough at 2.77 on this ratio, which leaves costs out. Whether another study read those years was not checked. The sibling's option tests read the years after 2014 |
| 7. Bonds | [Month-end Treasury buying](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf) | 1.07 on fitted prices | 23.6 | only 1961 to 1989 is unread, when spreads were several times wider |
| 7. Bonds | [The Treasury auction cycle](https://www.fmg.ac.uk/sites/default/files/publications/DP684.pdf) | 0.95 after costs, 1998 to 2008 | 30.0 | studied from 1980 to 2024 |
| 8. Fund flows | [Ahead of the Goldman commodity roll](https://academiccommons.columbia.edu/doi/10.7916/D8DR32JG/download) | 2.75 before costs, 2000 to 2010 | 3.6 | [the roll's price impact fell over 80 percent](https://scotthirwin.com/wp-content/uploads/2022/02/Irwin_Sanders_Yan_AEPP_All.pdf) by 2012 to 2019, so the old ratio does not describe the 6.75 unread years |
| 8. Fund flows | [Ahead of stock and bond rebalancing](https://www.edhec.edu/sites/default/files/2026-03/Scientific%20paper.%20ssrn-5122748.pdf) | 1.11 before costs | 21.9 | studied to 2023 |
| 9. Seasonals | none with a high ratio after costs | none | none | Chan's two are [already run here](candidate-ranking.md#the-ranking) |
| 10. Intraday | [Breaking out of the day's usual range, on SPY](https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content) | 1.33 after costs | 15.3 | about 450 trades a year, so each extra 0.01 percent a side takes about 0.6 off the ratio. SPY's earlier years were read here |
| 10. Intraday | The same rule on [33 futures](https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content) (question 13) | 1.65, before or after costs not stated | 9.9 | years before 2007 look unread and are enough on the printed ratio. The average market alone scores 0.60, and the wider spreads of those years would hit a rule that trades this often. That cost was reasoned, not measured |
| 10. Intraday | [The last half hour](https://www3.nd.edu/%7Ezda/intramom.pdf) | 1.73 before costs, stock futures | 9.0 | studied from 1974 to 2020. The 5.74 years since are enough at 2.77 on this ratio, which leaves costs out |
| 10. Overnight | [The overnight drift](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf) | 1.1 after costs | 22.3 | studied to 2025 |
| 10. Stocks intraday | [Opening range breakout](https://zenodo.org/records/25404512) | 0.66 at one cent a share | 62.1 | the printed 2.81 charges commission only |
| 11. Corporate events | [Drift after earnings](https://www.kentdaniel.net/papers/published/DHS_2019_06_10.pdf) | 1.21 before costs, about 0.41 after | 160.9 | published from 1972 to 2024 |
| 11. Corporate events | [Merger arbitrage](https://www.johnhcochrane.com/s/mitchell-pulvino-characteristics-of-risk-and-return-JF.pdf) | 0.57 after costs | 83.2 | an index covers 1990 on |
| 12. Crypto | [Trend across coins](https://abarbon.com/papers/catching-crypto-trends) | above 1.5 after fees | 12.0 at 1.5 | published from 2015 to 2025, and little trading came before |
| 12. Crypto | [The dated bitcoin future against the coin](https://www.bis.org/publications/working-paper-1087-crypto-carry.pdf) | 0.6 before costs | 75.1 | the ratio is too low |
| Outside the list | [Stock residuals that revert](https://math.nyu.edu/%7Eavellane/AvellanedaLeeStatArb20090616.pdf) | 1.44 after 5 bp a side | 13.0 | only years before 1997 are unread, when trading cost several times that |

Every ratio not marked second-hand comes from a page this search opened. Two were worked out from a
printed t and its span: the 0.88 after costs, and the 0.41, which is for a similar rule. The dates in the last column mix read and second-hand.

## The mark for one test on unread years

**A rule tested once on unread years is judged by the number of such tests run, itself
included.** The owner ruled so on 2026-12-28
([the ruling](https://github.com/l3a0/quantitative-trading/issues/852#issuecomment-8165073629)),
before any price was loaded for the next test, and the ruling holds for every later one.

### How the mark is set

Seven such tests have run in this repository, its sibling and the platform. The next is the
eighth, and its mark is 2.77. [The ranking names each one](candidate-ranking.md#the-tests-in-the-count),
and says what was left out and why. Each further test raises the mark, to 3.05 at twenty and
3.32 at fifty. A registration counts once, and names the one result that decides a pass before it
runs.

A figure on years a search had read is compared with 5.200 and cannot pass, even where the search
read them only in part. The same holds for years inside the rule's published record. A t before
costs cannot pass either. A second test of the same rule keeps 5.200. [The ranking lists all that the lower mark needs](candidate-ranking.md#the-tests-in-the-count).
The ruling registers no rule and approves no purchase of data.

### Why the platform's own bar was 0.40

The platform's first strategy, `chan_bollinger`, was tested once on 2012 to 2026 against a
bar of [a Sharpe ratio of 0.40](https://github.com/l3a0/ithildin-runtime/issues/41#issuecomment-8159085938),
and scored 0.08. Its record calls that figure in-sample, because parts of those years had been
read before. The bars answer different questions.

**Table:** The three bars on the same 14.1 years

| Bar | What it allows for | As a t | As a Sharpe ratio |
| --- | --- | --- | --- |
| The platform's | one test, with a 5 percent chance that a worthless rule passes | 1.50 | 0.40 |
| This repository's, for years already searched | 228,274 tries, with a 2.3 percent chance that any worthless one passes | 5.200 | 1.38 |
| This repository's, for one test on unread years | the eighth such test, at an eighth of 2.3 percent | 2.77 | 0.74 |

The platform set 0.40 by simulation, which is why it differs from the 0.44 a normal
approximation gives. It counted none of the searching that came before the test. The last row is
there for comparison. Parts of these years had been read, so by this repository's rule that test
could not have passed at any mark.

### The case for it

The mark guards against picking the luckiest of many tries. A try inflates a result only on
the data it was tried on. The ranking already lets a rule pass only on years no search had
loaded, so the 228,274 tries cannot have flattered the result there. Counting them again
charges for a risk the unread years already remove.

Statistics treats a second stage this way. When the second stage's results are independent
of the first's,
[only the tests run in the second stage are counted](https://arxiv.org/pdf/2406.17466)
(Jonker and co-authors, read).

### The case against it

1. **It came after nothing passed.** A bar lowered to let a favourite through is worth
   nothing. The answer is that the owner ruled before any price was loaded, and that the
   ruling applies to every later test.
2. **This search has already seen results on these years.** Search pages showed figures for two
   related closed-end fund rules after 2011, before this rule was put first, and the later look-ups
   saw others ([the list of what was seen](#what-this-search-cannot-say)). That weakens the
   independence the case above rests on, by an unknown amount.
3. **Past years are not truly unseen by anyone.** Harvey, Liu and Zhu warn that
   [data everybody can already look at](https://people.duke.edu/%7Echarvey/Research/Published_Papers/P118_and_the_cross.PDF)
   makes a historical holdout weaker than a test on the future (read). They ask for a t above
   3.0 for a newly found factor.
4. **False passes get more likely.** A worthless rule passes the eighth test about once in 350, rather
   than one in about ten million. The chances add up with each
   test, and nothing caps their sum. The eighth to the fiftieth together add about 4 in 100.

A pass would still not mean the rule is worth money. That stays a question for the owner's
board.

## What comes next

**The closed-end fund rule is the first of this search's rules to look at, and it is not yet
worth a test.** The owner orders rules by unread years over the years needed. At the middle
cost the regression version has 3.3 times the years it needs, against 2.7 for the perpetual
gap. The perpetual gap goes first instead in any of these cases.

1. The 2010 to 2015 study ran the same rule. The closed-end fund rule then has 2.4 times, at
   the middle cost. The study's abstract describes a different test.
2. These funds' spread is 0.9 percent or more, with the turnover read as one side and the 1
   percent borrowing fee kept. The harsh case, at 1.3 percent, has 1.7 times. The average fund's
   spread is lower than that at 5 dollars a share or more.
3. Borrowing costs more than about 4.6 percent a year at a spread of 0.28 percent, 3.4 at 0.48 or
   2.0 at 0.72. The one list of fees averages 3.6, so this case is open.

[Issue 854](https://github.com/l3a0/quantitative-trading/issues/854) did the two free look-ups
that came first, and neither stops the rule by itself. So the order of work is this.

1. Ask CEFData for its price guide and whether closed funds are kept. Stop if they are not. This
   is the owner's to ask.
2. The owner rules on buying and storing the data. The search's stop on cost still holds: a spread
   of 1 percent at a 1 percent fee, or 0.56 percent at 3.6.
3. If the owner approves the test, register one version, chosen before any price is loaded, and
   run it once. The registration fixes the borrowing fee it charges, because no seller of past fees
   was found. Whoever chooses the version should not have seen the results
   [listed below](#what-this-search-cannot-say), and the registration says who saw them.

Reading the 2010 to 2015 study would settle its case. It takes a library login or the price of
one article, which was not checked. It shows results on the unread years, so its reader should not
be the one who chooses the version.

**The new mark also gives more of the ranking's own rows enough unread years.** One or two of them
rank ahead of the closed-end fund rule at the middle cost, and
[the ranking lists them](candidate-ranking.md#what-the-new-mark-changes-here). At a spread of 0.48
percent and a fee of 3.6, Entries 28 and 31 would too, though Entry 31's figure leaves out its costs.
[Issue 855](https://github.com/l3a0/quantitative-trading/issues/855) reads them, and could put one
of them first.

## What the platform would have to add

[l3a0/ithildin-runtime](https://github.com/l3a0/ithildin-runtime)'s fit played no part in the
search. If the closed-end fund rule were chosen and passed, this work would follow.

1. Prices, distributions and asset values for a few hundred closed-end funds.
2. A list of funds that changes as they open, close and merge.
3. A check that a share can be borrowed, and its fee, before each short.
4. A monthly rebalance across dozens of small funds, long and short.
5. A record of spread and order size for each fund, since many trade thinly.

## What this search cannot say

1. **It is not a proof that no rule exists.** It read public pages for one day. Practitioner
   books by Kaufman, Williams, Connors and others were not opened.
2. **Some sources refused automated reading and were not read.** They include SSRN, Wiley,
   ScienceDirect, Quantpedia, CEF Connect, and several papers at NBER and CEPR. Two leads were
   left there: the overnight reversal in futures by Della Corte and co-authors, and price moves
   around changes to European stock indices. The later look-ups were refused by SEC.gov, an
   Auckland University copy of a 2024 paper on closed-end funds, a University of Memphis thesis and
   an Emerald article.
3. **Some results on unread years were seen in passing.** None is a result of the rule above,
   and none was used. The public project's spreads, fees and list of funds were. A registration
   should disclose what was seen.
   1. Search pages showed figures for a long-only closed-end fund strategy after 2011 and a
      different closed-end fund rule over 2004 to 2026.
   2. The later look-ups saw the public project's results for its own discount rule through
      December 2026, with remarks on which years drove them, and recent price moves in two funds.
      They also saw the five-day result of the 2010 to 2015 study and a finding on municipal funds
      in January. [The issue](https://github.com/l3a0/quantitative-trading/issues/854#issuecomment-8165414435)
      lists all of it without the figures.
4. **Unread means unread as far as this search found.** A study nobody here came across would
   shorten a span.
5. **The odds assume the published ratio and a normal distribution.** Both flatter a rule whose
   returns have rare large losses.
