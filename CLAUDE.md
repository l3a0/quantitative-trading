# CLAUDE.md — quantitative-trading

This repo tracks experiments and replications from Ernest Chan's quantitative
trading books. A replication reproduces one published number against data
committed alongside the result, and records a verdict on the gap. Code lives in
`src/chan`, with tests under `tests/`, and [README.md](README.md)'s `## Status`
names what runs today.

**The premise is the vintage.** Vendors restate price history, so an adjusted
close is a function of the download date rather than a property of a trading
day. A number computed from a series nobody kept is a number nobody can check,
including its author. Everything else here is regenerable. That asymmetry is
what every ranking decision below appeals to, and
[docs/design.md](docs/design.md) carries the full reasoning.

**The tracker is authoritative for scope.** An unbuilt deliverable's issue is the source of truth for what it is and what it must do. The design doc at [docs/design.md](docs/design.md) carries the reasoning, the premise, and the considered-and-rejected register, and it links to the issue rather than competing with it. The design doc's `## How work is cut and ordered` carries the rules behind the order, meaning how a deliverable is cut, what an experiment pins, and the reading debt that constrains what can go next. The order itself is on the tracker, in each issue's own statement of what it waits on. Read an unbuilt deliverable's issue before proposing a change to it. Read the design doc for everything else, which includes every built deliverable and the reasoning behind all of them.

The price of this is named rather than hidden: the same substance now exists in an issue and in the doc that reasons about it, so the two can drift. The issue wins. When they disagree, the doc is what gets corrected.

## Rank work by what makes the product usable

Whatever the premise names as the thing that must not fail ranks first, and the tracker carries the order, in each issue's own statement of what it waits on. This directive decides what to take next from the work those two allow, and what decides it is not severity. Before proposing an order, name what is missing from the shortest path to a product someone can use, and put that first.

Then ship it, use it, and let what breaks set the order after that. Evidence from real use outranks any ranking made in advance, including this one.

For everything else in the product's own code, ask how many times the path has run, and give the count. Zero means defer the work, and write the deferral on its issue so the next reader finds it rather than only the next message.

Three exceptions come from the same reasoning.

1. A path that can lose or corrupt data the project cannot recapture is never deferred. That data is gone forever, while everything computed downstream is regenerable.
2. An alarm reads zero while it is healthy, so the count says nothing about it. Dead-man checks, watchdogs, canaries, and backups sit outside this rule. Count the cycles they watched, not the times they fired.
3. A guard whose price is paid by building it late is not cheaper deferred. A read path that must exclude flagged data is inert until something flags any, and adding the exclusion afterwards leaves a second read path that skips it.

Three measurements in the sibling `marketlake` repository produced this rule, and they are cited here as the evidence behind it rather than as facts about this repo.

1. Its daemon slice stood at 43 issues closed and 32 open while its read-layer slice stood at 0 closed.
2. Its lake held 9,839,816 rows captured on a single day and no supported way to read any of them.
3. Several rounds of work hardened an overflow column that was non-null on zero of 9,846,266 sealed rows.

Ranking by severity never runs out of work, because any path with no test behind it can be called a failure waiting to happen. That is how three rounds of hardening reached one capture path while the data stayed unreadable.

Cut a large deliverable down to the part that runs against what the project already holds. Its issue stays the source of truth for what the deliverable is, so the cut is proposed there first. The shipping pull request then writes `Part of`, and the issue keeps the remainder, per the closing rule below.

The price of this is named rather than hidden. Shipping the usable path first leaves gaps open on paths nothing has exercised, and one of them will eventually cost something. That is accepted on purpose, inside the three exceptions above. A product nobody can use produces no evidence about which hardening mattered, so the deferred work is also the work with the least evidence behind it.

## Audit an issue's plan before starting work on it

An issue is where a plan lives, and a plan is a hypothesis about work that has not happened yet. What usually makes one wrong is that the files it names moved after it was written. So the trigger is narrow rather than universal. Run `git log` on the files an issue names, bounded by the issue's own date, and audit the plan when they have changed. A plan written against files that have sat still is a plan nothing has invalidated. The session that spawns the work runs the audit before it spawns, since that is the last moment a correction can reach the issue ahead of the reader who acts on it.

Two checks have each already caught something in the sibling repository this rule came from.

1. Check the issue's stated blocker against the current code. One issue said pruning a read down to one record would rest on the writer's incidental row ordering. Parquet skips only the row groups whose statistics prove they cannot match, so ordering decides how many groups are skipped and never which rows come back. A fixture written in deliberately shuffled order returned every row a full read returned, the writer was never involved, and the work stayed in the reader.
2. Read what the code already decided in writing. One module's docstring ended by stating that nothing in it read a config file, which was a deliberate decision. A session meeting that sentence mid-change either deletes it quietly or stops to ask. The issue body had already answered it in advance, so the work arrived knowing what the sentence was protecting and corrected it rather than deleting it.

An audit is a plan too, so it names the commit it was derived against. One audit cited a line number and a call-site count that a merge thirty minutes later moved. Pin line numbers to a named commit and tell the reader to re-sweep for the class rather than trust the list.

A correction goes on the issue, because a spawned session reads the issue and reads none of the conversation that started it. An audit that found nothing reports that to whoever asked for it and writes nothing, since an issue padded with empty notes is harder to read, which is what writing to the issue was meant to protect.

Where the audit finds the code contradicting the issue, the issue still decides what the deliverable is, per the tracker directive above. What changes is that the code's stated reason becomes something the issue answers in advance rather than something the work runs into halfway through.

The price is a pass over the files before work starts, paid on issues whose files have moved. The same evidence that sets the trigger also bounds it. In the repo the rule came from, two audits found something, both on issues naming code that was still moving that day, and seventy closed issues before them are not cited.

## Check the sibling repo before building infrastructure

