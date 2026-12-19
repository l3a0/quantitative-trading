# Book notes

Kindle highlights from the books this repo replicates, quoted verbatim and
cited by Kindle location.

**Table:** The book notes and their editions

| Note | Book | Edition | Highlights |
| --- | --- | --- | --- |
| [algorithmic-trading.md](algorithmic-trading.md) | *Algorithmic Trading: Winning Strategies and Their Rationale* | 1st, Wiley, 2013 | 301 |
| [quantitative-trading.md](quantitative-trading.md) | *Quantitative Trading: How to Build Your Own Algorithmic Trading Business* | 2nd (Revised), Wiley, 2021 | 235 |

Both files came from the sibling
[trading-strategies](https://github.com/l3a0/trading-strategies) repo, byte for
byte. The *Algorithmic Trading* note is that repo's
`research/book-notes/algorithmic-trading.md` at `7612281`, and it landed here
with [PR #263](https://github.com/l3a0/quantitative-trading/pull/263), with
nothing changed on the way over. It came because
[issue 20](https://github.com/l3a0/quantitative-trading/issues/20) replicates
that book's Example 7.2, which is the first replication here from Chan's second
book. The sibling also holds notes for four other authors. They stayed there,
because nothing here replicates those books.

Mind the edition. The *Quantitative Trading* notes are the revised second
edition of 2021, read in the Kindle edition of its 2026 issue, whose arabic
page numbers match the 2021 hardcover's. The blog posts cite it by those
pages, while this repo's other citations of chapter and page numbers for that
book come from the first edition of 2009. The two are not interchangeable, and these notes are what showed it:
the GLD/GDX chapter labels this repo uses throughout turn out to be
first-edition shorthand, because in this edition both printouts belong to one
Chapter 7 example and Chapter 3 defers the analysis at location 1862.
[docs/design.md](../../docs/design.md) carries the argument and what survives
it.

## What the notes carry

They hold some of the published figures a replication tries to match, and not
all of them. Chan's GLD/GDX hedge of 1.6766 and his KO/PEP return correlation
of 0.4849 are both quoted here. His CADF statistic of -3.357, his KO/PEP hedge
of 1.0114 and its statistic of -2.14 are not: a highlight covers the sentences
somebody marked, which is a different set from the numbers a replication ends
up chasing. Where a figure is here, this is where it traces to.

Examples 7.6 and 7.7 are absent the same way, and more completely. None of the
figures their four printouts give is here, the third January's 0.0881 and
0.088486 included, because every one is printed beside code. The replication log's Entry 7 traces each to the script
and commit that prints it, or to the owner's reading of the revised edition
recorded on
[issue 18](https://github.com/l3a0/quantitative-trading/issues/18#issuecomment-5960594931).

*Algorithmic Trading*'s Example 4.1 is the plain case. Every figure its entry
quotes from the book is here: the 8.7 percent and 1.5 at location 1974, the
mirror's 46 percent and 1.27 and its steeper drawdown at 1993, and the same
8.7 percent called an annualized average return at 3509. The script `bog.m`
repeats the first two in its closing comment and prints nothing the book
lacks. The replication log's Entry 18 traces each.

*Algorithmic Trading*'s Example 7.2 is the opposite case. Its two book
figures, its denominator of 30 and its levered 27 percent all sit at location
3024, while the figures its script prints sit in `pead.m` and nowhere in the
book. The replication log's Entry 12 traces each to one or the other.

Examples 4.3 and 4.4 of the same book split the same way. The six figures the
book prints are here: 13.7 percent and 1.3 and the 30 and 11 percent of 2008
and 2011 at location 2110, 73 percent and 4.7 at 2135, and 4.7 again at 2890.
The two figures `andrewlo_2007_2012.m` prints for Example 4.4, 0.731553 and
4.713284, sit in its closing comment and nowhere in the book. The replication
log's Entry 19 traces each to one or the other.

Examples 2.1 to 2.5 split the same way. The book's figures are here: the ADF
statistic of about −1.84 and the 10 percent critical value of −2.594 at
location 1114, H of 0.49 at 1119, and the half-life of 115 days at 1193 and
again at 1347. The six decimals of `stationarityTests.m`'s comments, −1.840744,
0.994120, the 1 and 5 percent critical values, the variance ratio's 0.367281
and 115.209794, sit in the script and nowhere in the book. The replication
log's Entry 22 traces each to one or the other.

Example 7.4 splits the same way. Its setup at location 4034 and its result at
4051 are here, including the 2 and 4 percent and Chan's account of the gap
between them as round-off. The figures its four programs print are not,
because the book prints them beside code: the first edition's −1.8099, the
revised MATLAB's 0.020205 and 0.211120, and the three 17-digit figures the
revised Python and R both print. The replication log's Entry 13 traces each to
its script or to the revised edition's page.

Example 3.8 is absent in both ways. Its setup sentence at location 2233 and
its closing exercise at 2236 are here, and the sentence carrying its result,
that both Sharpe ratios turn "very positive", is not. That sentence traces to
the owner's reading of p. 78, recorded on
[issue 17](https://github.com/l3a0/quantitative-trading/issues/17#issuecomment-5960534071).
The four figures Chan's notebooks print for Examples 3.7 and 3.8 are not here
either, because the book prints none of them. The replication log's Entry 10
traces each to the notebook and the repost it was read at.

Example 7.1 splits the same way. Its setup is here, at locations 3428, 3444,
3479 and 3517: the grid, the rules, the span and split, the features and the
model. Its results are not. The p. 146 table of Chan's eight figures and his
sentence that every other metric improves sit beside code and a figure, and the
endnote's recursions are rendered as images. The replication log's Entry 16
traces each to the pages read in the Kindle Cloud Reader on 2026-11-01,
which replace the screen labels of 2026-10-03 recorded on
[issue 23](https://github.com/l3a0/quantitative-trading/issues/23).

*Algorithmic Trading*'s Example 6.2 splits the same way as its Example 7.2.
Its two 2007 figures, its −30 percent for 2008 and 2009 and its sentence that
the return "did stabilize" afterwards all sit at location 2800, while the five
figures its script's closing comment records sit in `kentdaniel.m` and nowhere
in the book. The replication log's Entry 17 traces each to one or the other.

*Algorithmic Trading*'s Example 3.1 splits the same way, with one figure
that disagrees. Location 1505 prints the price spread's "about 10.9 percent"
and "about 0.59", the log price spread's 9 percent and 0.5, and the ratio's
"negative APR" with no number. The six-decimal figures sit in the closing
comments of `PriceSpread.m`, `LogPriceSpread.m` and `Ratio.m` and nowhere in
the book. The book's 10.9 percent is not its script's 0.108335 rounded. The
replication log's Entry 21 traces each to one or the other.

*Algorithmic Trading*'s Example 3.2 splits the same way, and here the book's
figures are its script's rounded. Location 1559 prints "APR = 17.8 percent,
and Sharpe ratio of 0.96" and calls the result "quite an improvement" on the
linear rule. The six-decimal figures, 0.178249 and 0.964673, sit in the
comment under `bollinger.m`'s `fprintf` and nowhere in the book. The replication
log's Entry 26 traces each to one or the other.

*Algorithmic Trading*'s Examples 2.6 to 2.8 split the same way as its
Example 7.2. The book's four figures are here: the CADF statistic of "about
–3.64" at location 1292, the half-life of 23 days at 1347, and the APR of 12.6
percent and Sharpe ratio of 1.4 at 1368. So are the claims at 1324 and 1337
about how many cointegrating relations each Johansen statistic finds. The
figures `cointegrationTests.m` prints sit in its comments and nowhere in the
book: −3.64346635, every Johansen statistic, critical value, eigenvalue and
eigenvector, the half-life of 22.662578, and 0.125739 and 1.391310. The
replication log's Entry 23 traces each to one or the other.

*Algorithmic Trading*'s Example 4.2 splits the same way. The book's 98
stocks, its APR of 4.5 percent and Sharpe ratio of 1.3, and its claims of
cointegration "with better than 95 percent probability" and of two
cointegrating relations are here, at location 2035. The figures `indexArb.m`
prints sit in its comments and nowhere in the book: every Johansen statistic
and critical value for the basket against SPY, its eigenvectors, and 0.044930
and 1.319397. The replication log's Entry 24 traces each to one or the other.

*Algorithmic Trading*'s Example 5.1 splits the same way. The book's figures
are here, at location 2237: the APR of 11 percent, the Sharpe ratio of 1.6, and
the window from December 18, 2009, to April 26, 2012. The figures
`AUDCAD_unequal.m` prints, 0.112410, 1.610890 and a Kelly leverage of
23.845328, sit in its comments and nowhere in the book. The replication log's
Entry 25 traces each to one or the other.

*Algorithmic Trading*'s Example 5.3 splits a third way, because its script
records no figure. The book's are here: the whole of Table 5.1 in the
recovered text of location 2399, with the corn row repeated at 2444, and
Figure 5.5's first day, November 22, 2004, in the same passage. The claims at
2399 and 2683 about which roll returns outweigh their spot returns are here
too. `estimateFuturesReturns.m` prints its two figures and keeps neither in
its comments. Chan's 2018 Python port of it does, for corn alone:
`0.02805562210100287` and `-0.12775650227459556` sit in its comments and
nowhere in the book. The replication log's Entry 27 traces each to one or the
other.

*Algorithmic Trading*'s VX against ES, in its Chapter 5, splits the same third
way, because `VX_ES.m` records no figure either. All four figures the book
prints are here, at location 2559: the hedge of 0.3906, the residual
deviation of $2,047, and the APR of 12.3 percent and Sharpe ratio of 1.4 on
the test set from July 29, 2010, to May 8, 2012.
The script prints none of them, and no script that ships computes the trade.
The replication log's Entry 28 traces each to the run that reaches it.

*Algorithmic Trading*'s Example 5.2 splits the same way as its Example 5.1.
The book's five figures are here, at location 2303: the APR of 6.2 percent and
Sharpe ratio of 0.54 with rollover interest, the 6.7 percent and 0.58 without
it, and the annualised rollover of "almost 5 percent". The two figures
`AUDCAD_daily.m` prints, 0.061564 and 0.541802, sit in its closing comment and
nowhere in the book. The replication log's Entry 30 traces each to one or the
other.

*Algorithmic Trading*'s crude oil rule, in its Chapter 6, is the opposite
case: both figures are in the book and in the script. The APR of 12 percent
and the Sharpe ratio of 1.1 sit at location 2701. `CL_rev.m` computes them,
and the comment under its `fprintf` records `APR=0.117600 Sharpe=1.100368`,
which rounds to both. The replication log's Entry 31 traces both to the
script's run.

*Algorithmic Trading*'s Kalman filter on EWA and EWC, in its Chapter 3, splits
the same way as its Example 3.2, and the book's figures are its script's
rounded. Location 1726 prints "a reasonable APR of 26.2 percent and a Sharpe
ratio of 2.4", and makes the two claims about the filter's slope and intercept.
The six-decimal figures, 0.262252 and 2.361162, sit in the closing comment of
`KF_beta_EWA_EWC.m` and nowhere in the book. The filter's equations are absent
the second way described below, as Examples 8.1 and 8.2's are. Locations 1658
and 1760 are here, and each equation survives in them only as its number, such
as "(3.5)". Box 3.1, which carries the equations the script labels 3.7 to
3.12, is not among the highlights. The replication log's Entry 32 traces each
figure to one or the other.

*Algorithmic Trading*'s Example 6.1 splits the way Examples 2.1 to 2.5 do. The
book's figures are here: the 250/25 correlation of 0.27 with a p-value of 0.02
at location 2659, H of 0.44 and the variance ratio test's failure to reject at
2646, and the Sharpe ratio of 1, the APR of 1.7 percent and the maximum
drawdown of 2.5 percent from June 1, 2004, to May 11, 2012, at 2668. The
figures `TU_mom.m`'s comment prints, 0.0167 twice, 1.04, −0.024847, 343 days
and a Kelly f of 64.919535, sit in the script and nowhere in the book. Table
6.2 is named at 2668 and none of its rows is here. The replication log's
Entry 33 traces each figure to one or the other.

*Algorithmic Trading*'s Example 5.4 splits the same way as its Example 6.1.
The book's figures are here: the half-life of 36 days and the claim that CL's
12-month log calendar spread is "stationary with 99 percent probability" at
location 2461, and the APR of 8.3 percent and Sharpe ratio of 1.3 from January
2, 2008, to August 13, 2012, at 2461 and again at 2471. Location 2471 holds a
pair for "3 months (61 trading days)", while `calendarSpdsMeanReversion.m`
sets `holddays=3*21`, which is 63. The figures the script's comments print,
a half-life of 36.394034, an APR of 0.083406, a Sharpe ratio of 1.288661, a
maximum drawdown of −0.053222 and a longest drawdown of 206 days, sit in the
script and nowhere in the book. The replication log's Entry 34
traces each figure to one or the other.

Every figure of *Algorithmic Trading*'s VX calendar spread, in its Chapter 5,
is in the book and none is in a script, the opposite of Example 5.4, whose
six-decimal figures sit in the script and nowhere in the book. The claim that
the ratio of back to front is "stationary with a 99 percent probability", the
APR of 17.7 percent and Sharpe ratio of 1.5 from
October 27, 2008, to April 23, 2012, and the claim that it "performed much
more poorly prior to October 2008" are all here, at location 2502. No script
ships under the experiment's own name. `calendarSpdsMeanReversion.m` carries a
commented-out load of the VX strip, and its comments print CL's figures, not
VX's. The replication log's Entry 35 traces each figure to the rows run
against it.

The revision of Example 6.1 that trades the lagged roll return has the
same shape as the VX calendar spread, with every figure in the book and none
in a script. Location
2690 prints the threshold of 3 percent, the window from January 2, 2009, to
August 13, 2012, an APR of 2.5 percent, a Sharpe ratio of 2.1 and a maximum
drawdown of 1.1 percent, and no script ships for it. So the notes are the only
source of those figures, and the replication log's Entry 36 cites location
2690 for each of them.

*Algorithmic Trading*'s Example 1.1 splits the same way as its Example 6.1.
The book's figures are here: the count of 1,166 of 10,000 random return sets
at location 665, repeated as 12 percent at 2923, "not a single sample out of
100,000" at 672, and the reading that high kurtosis favors momentum at 674.
Location 606 defines the Gaussian statistic and prints no value for it, and
locations 616 to 652 and 669 describe the three tests without a figure. The
Gaussian statistic of 2.93 and the randomized-returns p-value of 0.027500 sit
in the comments of `TU_mom_hypothesisTest.m` and nowhere in the book. The
replication log's Entry 37 traces each figure to one or the other.

The trade of GLD against gold futures splits the way Example 6.1 does. The
book's figures are here: gold futures' roll return of −4.9 percent annualized
from December 1982 to May 2004, the annualized return of 1.9 percent and the
maximum drawdown of 0.8 percent from August 3, 2007, to August 2, 2010, and
the financing cost "not very different from 1.9 percent", all at location 2718,
and the caveat about GC's 1:30 p.m. settlement at location 2730. The figures
the closing comment of `GLD_GC.m` prints, 0.0190, −.07, 0.0191, −0.008247 and
91 days, sit in the script and nowhere in the book. The replication log's
Entry 38 traces each figure to one or the other.

*Algorithmic Trading*'s XLE against USO trade splits the same way as its
Example 6.1. The book's figures are here: the APR of "a very respectable 16
percent" from April 26, 2006, to April 9, 2012, and the Sharpe ratio of
"about 1", both at location 2734, which also names Figure 6.3. Locations 2326
and 2718 say what contango is, and locations 1939 and 2385 give the book's
argument for XLE standing in for crude's spot price and USO for its
futures. The figures `XLE_CL_rollReturn.m`'s comment prints, an average
annual return of 0.1592, a Sharpe ratio of 1.05, an APR of 0.1591, a
maximum drawdown of −0.192321 and a longest drawdown of 487 days, sit in the
script and nowhere in the book. The replication log's
Entry 39 traces each figure to one or the other.

*Algorithmic Trading*'s Example 7.1 splits the same way. The book's figures
are here: the APR of 13 percent and the Sharpe ratio of 1.4 on FSTX from
July 16, 2004, to May 17, 2012, at location 2965, which also describes the
rule as buying an upward jump and shorting a downward one. Location 2971 is
the example's caption. Location 3509 quotes the same figures as around 13
percent and 1.4, calling the first an annualized average return, before
filtering the rule on the VIX. The figures `gapFutures_FSTX.m`'s comment
records, an APR of 0.1327 and a Sharpe ratio of 1.44, sit in the script and
nowhere in the book. The replication
log's Entry 40 traces each figure to one or the other.

*Algorithmic Trading*'s VX against ES trade on VX's roll return, after Simon
and Campasano, splits the same way. The book's figures are here: the rule,
with its hedge of 0.3906 VX contracts per ES contract, and the APR of 6.9
percent and Sharpe ratio of 1 from July 29, 2010, to May 7, 2012, all at
location 2754, which also names Figure 6.4. Location 2747 says why ES can
stand in for VIX, which no ETF holds. `VX_ES_rollreturn.m`'s comments print
two blocks of figures, which sit in the script and nowhere in the book. Lines
81 to 82 print an APR of 0.069065, a Sharpe ratio of 1.002020, a maximum
drawdown of −0.075683 and a longest drawdown of 259 days for the 0.3906
hedge, the rule the text describes. Lines 86 to 88 print 0.293906, 3.263952,
−0.035798 and 59 days for one VX contract per ES contract, the rule the
script ships. The replication log's Entry 41 traces each figure to one or the
other.

*Algorithmic Trading*'s Chapter 8 leverage boxes take every figure from the
book, because `monteCarloOptimLeverage.m` carries no comment giving a value.
Location 3342 holds the Kelly leverage of 18.4, the Pearson type of 4, the
optimum of 19 from `fminbnd`, the most negative simulated return of −0.0331
and the ruin leverage of 30.2. Location 3379 holds the historical optimum of
18.4. Location 3399 holds the unconstrained optimum of 19.2 and the
drawdowns of −0.999 at it, −0.963 at half of it and about −0.5 at about 2.7.
Location 3438 holds the growth rates of 0.002484 and 0.002525 and the
drawdown of 0.9. Location 3426 describes the CPPI scheme and prints no
figure. The replication log's Entry 43 traces each figure to its location.

*Algorithmic Trading*'s VIX filter takes every figure from the book too,
because no script ships for it. Location 3509 holds the threshold of 35, buy
on gap's 17.2 percent and Sharpe ratio of 1.4 on the days after the VIX closed
above it, and FSTX's 2.6 percent and 0.16 on the same days. The replication
log's Entry 47 traces each figure to its location.

*Algorithmic Trading*'s Examples 8.1 and 8.2 are absent the second way
described below. Every figure their prose prints is here, at locations 3216
and 3287. Equations 8.1 to 8.4 are not, because the book renders each as an
image. The prose around them fixes their content, and location 3319 gives the
one-strategy growth rate inline, with its variance recovered as `m2` where
`s2` belongs. Whether Equation 8.3's image prints a value is not known from
here, which is why the replication log's Entry 20 row 11 carries no published
figure.

A second kind of absence turns up in *Quantitative Trading*'s Example 6.2, and
it costs more than a
missing figure. Every number that example prints is here. Its levered growth
formula is not, because the book renders that equation as an image at location
2849 and a highlight captures text. Its unlevered twin survives as inline text
at 2869, so the two halves of one specification are not equally reachable. A
formula is what a replication needs to know which quantity it is computing, so
[src/chan/kelly_leverage.py](../../src/chan/kelly_leverage.py) recovers the
missing one from Chan's own `example6_3.m` rather than reconstructing it, and
says so.

Each entry gives the Kindle location and the highlight's text. Amazon's export
limit truncates some highlights on the notebook page, and those were recovered
from the Cloud Reader and carry a `↻` tag. The header gives the total and how
many were recovered. Both totals are asserted in `tests/test_book_notes.py`, so
a re-extraction that returns fewer highlights fails the suite instead of
passing quietly.

The *Algorithmic Trading* note also carries a `## Bibliography` section,
which holds bibliography entries that nobody highlighted, such as the full
entry behind location 2287's "(Dueker, 2006)". Each one comes from a page of
the print edition and cites that page, so its heading does not open with
`Location` and the counts above leave it out. A re-extraction rebuilds only
the highlights, so whoever re-extracts carries that section over by hand, and
`tests/test_book_notes.py` fails if it goes missing.

A `## Figure captions` section follows it, for captions that nobody
highlighted. The first is Example 2.5's Figure 2.3, which the USD.CAD post's
figure caption cites. The Cloud Reader shows no location for this book, so
each entry names the highlights it sits between instead. Whoever re-extracts
carries this section over by hand too, and the same test file fails if it goes
missing or if the post's caption cites a different number.

## The Kindle page of each highlight

The blog posts cite each book by the page number its Kindle edition shows,
because a reader cannot look up a Kindle location. Two files map each
highlight here to those pages.

1. [algorithmic-trading-kindle-pages.csv](algorithmic-trading-kindle-pages.csv)
   holds all 301 highlights of *Algorithmic Trading*.
2. [quantitative-trading-kindle-pages.csv](quantitative-trading-kindle-pages.csv)
   holds all 235 highlights of the revised *Quantitative Trading*.

Each row gives a highlight's Kindle location, the page it starts on and the
page it ends on. The start pages come from the Kindle Cloud Reader's
annotations panel, read on 2026-10-27, which labels every highlight with the
page it starts on. An end page is filled in only where it was measured, by
searching the reader for the highlight's closing words, or where a later
highlight starting after it sits on the same page. Every highlight a post cites
has both, or is cited by the page span described below. A blank end page means nobody measured it, not that the highlight
fits on one page. Where the Cloud Reader cannot be reached to measure one, a
post cites the span from the highlight's start page to the page the next
highlight starts on, which the highlight cannot run past. The Bollinger post
cites 446 as pp. 32–33 and 1855 as pp. 136–138 this way.

These are the Kindle edition's page numbers. For *Algorithmic Trading* they
differ from the 2013 hardcover's: the hardcover runs to 224 pages and the
Kindle edition to 302, and four quotes the usdcad posts cite at print pages
39, 44, 49 and 60 sit on Kindle pages 71, 77, 84 and 96.

For the revised *Quantitative Trading* they match the print pages from
Chapter 1 to the index, so a post may say its pages are the print edition's
too. Only the front matter differs, and no post cites it.

### Comparing the revised *Quantitative Trading*'s pages with print

A Kindle edition either carries a print book's page numbers or makes up its
own. A made-up numbering drifts away from print as the book goes on, the way
*Algorithmic Trading*'s does. Fifteen highlights from p. 11 to p. 193 fall
inside the pages a print source allows for the same passage, and three of them
sit on the single page the print index names, pp. 86, 170 and 188. So the
Kindle edition carries print page numbers, and they hold from Chapter 1 to the
index. Three sources, all read on 2026-10-28, carry the comparison.

1. **The 2021 hardcover's contents pages,** ISBN 9781119800064, which Wiley
   publishes as a PDF on the book's product page, at
   `media.wiley.com/product_data/excerpt/64/11198000/1119800064-39.pdf`.
   A section's start and the next section's start bound the pages a passage
   inside it can sit on.
2. **The same hardcover's index,** whose first page O'Reilly shows as a
   preview at
   `oreilly.com/library/view/quantitative-trading-2nd/9781119800064/b04.xhtml`.
   An index cites the pages of the print book it was set for.
3. **The 2026 revised edition's contents,** as Ex Libris lists them for the
   paperback, ISBN 9781394378043, and Schweitzer for the ebook, ISBN
   9781394428236.

Each row sets a highlight's Kindle page beside the print pages a source allows
for the same passage.

**Table:** Each passage's Kindle and print pages, by location

| Location | The passage | Kindle page | Print pages | Print source |
| --- | --- | --- | --- | --- |
| 701 | Where trading ideas come from | 11 | 11 to 12 | Index, "Academic trading strategies" |
| 1012 | Survivorship bias defined | 26 | 26 to 27 | Index, "impact of survivorship bias on" backtesting |
| 1060 | Artificial intelligence as curve fitting | 28 | 28 to 29 | Index, "AI (artificial intelligence)" |
| 2099 | Khandani and Lo's reversal, Example 3.7 | 72 to 73 | 72 to 76 | Contents, "Transaction Costs" runs from 72 to the next section on 77 |
| 2387 | A trading platform's API | 86 | 86 | Index, "Application programming interface (API)", the one page in Chapter 4 |
| 2642 | Orders sized to average daily volume | 101 | 101 to 102 | Index, "Average daily volume" |
| 3072 | Trading at half-Kelly | 122 | 122 to 123 | Index, backtesting "of half-Kelly betting" |
| 3978 | The Fama-French three-factor model | 160 | 160 to 168 | Contents, "Factor Models" runs from 160 to the next section on 169 |
| 4182 | The four kinds of exit signal | 169 | 169 to 173 | Contents, "What Is Your Exit Strategy?" runs from 169 to the next section on 174 |
| 4197 | Holding period from the Ornstein-Uhlenbeck formula | 170 | 170 | Index, "determining optimal holding period with" backtesting |
| 4308 | The January effect | 175 | 175 to 179 | Index, backtesting "of January effect" |
| 4425 | Heston and Sadka's seasonal strategy | 179 | 179 to 185 | Index, the January effect ends on 179, and contents, the next section starts on 186 |
| 4668 | Backtesting high-frequency strategies | 188 | 188 | Index, backtesting "of high-frequency strategies" |
| 4709 | Chapter 7's summary | 190 to 191 | 190 to 191 | Contents, "Summary" runs from 190 to "References" on 192 |
| 4787 | Chapter 8's opening question | 193 | 193 to 196 | Contents, Chapter 8 runs from 193 to "Next Steps" on 197 |

The front matter is where the two differ, because the Kindle edition is not the
2021 hardcover. It is the revised edition Wiley issued in 2026 under new
ISBNs, which opens with a foreword by Rishi K. Narang that the hardcover lacks.
The highlights at locations 339 to 350 come from that foreword, on Kindle
pages xi and xii.

1. **The two contents pages agree on every arabic page,** from Chapter 1 on
   p. 1 to the index on p. 211.
2. **The 2026 front matter runs four pages later.** The Preface to the 2nd
   Edition starts on p. xv rather than p. xi, the Preface on p. xix rather than
   p. xv, and the Acknowledgments on p. xxv rather than p. xxi.
3. **The 2021 index's roman entries land four pages later in the Kindle
   edition.** Its "Backtesting, xvii" is location 491 on Kindle p. xxi, and its
   "AI (artificial intelligence), xii" is location 397 on Kindle p. xvi.

So the roman page numbers in
[quantitative-trading-kindle-pages.csv](quantitative-trading-kindle-pages.csv)
are the 2026 revised edition's and not the 2021 hardcover's.

## These files are quoted, not authored

Editing a highlight's text is out of bounds. A note is a record of what the
book says, and a record that has been tidied is no longer evidence. Fix a
transcription error by re-extracting from the source, not by hand.

That rule is what
[.markdownlint.jsonc](.markdownlint.jsonc) in this directory exists for. It
switches off four rules and keeps the rest. Three fire on the book's own text:
websites cited in running prose without a scheme, a `* i` that is
multiplication rather than emphasis, and a numbered list Chan prints whose
items were highlighted one at a time, so the *Algorithmic Trading* note's
item 2 at location 885 opens a list of its own. The fourth is the note format,
which runs one h1 title and then one h3 per highlight. The only way to satisfy any of them
here would be to alter the quotation, and a re-extraction would undo the
alteration anyway.

That directory config also covers this README, which is the price of putting
the exemption next to what it governs. The four rules it relaxes are minor
style checks, and every other markdownlint rule still applies here.

The prose sweeps in `tests/test_markdown_hygiene.py` do still read this
directory, notes included. When a note trips one, the fix is an exemption
written down here, not an edit to the quotation.

One exemption stands. The *Algorithmic Trading* note quotes Chan's pointer to a
Kalman filter package at location 1726, and the URL he prints,
`www.cs.ubc.ca/~murphyk/Software/Kalman/kalman.html`, carries a tilde glued to
a slash. The tilde sweep flags that shape, because it can close a
strikethrough. Escaping it would edit the book's text, so
`QUOTED_IN_A_NOTE` in the hygiene tests excuses that exact URL and nothing
else. Every other character of the line is still swept, and a test fails if
the exemption ever stops being needed.

## Copyright

These are highlights from a book under copyright, kept for reference and cited
by location. The file carries its full citation. They are quotation, not a
substitute for the book, and nothing here reproduces a work in full.