The files in the table below were written in the sibling
[trading-strategies](https://github.com/l3a0/trading-strategies) repo first, and
the paragraph under that table says which of them are still here. At `b27222b`
that repo held 97 Python files, 42,713 lines of them, built against the same
problem, so a module this repo needs may already exist there. Writing a second
one costs what the research pins below say a second implementation always
costs.

### Sharing beats porting when both repos need the same thing

A port makes a second copy, and a second copy of one calculation drifts
without either one looking wrong. So when a candidate would be used by both
repositories rather than adapted for this one,
[ithildincore](https://github.com/l3a0/ithildin-core) is where it goes. That package
is the shared home, and its own `CLAUDE.md` carries the bar: two repositories,
not two call sites.

Two modules have gone that way already, and each shows one of the two routes
in. `timeseries` was already duplicated here and next door, so sharing it
removed a copy. `stats` had eleven consumers next door at `b27222b` and none
here, and went in because this repo's next significance claim needs it and
relocating exercised code is not the same as building something new.

Sharing costs more than porting, which is why it is not the default for
everything. A shared module can only change through a release, and a change to
one of its function bodies re-pins every consumer. A port can change here
whenever this repo needs it to. So the question is not which is cleaner, it is
whether the other repository would use the same code or a cousin of it.

### Reads that come before a port

Two of them, and both come before the work rather than after it. Search the sibling for what
the issue needs, and read the considered-and-rejected register in
[docs/design.md](docs/design.md), which is what stops a cut thing being
re-proposed. Write what the search found on the issue, alongside the plan audit
above, since both answer the same question at the same moment: what does the
builder need to know that the issue does not say yet. A search that found
nothing still writes its sentence, unlike an audit that found nothing, because
an empty audit leaves the plan standing and the issue already says the plan,
while an empty search answers a question nothing else records.

### A port is cheap in code and expensive in prose and tests

Measured across the six files that already came over, this repo at `f35ffcc`
against the sibling at `b27222b`, counting tokens with comments, blank lines
and indentation markers dropped:

**Table:** Token counts of each file before and after its port

| File | Ported from | Tokens there | Tokens here |
| --- | --- | --- | --- |
| `src/chan/paths.py` | `common/paths.py` | 50 | 50 |
| `src/chan/timeseries.py` | `common/timeseries.py` | 430 | 430 |
| `src/chan/pair_cointegration.py` | `search/pair_cointegration.py` | 2,111 | 2,147 |
| `src/chan/regime_figure.py` | `search/make_regime_figure.py` | 879 | 900 |
| `tests/test_timeseries.py` | `tests/test_timeseries.py` | 391 | 391 |
| `tests/test_pair_cointegration.py` | `tests/test_pair_cointegration.py` | 1,494 | 2,206 |

Two of those files are no longer here. `src/chan/timeseries.py` and
`tests/test_timeseries.py` went to `ithildincore` once the duplication was
measured, which is what the first subsection above is about. The table is
kept at `f35ffcc`, when all six were, because what it measures is what a port
costs and that does not change.

The code barely moved. Only `regime_figure.py` gained an argument, so a test
could draw the figure without overwriting the committed image. The 36 tokens
in `pair_cointegration.py` are two import renames, two new locals, a reworded
line of output, and one ternary expanded into a branch naming a third price
basis. Comparing the two files with docstrings stripped, no function signature
changed at all.

Three rows read as no change and two of those readings are wrong, which is the
warning this table carries. `paths.py` went from `parents[1]` to `parents[2]`
for the deeper `src/chan/` layout, and `tests/test_timeseries.py` repointed
its import from `common` to `chan`. A token count sees neither. Only
`timeseries.py` survives the check: stripping the docstrings from both sides
leaves two files that parse to the same tree, and what still differs on the
page is comments and where one signature wraps. So diff a port against its
source rather than trusting a count, and strip the docstrings before reading
the diff, because they are most of it.

The remaining test file is where the work went. It grew by 712 tokens, close
to half again, because a pinned number here names its vintage and its
specification and the sibling's suite was not written to that rule. Budget a
port as a rewrite of its prose and an extension of its tests. The copying is
the part that takes minutes.

The price of measuring another repository is that this suite cannot assert any
of these numbers, so nothing here notices when the sibling moves. That is why
the commit is named. Re-measure against a newer one rather than editing a cell.

### Say which of three shapes the fit is

A sibling module maps onto a deliverable here in one of three ways, and
calling the wrong one ships a port that does not answer the issue. One
measured example of each, all read at `b27222b`.

1. **Direct, which means it belongs in `ithildincore` rather than here.** The
   worked example is `common/stats.py`, 88 lines of Newey-West standard errors
   that needed no adaptation at all, so copying it would have made a second
   copy of code neither repo had a reason to diverge on. It went to the shared
   package. Its module docstring did not: that was entirely about campaign
   cells and an engine version that do not exist here, which is the cost split
   the table above measures. A direct fit is the signal to share, not to
   port.
2. **Partial.** `common/position_sizing.py` carries `kelly_fraction`, and
   [issue 14](https://github.com/l3a0/quantitative-trading/issues/14) has
   already ruled on it under a heading that says not to reuse it. The discrete
   form over a bag of per-trade outcomes is a different object from the
   continuous form on one return series' moments. Same idea, different
   formula. Nothing in that function transfers, including the grid search and
   the absorption boundary at `1 / |min r|`, which exists only because a
   discrete bag has no closed-form optimum. The idea transfers and the issue
   is where that was settled, so a search reaching the module without the
   ruling re-opens a decided question.
3. **None.** `pipeline/validate_dailies.py` is 580 lines whose name suggests
   [issue 2](https://github.com/l3a0/quantitative-trading/issues/2), which
   verifies a vintage before a run reads it. It validates option-chain greeks
   against an entry band and shares nothing with a vintage check.
   `pipeline/download_prices.py` is 41 lines that write a CSV and stop, while
   [issue 1](https://github.com/l3a0/quantitative-trading/issues/1) wants a
   manifest, a checksum, a path naming that keeps two vintages of one symbol
   apart, and a refusal to overwrite that the issue's own notes call the part
   worth getting right. The vintage machinery is this repo's own idea and has
   to be built here.

### Four things never come across

1. **The prose.** The sibling's `CLAUDE.md` is a blog-writing prompt, and its
   docstrings shout in capitals and open on its own vocabulary. Every ported
   docstring here was rewritten, which is what every changed line in
   `timeseries.py` is.
2. **The vocabulary.** A ported module carries terms that mean something next
   door and nothing here. The design doc's pinned vocabulary wins, and a term
   with no entry there gets replaced by what happens.
3. **The dependencies.** `pyproject.toml` carries the `dependencies` list this
   repo runs on. A port needing another entry is a decision that belongs in the
   pull request body rather than in a line nobody argued about.
4. **The evidence.** The ranking directive counts how many times a path has
   run, and it means here. A ported path has run zero times in this repo
   whatever it did next door. Where the sibling's count is the argument, cite
   it as the sibling's, the way the `marketlake` numbers above are cited. The
   tests are what carry the confidence over, so they land in the same change
   or the port arrives with no pins at all.

A copied file that is not code is its own case. A CSV is a vintage, so it
arrives with its row in [data/README.md](data/README.md) naming vendor,
symbol, span, download date and price basis, and its line in
`data/checksums.sha256`. A figure arrives with the code that redraws it and a
test that pins what it draws, which is what
[PR #25](https://github.com/l3a0/quantitative-trading/pull/25) did for
`docs/figures/reproduction_regime_map.png`.

### Reuse is the default, and a declined port gets a register row

Port by default. Where a port is declined, pin it in the design doc's
considered-and-rejected register, which exists so a decision stays decided.
A reason written only next to the thing it affects is a reason the next
session searching the register will not find, and it re-proposes the port.

### Every port names its source and its changes

A ported file that does not name where it came from cannot be diffed against
its original, which throws away the one cheap check the table above shows is
worth running. So a port names four things in its module docstring.

1. The sibling file it came from.
2. The commit it was taken from there.
3. The commit the copy landed at here. Without it a reader diffing the sibling
   against today's file sees the port mixed with everything this repo did
   afterwards, and cannot tell the two apart.
4. What changed on the way over.

[PR #25](https://github.com/l3a0/quantitative-trading/pull/25) is the pattern
for prose: `README.md` names the sibling and lists all three changes.

The four still here carry their note, back-filled in
[issue 29](https://github.com/l3a0/quantitative-trading/issues/29). The two that
went to `ithildincore` carry it there, in that package's `README.md` and in the
release its tag points at.

## Writing style

The owner's global `~/.claude/CLAUDE.md` is the source for these rules. This section repeats them because the repo is public and a reader or an agent may arrive without that file. The price is that the two copies can drift. The global file wins, and this section is what gets corrected.

Clarity comes first. Write plain sentences a reader understands on one read. Prefer short, complete sentences, but never at the cost of clarity. Do not chop an idea into cryptic one-idea fragments. When a short sentence turns hard to parse, write the clear sentence instead, even if it runs a little longer. Explain as you go, like teaching, so the reader follows without backtracking. Avoid em dashes and semicolons. This applies to every prose surface: this file, the design doc, commit messages, pull request bodies, and chat replies.

**Impersonal voice.** Write without the first person. No "I," "my," or "mine." The subject is the process, the mechanism, or the finding, not the author. "Running the script reproduced the result" beats "I ran the script to reproduce it." Keep it active, not passive: "The check reads the config," never "the config is read." Direct advice stays as an imperative. Drop the explicit "you" and "your" where it reads cleaner.

**Explain every concept on first use.** Coined vocabulary, borrowed tools, and non-obvious behaviors get their gloss where they first appear, not in a glossary. If a reader must ask "what is X," the writing failed at X's first appearance.

**Drop the jargon rather than glossing it.** Given the choice between defining an in-group term and deleting it, delete it. The test: when a sentence names a concept where it could say what happens, say what happens. "No test covers it" beats "it is unheld." A gloss works once, at first use, while the term keeps reappearing and costs the reader attention every time. Being native to a repo does not save a term. Cut the whole family at once, since the same idiom usually survives under a second word. One exemption: the design doc's pinned vocabulary, which carries exact definitions and is reused on purpose.

**List a counted set. Do not inline it.** When a sentence names a count of items, like "four seams" or "three tests," the items follow as a list, not a run-on of sentences. Number the list when the prose states the count. Use a bulleted list for an unordered set with no count.

**Lead with why it matters, show the reasoning, and name the price.** Establish why something matters before explaining what it is. State the claim, then walk through why. When a choice carries a cost, name it outright, as in "the price for X is Y." When weighing two options, hand over the metric that decides between them instead of gesturing at "tradeoffs."

**Cut what carries nothing.** Throat-clearing, significance-announcing pivots, self-effort asides, hedging, redundancy, decorative modifiers that survive the subtraction test, unsubstantiated superlatives, reversal scaffolding, reassurance tags, and a closing moral that restates the heading. The global file carries the worked examples for each.

**Link every issue and pull request number (owner directive, 2026-09-26).** In a chat reply, a message to another session, or a Markdown file in this repository, each number is a Markdown link: `[#88](https://github.com/l3a0/quantitative-trading/issues/88)` for an issue and `[PR #185](https://github.com/l3a0/quantitative-trading/pull/185)` for a pull request. A number written out in prose, like "issue 52", takes the same link around the words. Link every mention, not only the first, including numbers inside lists, tables and summaries. A bare `#NN` in chat is text the owner has to copy into a browser, and GitHub renders a bare `#NN` in a repository file as plain text too. A report that links its first number and leaves the rest bare fails the same way. A number that belongs to another repository links there, as the `marketlake` pull requests under Pull requests below do.

The prefix still matters. Issues and pull requests share one number space, so a bare number cannot tell the reader whether it names scope or work in review. An issue is `#NN` and a pull request is `PR #NN`.

Two places keep the bare form.

1. **GitHub's own text.** In an issue body, a comment, a pull request body or a commit message, GitHub links a bare `#NN` on its own, and a closing keyword needs the number right after it.
2. **Code and quotations.** A command, a code span, a file name or a quoted commit subject stays exactly as written, because a link inside it breaks it.

**Name the tracking issue beside every pull request (owner directive, 2026-10-10).** Wherever a chat reply or a message to another session names a pull request, the issue it tracks sits right beside it, linked, along with how the pull request relates to it. Write "[PR #479](https://github.com/l3a0/quantitative-trading/pull/479), which closes [#352](https://github.com/l3a0/quantitative-trading/issues/352)", or "[PR #477](https://github.com/l3a0/quantitative-trading/pull/477), part of [#457](https://github.com/l3a0/quantitative-trading/issues/457)". A table of pull requests gets an issue column. Read the relation from GitHub rather than from memory. `gh pr view <n> --json closingIssuesReferences` lists what a pull request closes, and a "Part of #NN" line in its body names what it advances. A pull request that tracks no issue says so, as in "closes no issue". The reader decides what to merge by what it finishes, and a bare pull request number makes them open it to find out. On 2026-10-10 a status round listed open pull requests by number and title alone, and the owner asked for this rule.

This rule reaches less far than the linking rule above. It covers chat replies and messages to another session, and not a Markdown file in this repository or GitHub's own text. A pull request body names its issue, where it has one, through its closing keyword or its `Part of` line, under `## Pull requests` below, so nothing changes in how a body, a comment or a commit message writes `#NN`.

## The design doc carries the reasoning

Two conventions keep [docs/design.md](docs/design.md) usable as the project grows.

- **The considered-and-rejected register.** Cut machinery is pinned in the doc with its rationale, so nothing gets re-proposed after it was decided against. When something new is cut, pin it the same way.
- **Pinned vocabulary.** Terms with exact definitions are listed and reused. Do not coin synonyms for a term the doc already defines.

One lesson is worth keeping in view. Reviews armor what exists. They rarely ask whether it should exist. Ask "why is this needed" before "is this correct."

## What a design here must hold

The owner's global `~/.claude/CLAUDE.md` is the source for these rules, under `## Designing systems`, `## Writing design and architecture documents` and `## Asking the owner`. This section repeats them because the repo is public and a reader or an agent may arrive without that file. The price is that the two copies can drift. The global file wins, and this section is what gets corrected. A line that names this repo's exception overrides the global file, as that file's opening allows.

**Each rule came from a correction during the architecture review on [l3a0/ithildin-runtime PR #15](https://github.com/l3a0/ithildin-runtime/pull/15) (owner directive, 2026-11-05).** A design or architecture change here meets all of them from its first draft.

1. **Try what already exists first.** Before proposing a new store, encryption key, credential, account or long-running service, try, in this order, data already held, a narrower permission on an existing role, and a managed default or a rule that needs no new credential. Say why each that does not serve fails.
2. **Depend on a neighbouring system's contract, never on its internals.** State what is read from a neighbour, how long it stays readable, and what happens when it is absent, and name no unpublished step of how the neighbour produces or removes it. The system that owns a step runs it alone and never holds it back for another system. A fallback reads the same published values from another published place, never a default or an older value, and where none is written, a missing input stops the work.
3. **A machine holds no state.** Each component runs as its own container, and a replacement machine loses nothing, because inputs and outputs live as blobs in durable storage and a record points at them. A process resumes by reading what storage holds and retrying what is safe to repeat. An outside write with no answer is looked up first, and resent only where the outside system proves a repeat cannot act twice.
4. **Fit the workload the product is heading for.** A first version that runs in a few short bursts a day is no argument for a host or a messaging design that only fits bursts. The build still starts at the first load.
5. **One convention per kind of value.** Every time the system writes is UTC, and a value received from outside stays as it arrived, with its UTC instant beside it. A setting tied to another value that can move is stated relative to it, such as minutes before a market's close.
6. **The body says what is true, and one section holds every decision.** Body text never says who decided something, when, or on which issue. Every decision is one dated entry in one section, oldest first, with a link to where it was made and the section it governs. A later decision gets its own entry, and the earlier entry stays. A proposal keeps its label until it is ruled on. New text follows this, and an existing inline ruling stays until someone moves it.
7. **Structure a document for a reader with no context.** Give each question its own subheading and break a mechanism into numbered steps. Draw a mechanism with several actors or steps, and a data type as a UML class diagram, and show the variations a figure leaves out. Title every table, as Markdown hygiene below says. Link every source the text leans on. Render each figure and read the words it drew before reporting it done.
   - **Pick the figure a reader understands fastest, not Mermaid by default.** Mermaid suits a flow, a sequence of calls, a set of states or a data type, because its source sits in the document and changes with the text. A sketch suits what boxes and arrows cannot show, such as a level that fills and drains, a quantity drawn to scale, or a physical picture like a bucket of tokens. Draw a sketch in the style of the blog's sketch notes: an animated whiteboard GIF that a scene module draws with l3a0/ithildin-core's shared whiteboard helpers, [`ithildincore.whiteboard`](https://github.com/l3a0/ithildin-core/blob/main/src/ithildincore/whiteboard.py), with tests that pin its words, colours and figures, as this repo's `sketch-notes` skill describes. The helpers' colours are in [`ithildincore.palette`](https://github.com/l3a0/ithildin-core/blob/main/src/ithildincore/palette.py). A repository installs both modules as `ithildincore[whiteboard]`, pinned at an exact commit on l3a0/ithildin-core's `main`, and copies none of the helpers. A sketch is committed in the repository whose document it explains. Place a sketch right after the text it draws, give it alt text that says what it draws, and change it in the same commit as that text. A figure drawn to scale reads its numbers from the source the text quotes, never typed twice. A figure never repeats what a table beside it already says.
8. **Diagrams, tables and figures are prose.** A ruling changes the body, every diagram that shows the old behaviour and the decisions section in one commit. Check every value stated twice against its source, and a number copied from an issue against that issue's latest comment. Re-read a long-lived design branch when `main` moves.

**This repo's exceptions.** A vintage's bytes never change once recorded, so a UTC instant goes in a derived table and never in the file. The licensed series the design's premise names stay in the owner's data archive with their hashes committed, and a later series needs its own decision from the owner. The repo runs no containers. A filing's `accepted` time stays Eastern as its header gives it, a download date stays the machine's calendar date, and a registered rule keeps the clock it was registered with. In item 1, the check of the sibling repo comes first.

**A question to the owner carries its own answer.** Look up whatever a vendor's page, a connected account or the code can settle. Bring one recommendation, the metric that decides between the options, and the price of each, in plain words that stand alone. A question on money, contracts or law goes to the board of advisers that `/l3a0:ask-board` convenes, and it names what is decided, the metric and any price already measured, and carries no recommendation.

**Keep the work where the owner put it.** A change on the same issue as an open pull request goes on that pull request, not on a new one, unless the owner says otherwise.

## Markdown hygiene

Every `.md` file must pass markdownlint, which CI runs on every pull request. The rules that bite most: use real headings, never a bold line as a heading (MD036). No trailing whitespace (MD009). No stacked blank lines (MD012). End the file with exactly one newline (MD047). Table delimiter rows use single-space padding, so `| --- |` and never `|---|` (MD060). Escape an "approximately" tilde in prose as `\~`, since a bare tilde can render as strikethrough on some surfaces. Code fences are exempt.

Every table has a title, on a line of its own above it, starting with `**Table:**`, because Markdown has no caption (owner directive, 2026-11-05).

The rule and its test cover pipe tables. A post's LaTeX tables stay untitled (owner directive, 2026-11-05), because many of those posts are published. Test fixtures are converter inputs, so they are exempt.

After any edit, sweep:

```bash
rg -n --pcre2 '(?<![\s~\\`<])~' *.md docs/*.md
rg -n '\|-{1,}\|' *.md docs/*.md
```

When a heading changes, verify the Contents anchors still resolve.

## Cross-surface consistency

A repo drifts when two surfaces describe the same thing and only one gets updated. The fix is to give each surface exactly one job, so nothing is stated twice.

- **The test suite is the single authority for any number the prose quotes.** Prose states these numbers and never derives them. `tests/test_pair_cointegration.py` derives what the replications quote, 1.6379 and 1.3905 among them, and `tests/test_regime_figure.py` derives what the figure draws. Some figures cannot be derived here at all, and the rule for those is to name them as unpinned rather than let them read as asserted. 1.6766 is one, a number Chan printed that no modern download reaches, so the suite cites it as a book target and asserts only the distance from it. `README.md`'s `## The write-up` lists the rest.
- **The design doc is the single authority for reasoning.** Code comments point at it rather than restating it.
- **The issue is the single authority for unbuilt scope**, per the tracker directive above.

### The sweep policy applies here

It was deferred on a count of zero and
[issue 6](https://github.com/l3a0/quantitative-trading/issues/6) wrote down
what would reopen it. All three triggers have fired, so the owner kept it on
2026-09-18 and this is where it lives.

This repo's prose surfaces are every tracked Markdown file, which
`git ls-files '*.md'` lists, and `docs/gld-gdx-cointegration-lessons.html`. No
count is given, because each new post or skill moved the last count. That HTML
file is the sharp case, because it is a second rendering of
`blog/gld-gdx-cointegration-lessons.md` rather than a document of its own, and
nothing generates it from the Markdown.

**The one figure exists in three copies, and two of them are not files.**

1. `docs/figures/reproduction_regime_map.png`, drawn by
   [src/chan/regime_figure.py](src/chan/regime_figure.py).
2. A base64 copy inlined in the HTML, so the page is self-contained.
3. An embed in the blog Markdown pointing at copy 1.

Redrawing the figure updates one of the three. That is what
`test_the_inlined_figure_matches_the_committed_png` in
[tests/test_markdown_hygiene.py](tests/test_markdown_hygiene.py) is for. It
compares the inlined bytes against the file and fails when a redraw touches
only one, because a policy nothing executes is a policy that holds until the
first time it matters.

Two of the template's sweeps have nothing to check here yet, and saying so is
the point rather than an omission. No link and no sentence in this repo names a
line of a source file, measured at `aec40f3`. Keep it that way: a prose
reference names a symbol, which survives an edit, rather than a line, which
does not.

`test_no_prose_surface_names_a_line_number` is what keeps it that way, and
writing it turned up two things worth knowing. It caught the first draft of
this paragraph, which spelled the forbidden form out as an example and so
became an instance of it. Describing the shape rather than writing one is the
fix, and a rule that cannot state itself is worth noticing. It also needed
`blank_fences` rather than `blank_code`, because a reference in prose is
normally written in backticks and `blank_code` blanks those, which is right for
the tilde and table sweeps and would have made this one pass on anything a
person would actually write.

```bash
# Every figure embed resolves to a file that exists. rg prints each target as
# file:target, and the loop resolves the target from that file's own folder,
# since blog/ embeds through ../docs/ and docs/ through figures/. It reads GIFs
# as well as PNGs, because the USD.CAD post embeds animated sketches.
rg -o --with-filename --no-heading -r '$1' '\]\(([^)\s]*figures/[^)\s]+\.(?:png|gif))\)' \
  *.md docs/*.md blog/*.md \
  | while IFS=: read -r md f; do [ -f "$(dirname "$md")/$f" ] || echo "MISSING $md: $f"; done

# Line references, which should stay empty
rg -n --pcre2 '[a-z_]+\.py[:#]L?\d' *.md docs/*.md blog/*.md
```

**Regenerating is the second half of an edit, not a separate decision.** When a
change leaves the figure stale, redraw it and commit it in the same change,
without asking. A no-op diff from a redraw is a successful redraw rather than a
skipped one. A large diff means a stale generator or a mismatched environment,
so investigate instead of committing the churn. `docs/figures` is also why
`matplotlib` is a dev dependency rather than a runtime one.

Before reporting a code change done, sweep the prose surfaces for what the change could have invalidated, and end the response with a short **Consistency sweep** note listing what was checked, what was updated, and what is still stale. For a pure-internal refactor that moves no line numbers and changes no observable behavior, say "no prose-facing surfaces affected" so it is clear the check was considered rather than forgotten.

A mechanical consequence of an edit is part of that edit, not a separate decision. When a change leaves a generated artifact stale, regenerate it in the same change without asking.

## Secrets and machine paths

This repo is public. Tracked files never carry secrets or machine-specific paths. Machine-local config lives under `~/.config/quantitative-trading/`, and the design doc's Configuration section states the full rules. Sweep for leaks before any publish.

Alpha Vantage is the only vendor so far that needs a credential. `chan.fetch_alphavantage`, from [issue 335](https://github.com/l3a0/quantitative-trading/issues/335), reads `ALPHAVANTAGE_API_KEY` from the environment of the run and never from a file, and the design doc's Configuration table names it as a secret. The owner's shell exports it from `~/.zshrc`, outside the repo, and a shell command a session runs does not load that file. So a session that needs the key loads it into that run's environment from there, and never prints it or writes it to a file, an issue or a pull request. The repo itself holds no secrets. The next vendor that needs a credential gets its own row in that table.

Committed data is a separate question from secrets. A vintage is committed on purpose, because the premise says a result nobody can re-read is a result nobody can check. What does not get committed is anything that identifies a machine or a person.

## Committing

**Commit, push and open the pull request without waiting.** A session that has finished the deliverable it was given commits it, pushes the branch, and opens the pull request on its own. It does not stop to ask first.

An earlier version of this rule asked for explicit approval before every commit. The cost was a session idle on finished work whenever the owner was away from the keyboard, and the approval bought nothing the pull request's own diff does not show better and later.

Three things still hold.

1. `main` requires a pull request. An active repository ruleset enforces it. Owners can bypass that rule, but do not: branch, push, and open a PR, even for a one-line docs change.
2. A commit carries only what the session actually did. Unrelated edits found on the way past are filed as their own issue, per the closing rule below, and never swept into the branch.
3. Work outside the session's own deliverable still waits for the owner. That covers this file and anything under `~/.config/`.

Branch before the first edit, not just before the commit. The moment a task will modify any tracked file, run `git branch --show-current` and branch if it shows `main`. Re-check before every commit, not just the first of a session, because a mid-session squash-merge deletes the branch and leaves the checkout on `main`.

## Pull requests

**Review every pull request before the owner does.** A PR the owner has not seen reviewed is not finished work. This holds whether the PR is yours or someone else's, whether it is one line or a thousand, and whether or not a review was asked for. The owner's time is the scarce thing, so a PR reaches them already checked rather than waiting to be read cold.

**Send the link as soon as the pull request exists, then review it.** Opening the pull request and starting the review are one step, and neither waits on the owner. The link is what lets them watch the review land, so holding it back leaves them blind to work that is already pushed. Post the findings on the pull request, and say plainly what the review found and what it refuted, including when it found nothing.

Review by fanning out independent lenses, then verifying each finding adversarially. Several reviewers in parallel, each with one lens and no sight of the others, produce the findings. Verifiers then try to refute each one, and only what survives is acted on. Point one lens at completeness and one at over-reach, which catch the two failures that recur:

1. Fixing the instance rather than the class, such as a false claim corrected in one file while it still stands in three more.
2. Fixing past the class, such as generalising a change into places it does not belong.

Run `/l3a0:ask-team` in its lens mode beside those two, on the owner's ruling of 2026-10-29 UTC. It seats the engineering roles the change touches, each blind to the others and to the two lenses above, verifies their findings and returns what survives without posting or fixing anything. Those findings join the review's own, and the review's `## Cost` covers the team's runs.

Verify by executing, not by reading. Mutate the code and confirm a test fails. A test that still passes under mutation does not cover what it claims to cover.

**Watch the checks and fix what they find.** A pull request is not handed over until its checks have run and settled. Pushing is not the end of the work, because the branch that passes locally is not the branch CI builds. CI builds the merge of the branch and its base, and the base moves.

So watch the run rather than assume it. `gh pr checks <n> --watch` blocks until every check settles, so run it in a background shell and act on the rollup when it reports. `gh pr view <n> --json statusCheckRollup` then says what each one concluded. When a check fails, read its log, fix the cause, and push again, in the same session and without waiting to be asked. A red check the owner finds first is work handed over unfinished.

Three behaviours make the rule sharper than "look for a green tick". The first two were measured on pull requests in the sibling `marketlake` repo, and the third on the template this repo was seeded from.

1. **A conflicting pull request gets no run at all.** A `pull_request` workflow builds the merge ref, and a branch that conflicts has none, so no run is created. [PR #414](https://github.com/l3a0/marketlake/pull/414) there showed three green CodeQL entries and no `test` run whatsoever. An absent check reads as a short rollup rather than as a failure, so count what ran instead of scanning for red.
2. **Green goes stale.** A run is computed against one merge ref, and a later merge to the base replaces it. [PR #433](https://github.com/l3a0/marketlake/pull/433) there read green after the branch had already conflicted underneath it. Re-read the rollup whenever the base has moved. `main`'s ruleset also makes GitHub mark a branch that does not hold the current `main` as out of date. That mark does not stop a merge through the admin bypass. So merge `main` into a branch marked out of date, and re-read the rollup, before handing it over. Do both again if `main` moves while it waits for the owner.
3. **Red goes stale the same way, and costs more.** A failure inherited from the base survives in the rollup after the base has been fixed. A pull request on the template carried a red `test` check from a run computed 25 seconds before the pull request that fixed its base merged. Rebasing made it green, and a monitor reading the older snapshot reported the failure again afterwards. A red check is a claim about one merge ref at one moment, so re-read it before acting, and check whether the pull request has already merged before fixing anything.

Fix the cause rather than the symptom. A lint rule that fails on one file usually fails on its siblings, so sweep for the class. Re-running a job changes nothing the second time unless the failure was the runner rather than the code. Where a failure comes from another branch's merge rather than from this change, say so on the pull request instead of absorbing an unrelated fix into it.

**A filed issue carries its milestone and its labels.** Filing is not finished when the issue exists. An issue with no milestone appears in no grouped view and no view scoped by kind, so only a sweep for nulls finds it, and nothing brings it back on its own. So a filed issue is finished when it says three things.

1. A milestone says which grouping owns it.
2. A label says what kind of work it is.
3. A dependency says what it waits on, where it waits on anything.

No automation supplies the first two. The same applies to an issue a spawned session is told it may file. The instruction to file carries the instruction to triage, or the work lands where nothing will look for it.

**Close an issue only when nothing is left in it.** Before a PR closes an issue, move whatever that PR does not do into its own issue. A piece described only inside a body goes when the body closes, and nothing surfaces it again.

While a piece is outstanding, a PR writes `Part of #NN` and the closing keyword waits for the PR that leaves nothing. GitHub reads the keyword only when the number follows it immediately, so `Closes the second half of #101` closes nothing at all. The build board reads `Part of #NN` the way GitHub reads a closing keyword, anywhere in the body outside code with the number right after it. The one difference is that the board also needs it capitalised, because lowercase "part of #NN" is how prose names another pull request's issue. The keyword and the reference both have to be plain text, and a code span or a fenced code block around either one defeats it the same way. That is how [PR #34](https://github.com/l3a0/quantitative-trading/pull/34) merged without closing [issue 6](https://github.com/l3a0/quantitative-trading/issues/6). Writing the working form here would make this sentence an instance of it, so the shape is described rather than shown. Rendered, a code span and plain text differ only in font, so reading the body back does not distinguish them. `gh pr view <n> --json closingIssuesReferences` does, and an empty result on a pull request that means to close something is the signal to fix the body before merging. The price of the board's rule is that a capitalised mention counts wherever it sits. So a body that quotes `Part of #NN` in passing, such as to say a change is not one, puts it in a code span, or the board credits an issue the pull request does not advance.

An issue whose pieces have all been split has no finishing PR left, so close it by hand and name where each piece went. Do the same when two PRs are open against one issue, because merge order decides which lands last and neither body can know it. A split leaves code comments pointing at the parent for work that moved, so repoint those in the PR that splits. A comment naming a closed issue in the past tense records what happened rather than pointing anywhere, and it stays.

PR titles use a Conventional Commits prefix. The form is `type(scope): summary`. `gh pr list --state merged --limit 1000 --json title` reports which prefixes this repo has used, rather than a list here that goes stale on the first unfamiliar one. The limit matters because `gh` stops at 30 without saying so, and the merged list is already past that. Add a scope in parens when it sharpens the title, like `docs(CLAUDE.md)`. Drop it when none does, like a plain `docs:` for a whole-doc change.

PR bodies use Markdown section headings, not a wall of prose. Lead with `## Why`, then `## What`. Add situational sections after as the change needs them, like `## Scope`, `## Notes`, or `## Evidence`. The body's prose obeys the writing-style rules above. So clear, short sentences and no em dashes. End every body with the footer line: `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.

## Write-ups and their Substack drafts

On 2026-10-10, eleven open write-up issues were blocked on nothing in the code. Each said its outline waited on the owner asking for the post, and each post's Substack draft waited on an approval in chat. The owner removed both waits that day.

**A filed write-up issue is approved to plan and write (owner directive, 2026-10-10).** The ruling was "Write-up issues are approved to plan and write once filed." An issue titled "Write up the lessons of Entry N ..." is work a session starts like any other deliverable. A write-up issue filed from now on says so, rather than saying its outline waits on the owner.

**The approval reaches the questions a write-up issue reserves for the owner (owner directive, 2026-10-10).** Asked whether a planning session may decide them, the owner answered "yes". So the session that plans the post decides a question such as whether a figure gains a second panel. It writes the decision and its reason on the issue, and the owner can reverse it on the pull request.

**Creating or syncing an unpublished Substack draft needs no ask in chat (owner directive, 2026-10-10).** The owner extended the first ruling with "Yes, and substack too." Two guards still hold before any write to a draft.

1. Compare the live draft with the copy of it recorded at the last sync, so any edit the owner made since then shows up.
2. If the owner has edited the draft, pull those edits into the Markdown and never overwrite them.

**Every equation and table in a post fits a phone's width (owner directive, 2026-10-20).** Substack shows a display equation or LaTeX table that is wider than the text column behind a sideways scroll bar, so a phone reader sees it cut off. Write each one to fit from the first draft: break side-by-side parts onto their own lines, turn a wide table on its side, and shrink a table with `\small`. The `sync-substack` skill's `## Check the post before converting it` gives the width limit, how to measure it in Substack's own renderer, and the fixes. On 2026-10-20 the owner read the equity seasonals draft on a phone and found five equations and three tables clipped.

**Publishing stays with the owner.** Publishing, scheduling and sending a post are the owner's call. So is any change to a post that is already published, because writing to a published post's draft changes the live post. A draft the owner has scheduled counts as published here, because a write to it changes what goes out.

The price is throughput. Every write-up edits `README.md`, `docs/replication-log.md` and `tests/test_markdown_hygiene.py`, so write-ups started all at once conflict with each other. Run them in small batches, in the build board's order.

## Keep the build board current

The build board is a page that answers what is in flight and what to take next. It lives on GitHub Pages, and a GitHub Action rebuilds it from GitHub on every issue, comment and pull request change and on a schedule. No session writes it. What the board cannot read from GitHub on its own is judgement: which cards are ranked and in what order, which session holds a card, whether a plan is finished, and what a card waits on. A session that makes one of those calls and does not set it on GitHub has made the board wrong, and nothing else notices.

So a session that starts or ends work on a card, starts or finishes a decompose loop, posts a review, files an issue, or changes an issue's priority, its sub-issues or what it waits on sets the matching label, native "blocked by" link, marker line or comment opening with `## Review`. The `update-build-board` skill in the shared `l3a0` plugin, run as `/l3a0:update-build-board`, owns the formats, the full list of moments and the reasons behind each step. This section says that the rule exists, and the skill says what it covers and how, so neither repeats the other and only one of them goes stale when the page gains a state. The plugin's `sync-prune-next` skill runs the status round that reads the board. Both began here and moved to the plugin on 2026-10-29 UTC, under [issue 782](https://github.com/l3a0/quantitative-trading/issues/782).

A decompose loop is the planning passes the plugin's `/l3a0:decompose-problem` skill runs on one issue. A loop that sets nothing on GitHub leaves its card looking idle while it runs and unplanned after it exits, so it sets two things.

1. **When the loop starts,** before the first pass, it marks the issue as being planned.
2. **When the loop exits,** it posts the verdict comment and clears that mark, whether the loop ended ready to build or on a question only the owner can answer.

The moments "A decompose loop starts" and "A decompose loop exits", under `/l3a0:update-build-board`'s `## What a session sets, and when`, give the label, the verdict line's exact form and the commands.

The board skills and `/l3a0:ask-team` need the `l3a0` plugin at 0.5.0 or later, which is what this repo was checked against, at `37555c5`. `/l3a0:loop-cost` needs 0.6.13 or later, and `/l3a0:decompose-problem` needs 0.6.88 or later, the first release with both of its scripts. `.claude/settings.json` enables the plugin and names its marketplace, as the owner approved on 2026-12-16, but that does not install it. Install it once per machine with `claude plugin marketplace add l3a0/claude-plugins` and then `claude plugin install l3a0@l3a0`. A cloud session needs the same two commands in its environment's setup script, a route nobody has tested here. Update an old install with `claude plugin marketplace update l3a0` and then `claude plugin update l3a0@l3a0`. Restart Claude Code after an install or an update. The plugin also runs a hook before every tool call, which limits only its board agents. A session without one of these skills at the release it needs stops at the step that needs it and reports that, rather than skipping the step.

The plugin's skill serves several repositories, so it splits what differs by the board each one runs. Three facts decide which parts hold here.

1. This repo runs the shared reusable workflow from [l3a0/repo-template](https://github.com/l3a0/repo-template). `.github/workflows/board.yml` calls it at a full commit SHA, so the skill's sections for the shared generator hold. The generator, the page and the tab icon all come from the template at that commit, and this repo keeps no copy of them and no tests of them. It ran its own generator until [issue 785](https://github.com/l3a0/quantitative-trading/issues/785) moved it, and until [l3a0/claude-plugins#35](https://github.com/l3a0/claude-plugins/issues/35) lands, the skill's `### l3a0/quantitative-trading` section still describes that old setup. Its band meanings hold either way.
2. The caller passes two inputs. `title` keeps the heading "Quantitative Trading Build Board", and `data-label: blocked-on-data` keeps the "Waiting on data" column. It names no `icon`, because the icon this repo served was byte-identical to the template's.
3. A change to the board lands in l3a0/repo-template first, and reaches this repo through a pull request that moves the pin. Dependabot is told to leave that pin alone, so the move is always a deliberate pull request. Before moving it, compare three of the template's files between the two commits.
   1. `scripts/build_board.py`. A changed label name, marker grammar, review heading or query field needs a plugin release in the same step, under the skill's `## Generator compatibility`.
   2. `.github/workflows/build-board.yml`. A scope one of its jobs adds has to be granted here too, and `tests/test_board_caller.py` lists the scopes granted.
   3. `.github/workflows/board.yml`, the template's caller. A change to its triggers or its permissions belongs in this repo's copy in the same pull request.

Two limits are worth stating rather than leaving a reader to infer.

1. A "blocked by" link and a sub-issue start no run of the Action, so the session that makes one dispatches the board itself with its own `gh` login, once its changes are in. The skill gives the command and the moments that need it. Everything else a session sets starts a run. The Action's schedule cannot be relied on to catch these, which [issue 587](https://github.com/l3a0/quantitative-trading/issues/587) measured, and the owner ruled on 2026-10-19 that no timer outside GitHub replaces it.
2. What argues for the rule is measured cost rather than a failure. Writing the board by hand cost about $51 a day in session turns and still missed every change no session saw, which [issue 531](https://github.com/l3a0/quantitative-trading/issues/531) measured and [issue 533](https://github.com/l3a0/quantitative-trading/issues/533) moved onto GitHub. Nothing has yet measured what a stale label costs a reader, so setting them is a convention this repo keeps rather than a cost it has priced.

## Research pins

This repo quotes measured numbers from its first commit, so this section
applies from day one. It came from the sibling `trading-strategies` repo,
where each rule was written after the failure it prevents had happened once.

### Re-pinning a number moves the prose that quotes it

The single-authority rule itself is stated once, under Cross-surface
consistency above. What follows here is what it costs in practice.

A document that recomputes a number is a second implementation of the
calculation, and the two drift without either one looking wrong. So when a
regression test is re-pinned, the prose that quotes it moves in the same
change. Grep the rounded and spelled-out forms too, since a narrative quotes a
figure in words where a table quotes it exactly.

### Every pinned number names its vintage and its specification

A pin with no vintage cannot be re-derived, and a re-pin with no vintage cannot
say what moved. The vintage is part of the assertion, not a note beside it.

The specification belongs there for the same reason. Chan's GLD/GDX example
prints a hedge ratio from a through-origin regression on one window and a test
statistic from a regression with an intercept on another, near enough to each
other to read as one result. A pin that names only the number reproduces that
confusion rather than resolving it.

### Match number precision to the data

Present a number at the precision the data supports, and write the same
quantity the same way everywhere it appears. When reproducing a source's
figure, match the source's precision rather than rounding below a real digit
or inventing one. Round from the true value, not from an already-rounded
printout. Where matching a source's precision would only expose disagreement,
stop at the precision that is real.

### Pin a null result rather than leaving it ephemeral

When an experiment kills an idea, record it. A cheap check that is not written
down gets re-derived from scratch every session, and the same dead end costs
the same afternoon twice.

Three surfaces, and a null result needs all three.

1. The code that produced it, deterministic and seeded, reading a committed
   vintage like anything else.
2. A regression test pinning the decisive output, meaning the wrong-signed
   statistic or the percentile that failed, not every intermediate.
3. A written log entry saying what was tried and what killed it.

### Keep the epistemic label loud on every surface

An exploratory result and a registered result are different objects, and a
reader who confuses them draws a conclusion the evidence does not support.

- **Exploratory** means the sample was spent looking. The result kills an idea
  or justifies a closer look. It is never a verdict, however good the number.
- **Registered** means the hypothesis was committed in writing before the
  number was seen. Only a registered result confirms anything.

A replication is exploratory by construction. Reproducing a published figure
spends the sample on a hypothesis someone else already chose, so it can say
whether the number reproduces and nothing more. A replication that survives
earns a registration, not a headline.

### What promotes a result is out-of-sample evidence, not an explanation

A mechanism is a prior, not a requirement. A story about why an effect should
exist raises the odds that it persists, so a coherent one earns trust on less
out-of-sample evidence. It is not a truth condition, and an unexplained effect
is still an effect.

The arbiter is survival on a true holdout, after costs. A result that clears
that bar promotes whether or not anyone can explain it. A persuasive
explanation that has not cleared it does not promote.

### Searching many hypotheses needs its own honesty rail

Trying many variants multiplies the chance that something looks significant by
accident. Where that happens, significance is judged across the whole batch
under a declared false-discovery-rate control rather than one candidate at a
time, the hypothesis space is written down before the search runs, and some
data is held back that the search never loads.

None of that applies to a replication, which tests one number chosen by
someone else. It applies the moment this repo starts varying parameters to see
what works.
