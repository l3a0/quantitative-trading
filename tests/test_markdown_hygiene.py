"""The prose sweeps CLAUDE.md names, run as tests rather than from memory.

The behavior layer pins each sweep on small documents, which is what keeps the
code-fence exemption honest. The repository layer runs the single-document
sweeps over every Markdown file here, so a slip fails the suite locally and in
CI rather than waiting for someone to remember the command.

The cross-document layer reads one document against another. A heading quoted
in prose and an anchor written into a link both name a heading somewhere, and
both stop resolving when the heading is renamed with nothing else noticing.

The suite layer is `TestCitedTestsExist`. It reads every test that README,
the replication log and data/README name against the tests this folder
holds, since a sentence naming a missing test quotes a number nothing
asserts.

The cross-surface layer is `TestTheFigureHasThreeCopies`. The essay's regime
map exists as a PNG, as a base64 copy inlined in the HTML essay, and as an
embed in the blog Markdown. Redrawing it updates one of the three, and nothing
else in this repo would notice the other two.

The layers are named rather than counted, for the reason
`test_the_repo_has_markdown_to_sweep` gives about files. A count is wrong the
moment a layer is added and nothing asserts it.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

from tests.support.markdown_sweep import (
    Attribution,
    Finding,
    ReferenceFinding,
    Unit,
    attribution,
    blank_code,
    blank_fences,
    cited_tests,
    document_headings,
    entry_sections,
    fragment_links,
    heading_index,
    heading_references,
    markdown_files,
    nearest_heading,
    slug,
    suite_index,
    sweep_cited_tests,
    sweep_file,
    sweep_fragment_links,
    sweep_heading_references,
    sweep_text,
    units,
    untitled_tables,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def _rules(findings: list[Finding]) -> list[str]:
    return [finding.rule for finding in findings]


def test_a_tilde_glued_to_punctuation_is_flagged() -> None:
    findings = sweep_text("The floor sits near (~30) on a slow day.\n", Path("x.md"))
    assert _rules(findings) == ["unescaped tilde, write it as \\~"]


def test_a_tilde_glued_to_a_letter_is_flagged() -> None:
    findings = sweep_text("It ran word~30 times.\n", Path("x.md"))
    assert _rules(findings) == ["unescaped tilde, write it as \\~"]


def test_a_tilde_after_whitespace_is_left_alone() -> None:
    # One after whitespace can only open a pair, never close one, so it cannot
    # strike out the text behind it.
    assert sweep_text("It retained ~90% of the return.\n", Path("x.md")) == []


def test_an_escaped_tilde_is_left_alone() -> None:
    assert sweep_text("It retained \\~90% of the return.\n", Path("x.md")) == []


def test_a_tilde_inside_a_backtick_span_is_left_alone() -> None:
    assert sweep_text("Run `rg -n '(?<!x)~'` before finalizing.\n", Path("x.md")) == []


def test_a_tilde_inside_a_fenced_block_is_left_alone() -> None:
    document = "Before.\n\n```bash\nrg -n '(?<!x)~' *.md\n```\n\nAfter.\n"
    assert sweep_text(document, Path("x.md")) == []


def test_a_tilde_after_a_fenced_block_closes_is_flagged_again() -> None:
    document = "```bash\necho (~30)\n```\n\nThe floor sits near (~30).\n"
    findings = sweep_text(document, Path("x.md"))
    assert _rules(findings) == ["unescaped tilde, write it as \\~"]
    assert [finding.line_number for finding in findings] == [5]


def test_a_tilde_fenced_block_does_not_flag_its_own_fence() -> None:
    # A fence may be written with tildes. Its own delimiter must not read as
    # prose, or every tilde-fenced block reports two findings.
    assert sweep_text("~~~python\nx = 1\n~~~\n", Path("x.md")) == []


def test_a_tight_delimiter_row_is_flagged() -> None:
    document = "| a | b |\n|---|---|\n| 1 | 2 |\n"
    findings = sweep_text(document, Path("x.md"))
    assert _rules(findings) == ["tight table delimiter row, pad it as | --- |"]
    assert [finding.line_number for finding in findings] == [2]


def test_a_padded_delimiter_row_is_left_alone() -> None:
    assert sweep_text("| a | b |\n| --- | --- |\n| 1 | 2 |\n", Path("x.md")) == []


def test_blanking_keeps_line_numbers_and_lengths() -> None:
    document = "one\n```\ntwo\n```\nthree\n"
    blanked = blank_code(document)
    assert [len(line) for line in blanked.split("\n")] == [
        len(line) for line in document.split("\n")
    ]


def test_an_unmatched_backtick_run_stays_prose() -> None:
    # A lone backtick opens nothing, so the tilde after it is still prose and
    # still capable of closing a strikethrough pair.
    findings = sweep_text("A stray ` and then word~30.\n", Path("x.md"))
    assert _rules(findings) == ["unescaped tilde, write it as \\~"]


def test_discovery_keeps_untracked_files_and_drops_ignored_ones(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("cache/\n", encoding="utf-8")
    (tmp_path / "tracked.md").write_text("tracked\n", encoding="utf-8")
    (tmp_path / "untracked.md").write_text("written but not added\n", encoding="utf-8")
    (tmp_path / "cache").mkdir()
    (tmp_path / "cache" / "README.md").write_text("a tool wrote this\n", encoding="utf-8")
    subprocess.run(["git", "add", "tracked.md"], cwd=tmp_path, check=True)

    found = [path.relative_to(tmp_path).as_posix() for path in markdown_files(tmp_path)]

    assert found == ["tracked.md", "untracked.md"]


def test_discovery_skips_a_file_deleted_but_still_in_the_index(tmp_path: Path) -> None:
    # git lists an index entry whose file is gone, and reading it raises
    # FileNotFoundError, which reports a pending deletion as a prose failure.
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "kept.md").write_text("kept\n", encoding="utf-8")
    (tmp_path / "removed.md").write_text("about to go\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    (tmp_path / "removed.md").unlink()

    found = [path.relative_to(tmp_path).as_posix() for path in markdown_files(tmp_path)]

    assert found == ["kept.md"]


def test_discovery_fails_loudly_outside_a_repository(tmp_path: Path) -> None:
    # A silent empty list would turn the sweep below into a vacuous pass.
    with pytest.raises(RuntimeError):
        markdown_files(tmp_path)


# Every Markdown file this repo owns, named rather than counted for the reason
# test_the_repo_has_markdown_to_sweep gives, since a sweep that reaches nothing
# passes. That test asserts this set equals what discovery finds, so a change
# that adds, renames or deletes a Markdown file edits this set in the same
# change.
MUST_BE_SWEPT = frozenset(
    {
        ".claude/skills/review-post/SKILL.md",
        ".claude/skills/sketch-notes/SKILL.md",
        ".claude/skills/sync-substack/SKILL.md",
        "CLAUDE.md",
        "README.md",
        "docs/candidate-ranking.md",
        "docs/design.md",
        "docs/replication-log.md",
        "docs/rule-search.md",
        "data/README.md",
        "blog/aud-cad-johansen-lessons.md",
        "blog/aud-cad-rollover-lessons.md",
        "blog/bollinger-band-lessons.md",
        "blog/build-board-on-github-lessons.md",
        "blog/buy-on-gap-lessons.md",
        "blog/calendar-spreads-lessons.md",
        "blog/capped-kelly-allocation-lessons.md",
        "blog/capped-low-beta-lessons.md",
        "blog/coin-toss-expected-value-vs-growth.md",
        "blog/commodity-seasonals-lessons.md",
        "blog/conditional-parameter-optimization-lessons.md",
        "blog/cross-sectional-momentum-lessons.md",
        "blog/crude-oil-calendar-spread-lessons.md",
        "blog/crude-oil-reversal-momentum-lessons.md",
        "blog/equity-seasonals-lessons.md",
        "blog/factor-models-lessons.md",
        "blog/gld-gc-lessons.md",
        "blog/gld-gdx-cointegration-lessons.md",
        "blog/gold-miners-oil-lessons.md",
        "blog/index-arbitrage-lessons.md",
        "blog/johansen-etf-lessons.md",
        "blog/kalman-hedge-lessons.md",
        "blog/kelly-leverage-on-spy.md",
        "blog/khandani-lo-reversal-lessons.md",
        "blog/khandani-lo-small-caps-lessons.md",
        "blog/levered-low-beta-lessons.md",
        "blog/low-beta-holdout-lessons.md",
        "blog/monte-carlo-leverage-lessons.md",
        "blog/opening-gap-lessons.md",
        "blog/pca-factor-momentum-lessons.md",
        "blog/pead-edgar-rerun-lessons.md",
        "blog/post-earnings-drift-lessons.md",
        "blog/price-spread-mean-reversion.md",
        "blog/price-spread-ratio-lessons.md",
        "blog/risk-parity-against-60-40.md",
        "blog/roll-momentum-lessons.md",
        "blog/roll-returns-lessons.md",
        "blog/stationary-candidates-lessons.md",
        "blog/survivorship-and-transaction-costs.md",
        "blog/tu-hypothesis-tests-lessons.md",
        "blog/tu-momentum-lessons.md",
        "blog/usdcad-holdout-lessons.md",
        "blog/usdcad-stationarity-lessons.md",
        "blog/vix-filter-lessons.md",
        "blog/vx-calendar-spread-lessons.md",
        "blog/vx-es-lessons.md",
        "blog/vx-es-roll-return-lessons.md",
        "blog/xle-uso-roll-return-lessons.md",
        "research/book-notes/README.md",
        "research/book-notes/algorithmic-trading.md",
        "research/book-notes/quantitative-trading.md",
        "research/filings/README.md",
        "research/papers/README.md",
        "tests/fixtures/substack/deep-headings.md",
        "tests/fixtures/substack/edge-cases.md",
        "tests/fixtures/substack/every-construct.md",
        "tests/fixtures/substack/image-types.md",
        "tests/fixtures/substack/linked-images.md",
        "tests/fixtures/substack/shape-edges.md",
        "tests/fixtures/substack/subtitle-escapes.md",
        "tests/fixtures/substack/tables.md",
    }
)


def test_findings_far_apart_are_both_reported(tmp_path: Path) -> None:
    """The sweep reads the whole document and reports every finding.

    Two ways to lose a finding leave a green suite: stopping at the first one,
    and reading only the head of a long file. The book notes run past 1400
    lines, so a truncated read would reach a real finding in one of them and
    miss anything below it.
    """
    document = tmp_path / "long.md"
    filler = "\n".join("A clean line." for _ in range(1500))
    document.write_text(f"A floor near (~30).\n{filler}\nA ceiling near (~90).\n")

    findings = sweep_file(document)

    assert [finding.line_number for finding in findings] == [1, 1502]


def test_an_unreadable_document_raises_rather_than_reading_clean(tmp_path: Path) -> None:
    """A read that fails is not a document with nothing wrong in it. Swallowing
    the error would report every unreadable file as clean."""
    directory = tmp_path / "notes.md"
    directory.mkdir()

    with pytest.raises(OSError):
        sweep_file(directory)


def test_the_repo_has_markdown_to_sweep() -> None:
    """Name the files rather than count them.

    A discovery bug turns the parametrized sweep into a vacuous pass, and it
    does not announce itself: the suite goes green with fewer tests. An earlier
    count asked for at least three files against an actual eight, so five could
    vanish unnoticed.

    The two sets must be equal rather than one inside the other. A subset check
    guards only the files someone remembered to list. Under that check, deleting
    a listed entry left the full suite green, so a file nobody listed could later
    vanish from discovery unnoticed. The price is that discovery also counts
    untracked files, so a stray scratch `.md` in a local checkout fails this test
    until it is listed or deleted.
    """
    found = {path.relative_to(REPO_ROOT).as_posix() for path in markdown_files(REPO_ROOT)}
    assert found == MUST_BE_SWEPT, (
        f"listed but not discovered: {sorted(MUST_BE_SWEPT - found)}; "
        f"discovered but not listed in MUST_BE_SWEPT: {sorted(found - MUST_BE_SWEPT)}"
    )


# --- The fence-closing decision ----------------------------------------------
# Every clause of the closing test below was deletable with no test noticing.


def test_a_backtick_fence_is_not_closed_by_a_tilde_line() -> None:
    document = "```bash\n~~~\necho (~30)\n```\n"
    assert sweep_text(document, Path("x.md")) == []


def test_a_longer_run_closes_a_fence() -> None:
    # The closing run may exceed the opening one, so prose after it is prose.
    document = "```\nx\n````\n\nword~30\n"
    findings = sweep_text(document, Path("x.md"))
    assert [finding.line_number for finding in findings] == [5]


def test_a_shorter_run_does_not_close_a_fence() -> None:
    document = "````\n```\nword~30\n````\n"
    assert sweep_text(document, Path("x.md")) == []


def test_a_fence_line_carrying_an_info_string_does_not_close() -> None:
    # Only a bare delimiter closes. A line with an info string opens.
    document = "```\n```python\nword~30\n```\n"
    assert sweep_text(document, Path("x.md")) == []


def test_a_fenced_block_stays_exempt_past_its_second_line() -> None:
    # Clearing the fence unconditionally would end the block after one body
    # line, leaking every longer example in the repo's own docs into prose.
    document = "```bash\nword~30\nword~30\nword~30\n```\n"
    assert sweep_text(document, Path("x.md")) == []


def test_an_indented_fence_is_still_a_fence() -> None:
    document = "  ```\n  word~30\n  ```\n"
    assert sweep_text(document, Path("x.md")) == []


def test_four_spaces_of_indent_is_not_a_fence() -> None:
    # Four spaces is an indented code block, which this sweep does not model,
    # so the delimiter is prose and the line after it is scanned.
    document = "    ```\nword~30\n"
    findings = sweep_text(document, Path("x.md"))
    assert [finding.line_number for finding in findings] == [2]


def test_a_two_character_run_is_not_a_fence() -> None:
    document = "``\nword~30\n``\n"
    findings = sweep_text(document, Path("x.md"))
    assert [finding.line_number for finding in findings] == [2]


def test_a_four_backtick_fence_opens_and_closes() -> None:
    document = "````\nx\n````\n\nword~30\n"
    findings = sweep_text(document, Path("x.md"))
    assert [finding.line_number for finding in findings] == [5]


# --- Backtick spans -----------------------------------------------------------


def test_a_longer_run_does_not_close_a_shorter_span() -> None:
    # The double run does not close the single one, so nothing on the line is
    # a span at all and the tilde is scanned as the prose it is.
    findings = sweep_text("A `word~30 and ``x`` later.\n", Path("x.md"))
    assert _rules(findings) == ["unescaped tilde, write it as \\~"]


def test_a_double_backtick_span_is_not_closed_by_a_single_backtick() -> None:
    # Only a run of exactly two closes it. Anything looser walks off the end
    # of the line, which is a crash rather than a finding.
    assert sweep_text("The span ``a b`\n", Path("x.md")) == []


def test_an_unmatched_run_does_not_swallow_a_later_span() -> None:
    assert sweep_text("A run ``` of three and `x~y` after.\n", Path("x.md")) == []


def test_an_unmatched_run_does_not_stop_the_scan() -> None:
    assert sweep_text("A stray ` and ``x~30`` later.\n", Path("x.md")) == []


def test_a_tilde_after_a_span_closing_backtick_is_left_alone() -> None:
    # The closing backtick is blanked, so the tilde follows whitespace and can
    # only open a pair. Leaving the backtick unblanked would flag this.
    assert sweep_text("Set `flag`~30 percent.\n", Path("x.md")) == []


# --- The two patterns ---------------------------------------------------------


def test_a_tilde_preceded_by_a_tilde_is_left_alone() -> None:
    # A deliberate strikethrough opener is not a slip.
    assert sweep_text("Roughly ~~30 people showed.\n", Path("x.md")) == []


def test_a_tilde_preceded_by_an_angle_bracket_is_left_alone() -> None:
    assert sweep_text("An element a<~b here.\n", Path("x.md")) == []


def test_a_tilde_preceded_by_a_tab_is_left_alone() -> None:
    # The class is whitespace, not a literal space.
    assert sweep_text("A tab\t~30 percent.\n", Path("x.md")) == []


def test_a_one_dash_tight_row_is_flagged() -> None:
    findings = sweep_text("| a |\n|-|\n", Path("x.md"))
    assert _rules(findings) == ["tight table delimiter row, pad it as | --- |"]


def test_a_row_padded_on_one_side_only_is_left_alone() -> None:
    # MD060 is about mixed padding across rows. A half-padded delimiter is not
    # the tight form this sweep exists to catch.
    assert sweep_text("| a |\n|--- |\n", Path("x.md")) == []
    assert sweep_text("| a |\n| ---|\n", Path("x.md")) == []


def test_an_empty_cell_is_not_a_delimiter_row() -> None:
    assert sweep_text("| a | b |\n||\n", Path("x.md")) == []


# --- What a finding reports ---------------------------------------------------


def test_a_finding_quotes_the_source_line_not_the_blanked_one() -> None:
    # The reader opens the file at this line, so the message has to match what
    # they will see there rather than the blanked copy the scan read.
    findings = sweep_text("A `code` and word~30.\n", Path("x.md"))
    assert [finding.line for finding in findings] == ["A `code` and word~30."]


# --- Discovery ----------------------------------------------------------------


def test_discovery_skips_a_markdown_path_that_is_not_a_regular_file(
    tmp_path: Path,
) -> None:
    # A directory named like a document satisfies an existence check and then
    # raises IsADirectoryError from the read.
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "kept.md").write_text("kept\n", encoding="utf-8")
    (tmp_path / "notes.md").write_text("about to become a directory\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    (tmp_path / "notes.md").unlink()
    (tmp_path / "notes.md").mkdir()

    found = [path.relative_to(tmp_path).as_posix() for path in markdown_files(tmp_path)]

    assert found == ["kept.md"]


# Text a book note quotes, which a sweep flags and nothing may edit, keyed by
# the note and the rule it trips. research/book-notes/README.md is where each
# exemption is written down and argued.
QUOTED_IN_A_NOTE = {
    (
        "research/book-notes/algorithmic-trading.md",
        "unescaped tilde, write it as \\~",
    ): "www.cs.ubc.ca/~murphyk/Software/Kalman/kalman.html",
}


def _excused(finding: Finding) -> bool:
    """Whether a finding is only the quoted text an exemption names.

    The quoted text is swapped for a placeholder and the line swept again,
    so a second tilde beside the URL still fails rather than riding on its
    exemption. A placeholder rather than nothing, because deleting the URL
    would leave a tilde glued to its far end sitting after whitespace, where
    the sweep reads it as one that cannot close a strikethrough.
    """
    key = (finding.path.relative_to(REPO_ROOT).as_posix(), finding.rule)
    quoted = QUOTED_IN_A_NOTE.get(key)
    if quoted is None or quoted not in finding.line:
        return False
    rest = sweep_text(finding.line.replace(quoted, "URL"), finding.path)
    return finding.rule not in _rules(rest)


@pytest.mark.parametrize(
    "path", markdown_files(REPO_ROOT), ids=lambda path: str(path.relative_to(REPO_ROOT))
)
def test_every_markdown_file_passes_the_prose_sweeps(path: Path) -> None:
    findings = [finding for finding in sweep_file(path) if not _excused(finding)]
    assert not findings, "\n".join(str(finding) for finding in findings)


@pytest.mark.parametrize("key", sorted(QUOTED_IN_A_NOTE))
def test_every_quoted_exemption_is_still_needed(key: tuple[str, str]) -> None:
    """An exemption whose text has gone excuses nothing and reads as a live rule."""
    name, rule = key
    findings = sweep_file(REPO_ROOT / name)
    assert any(f.rule == rule and QUOTED_IN_A_NOTE[key] in f.line for f in findings)
    assert all(_excused(f) for f in findings if f.rule == rule)


def test_a_second_tilde_beside_a_quoted_url_is_still_flagged() -> None:
    (key,) = [key for key in QUOTED_IN_A_NOTE if "algorithmic-trading" in key[0]]
    line = f"> Found at {QUOTED_IN_A_NOTE[key]} and near (~30) more."
    (finding,) = sweep_text(line + "\n", REPO_ROOT / key[0])
    assert not _excused(finding)
    glued = f"> Found at {QUOTED_IN_A_NOTE[key]}~30 more."
    (finding,) = sweep_text(glued + "\n", REPO_ROOT / key[0])
    assert not _excused(finding)
    alone = f"> Found at {QUOTED_IN_A_NOTE[key]} today."
    (quoted,) = sweep_text(alone + "\n", REPO_ROOT / key[0])
    assert _excused(quoted)


# --- The cross-document layer -------------------------------------------------
# A heading quoted in prose and an anchor written into a link both name a
# heading somewhere else. Neither is a link a renderer resolves, so nothing
# else here notices when the heading is renamed out from under it.


def _repository(tmp_path: Path, files: dict[str, str]) -> Path:
    """A committed repo, since discovery asks git which files it owns."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for name, body in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    return tmp_path


def _messages(findings: list) -> list[str]:
    return [str(finding) for finding in findings]


# --- The unit the attribution scan reads --------------------------------------


def test_a_paragraph_is_one_unit_across_its_lines() -> None:
    # A hard-wrapped file puts the attribution and the span it governs on the
    # same line only by luck, so the scan reads past the wrap.
    found = units("The design doc's\n`## Heading` carries it.\n")
    assert [unit.text for unit in found] == ["The design doc's\n`## Heading` carries it."]


def test_a_blank_line_ends_a_unit() -> None:
    found = units("First.\n\nSecond.\n")
    assert [(unit.text, unit.first_line) for unit in found] == [("First.", 1), ("Second.", 3)]


def test_a_table_row_is_its_own_unit() -> None:
    # A register table is one blank-line paragraph, and reading it whole hands
    # every row's attribution to every other row's span.
    found = units("| a | b |\n| --- | --- |\n| 1 | 2 |\n")
    assert [unit.first_line for unit in found] == [1, 2, 3]
    assert [unit.text for unit in found] == ["| a | b |", "| --- | --- |", "| 1 | 2 |"]


def test_a_table_row_breaks_the_paragraph_around_it() -> None:
    found = units("Lead in.\n| a |\nTrail.\n")
    assert [(unit.text, unit.first_line) for unit in found] == [
        ("Lead in.", 1),
        ("| a |", 2),
        ("Trail.", 3),
    ]


def test_a_list_item_is_its_own_unit() -> None:
    # A tight list is one blank-line paragraph and each item carries its own
    # subject, so reading the list whole lends one item's attribution to the
    # next item's span. CLAUDE.md already writes a list of that shape.
    found = units("- First names a file.\n- Second quotes a heading.\n")
    assert [(unit.text, unit.first_line) for unit in found] == [
        ("- First names a file.", 1),
        ("- Second quotes a heading.", 2),
    ]


def test_a_numbered_item_is_its_own_unit() -> None:
    found = units("1. First.\n2. Second.\n")
    assert [unit.first_line for unit in found] == [1, 2]


def test_a_continuation_line_joins_the_item_above_it() -> None:
    # A wrapped item is indented rather than marked, so it belongs to the
    # item it continues and not to a unit of its own.
    found = units("- An item that runs on\n  past the margin.\n- The next one.\n")
    assert [unit.text for unit in found] == [
        "- An item that runs on\n  past the margin.",
        "- The next one.",
    ]


def test_a_unit_reports_the_line_an_offset_sits_on() -> None:
    # The finding points at the line the span sits on, which the paragraph
    # rule would otherwise lose to the line the unit starts at.
    unit = units("one\ntwo\nthree\n")[0]
    assert [unit.line_of(unit.text.index(word)) for word in ("one", "two", "three")] == [1, 2, 3]


# --- The heading index --------------------------------------------------------


def test_a_heading_carries_its_level_and_its_text() -> None:
    found = document_headings("# Title\n\ntext\n\n### Deep\n")
    assert [(head.level, head.text) for head in found] == [(1, "Title"), (3, "Deep")]


def test_a_hash_inside_a_fence_is_not_a_heading() -> None:
    # A line starting `#` inside a shell fence is a comment. CLAUDE.md has two,
    # and an index counting them lets a reference resolve against a comment.
    assert document_headings("```bash\n# Not a heading\n```\n") == []


def test_a_closing_hash_run_is_not_part_of_the_heading_text() -> None:
    assert [head.text for head in document_headings("## Closed ##\n")] == ["Closed"]


def test_a_repeated_heading_text_takes_githubs_numeric_suffix() -> None:
    # MD024 is set to siblings_only on purpose, so the log repeats a table
    # heading per entry and a third entry produces a second repeat.
    found = document_headings("### The verdicts\n\n### The verdicts\n\n### The verdicts\n")
    assert [head.slug for head in found] == ["the-verdicts", "the-verdicts-1", "the-verdicts-2"]


def test_the_index_keys_headings_by_the_path_handed_in(tmp_path: Path) -> None:
    (tmp_path / "one.md").write_text("## One\n", encoding="utf-8")
    index = heading_index([tmp_path / "one.md"])
    assert [head.span for head in index[tmp_path / "one.md"]] == ["## One"]


# --- The anchor a heading produces --------------------------------------------


def test_a_slug_lowercases_and_hyphenates() -> None:
    assert slug("How work is cut and ordered") == "how-work-is-cut-and-ordered"


def test_a_slug_drops_punctuation_and_emphasis() -> None:
    assert slug("Entry 1: GLD/GDX and KO/PEP, Chan's *Quantitative Trading*") == (
        "entry-1-gldgdx-and-kopep-chans-quantitative-trading"
    )


def test_a_slug_drops_a_code_spans_backticks() -> None:
    # The price-spread post's "What does `γ` do?" is the heading this holds.
    # GitHub renders its anchor as what-does-γ-do, the same as with a bare γ.
    assert slug("What does `γ` do?") == slug("What does γ do?") == "what-does-γ-do"


def test_a_slug_keeps_digits_underscores_and_hyphens() -> None:
    assert slug("Pass 2_3 and non-obvious") == "pass-2_3-and-non-obvious"


# --- Which document a sentence attributes a heading to ------------------------


def _attributed(text: str, span: str, document: Path, root: Path, known=()) -> Attribution:
    start = text.index(span)
    return attribution(Unit(text, 1), start, start + len(span), document, root, set(known))


def test_a_positional_word_after_the_span_names_the_document_it_is_in() -> None:
    here = Path("/repo/data/README.md")
    named = _attributed("`## Header shape` below is why.", "`## Header shape`", here, Path("/repo"))
    assert named.target == here


def test_a_positional_word_elsewhere_in_the_unit_does_not_attribute() -> None:
    # CLAUDE.md's pull request paragraph ends "the writing-style rules above"
    # with five correct spans in front of it. Accepting the word anywhere in
    # the unit fails all five.
    text = "Lead with `## Why`, then `## What`. The prose obeys the rules above."
    named = _attributed(text, "`## Why`", Path("/repo/CLAUDE.md"), Path("/repo"))
    assert named.target is None and not named.path_shaped


def test_a_positional_word_still_binds_across_a_wrapped_line() -> None:
    # Re-wrapping a paragraph is an edit nothing announces, and a line scan
    # goes quiet when the wrap lands between the span and the word.
    here = Path("/repo/data/README.md")
    text = "The check compares the record against `## Header shape`\nbelow, which says why."
    assert _attributed(text, "`## Header shape`", here, Path("/repo")).target == here


def test_a_markdown_link_attributes_the_span_that_follows_it(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("## Status\n", encoding="utf-8")
    named = _attributed(
        "and [README.md](README.md)'s `## Status` names what runs today.",
        "`## Status`",
        tmp_path / "CLAUDE.md",
        tmp_path,
        known=[(tmp_path / "README.md").resolve()],
    )
    assert named.target == (tmp_path / "README.md").resolve()


def test_a_link_resolves_from_the_file_holding_it(tmp_path: Path) -> None:
    # docs/design.md writes `../data/README.md`, which is what a renderer
    # follows and is not where the repository root would look.
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "README.md").write_text("## Header shape\n", encoding="utf-8")
    (tmp_path / "docs").mkdir()
    named = _attributed(
        "the prose in [data/README.md](../data/README.md)'s `## Header shape`",
        "`## Header shape`",
        tmp_path / "docs" / "design.md",
        tmp_path,
        known=[(tmp_path / "data" / "README.md").resolve()],
    )
    assert named.target == (tmp_path / "data" / "README.md").resolve()


def test_a_backticked_filename_resolves_from_the_repository_root(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("## The write-up\n", encoding="utf-8")
    named = _attributed(
        "`README.md`'s `## The write-up` lists the rest.",
        "`## The write-up`",
        tmp_path / "CLAUDE.md",
        tmp_path,
        known=[(tmp_path / "README.md").resolve()],
    )
    assert named.target == (tmp_path / "README.md").resolve()


def test_the_nearest_attribution_wins(tmp_path: Path) -> None:
    # A register row carries several links, and the span belongs to the one
    # beside it rather than to the first in the row.
    for name in ("one.md", "two.md"):
        (tmp_path / name).write_text("## Shared\n", encoding="utf-8")
    known = [(tmp_path / name).resolve() for name in ("one.md", "two.md")]
    named = _attributed(
        "| `one.md` sets it out and `two.md`'s `## Shared` repeats it. |",
        "`## Shared`",
        tmp_path / "docs.md",
        tmp_path,
        known=known,
    )
    assert named.target == (tmp_path / "two.md").resolve()


def test_an_alias_resolves_through_the_table(tmp_path: Path) -> None:
    # The reference whose target has actually moved carries no path at all.
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "design.md").write_text("## How work is cut and ordered\n", "utf-8")
    named = _attributed(
        "The design doc's `## How work is cut and ordered` carries the rules.",
        "`## How work is cut and ordered`",
        tmp_path / "CLAUDE.md",
        tmp_path,
        known=[(tmp_path / "docs" / "design.md").resolve()],
    )
    assert named.target == (tmp_path / "docs" / "design.md").resolve()


def test_an_attribution_naming_no_tracked_document_stays_path_shaped(tmp_path: Path) -> None:
    named = _attributed(
        "`docs/build-plan.md`'s `## The order` says so.",
        "`## The order`",
        tmp_path / "CLAUDE.md",
        tmp_path,
    )
    assert named.target is None and named.path_shaped


def test_a_span_with_nothing_attributing_it_resolves_to_nothing() -> None:
    named = _attributed(
        "An issue body opens with `## Done when`.",
        "`## Done when`",
        Path("/repo/docs/design.md"),
        Path("/repo"),
    )
    assert named.target is None and not named.path_shaped


def test_a_one_hash_span_is_a_comment_rather_than_a_heading(tmp_path: Path) -> None:
    # A shell or Python comment is quoted in backticks the same way a heading
    # is, and prose in this repo writes plenty of them.
    root = _repository(
        tmp_path,
        {"CLAUDE.md": "The design doc explains `# type: ignore`.\n", "docs/design.md": "# D\n"},
    )
    assert sweep_heading_references(root) == []


def test_an_alias_needs_its_own_word_boundaries(tmp_path: Path) -> None:
    # "the design docs" names no one document, so it attributes nothing.
    named = _attributed(
        "Neither the design docs nor the tracker keep a body's `## Evidence`.",
        "`## Evidence`",
        tmp_path / "CLAUDE.md",
        tmp_path,
    )
    assert named.target is None and not named.path_shaped


def test_a_url_ending_in_md_is_not_an_attribution(tmp_path: Path) -> None:
    # A link to another repository's file names nothing this checkout holds,
    # so reporting it would fail correct prose rather than find a deletion.
    for written in (
        "The template's `https://github.com/l3a0/repo-template/blob/main/CLAUDE.md`",
        "The template's [CLAUDE.md](https://github.com/l3a0/repo-template/blob/main/CLAUDE.md)",
    ):
        named = _attributed(
            f"{written} and a body's `## Why` after it.",
            "`## Why`",
            tmp_path / "CLAUDE.md",
            tmp_path,
        )
        assert named.target is None and not named.path_shaped


def test_a_home_directory_path_is_not_an_attribution(tmp_path: Path) -> None:
    # CLAUDE.md names the owner's global instructions file this way today.
    named = _attributed(
        "The owner's global `~/.claude/CLAUDE.md` is the source, and its `## Writing style` wins.",
        "`## Writing style`",
        tmp_path / "CLAUDE.md",
        tmp_path,
    )
    assert named.target is None and not named.path_shaped


def test_a_backticked_filename_written_upwards_resolves_from_the_document(
    tmp_path: Path,
) -> None:
    # The repository root has no parent to climb to, so `../` can only mean
    # the directory the sentence is written in.
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "README.md").write_text("## Header shape\n", encoding="utf-8")
    (tmp_path / "docs").mkdir()
    named = _attributed(
        "`../data/README.md`'s `## Header shape` states it.",
        "`## Header shape`",
        tmp_path / "docs" / "design.md",
        tmp_path,
        known=[(tmp_path / "data" / "README.md").resolve()],
    )
    assert named.target == (tmp_path / "data" / "README.md").resolve()


def test_a_positional_attribution_records_the_word_it_matched() -> None:
    here = Path("/repo/data/README.md")
    named = _attributed("`## Header shape` below is why.", "`## Header shape`", here, Path("/repo"))
    assert named.written == "below"


def test_a_python_filename_is_not_an_attribution(tmp_path: Path) -> None:
    # Only a Markdown file can hold a Markdown heading, so a source file
    # beside a span leaves the span unattributed rather than reported.
    named = _attributed(
        "[src/chan/vintage.py](src/chan/vintage.py) and `## Done when` after it.",
        "`## Done when`",
        tmp_path / "docs.md",
        tmp_path,
    )
    assert named.target is None and not named.path_shaped


# --- What a reference finding says --------------------------------------------


def test_the_nearest_heading_is_the_one_sharing_most_words() -> None:
    present = document_headings("## How work is cut\n\n## What this repo is for\n")
    assert nearest_heading("How work is cut and ordered", present) == "## How work is cut"


def test_no_shared_word_suggests_nothing() -> None:
    # An unrelated heading offered as the answer sends a reader to the wrong
    # section, which is worse than saying nothing.
    present = document_headings("## Configuration\n")
    assert nearest_heading("Status", present) == ""


def test_a_finding_names_the_file_the_line_the_span_and_the_nearest_heading() -> None:
    finding = ReferenceFinding(
        Path("CLAUDE.md"), 6, "## Status", "names no heading in README.md", "## Statuses"
    )
    assert str(finding) == (
        "CLAUDE.md:6: `## Status` names no heading in README.md, nearest present is `## Statuses`"
    )


def test_a_finding_with_no_suggestion_says_nothing_about_one() -> None:
    finding = ReferenceFinding(Path("CLAUDE.md"), 6, "## Status", "names no heading in README.md")
    assert str(finding) == "CLAUDE.md:6: `## Status` names no heading in README.md"


# --- The heading sweep, end to end --------------------------------------------


def test_a_renamed_heading_fails_and_the_message_names_the_one_that_replaced_it(
    tmp_path: Path,
) -> None:
    root = _repository(
        tmp_path,
        {
            "CLAUDE.md": "See [README.md](README.md)'s `## Status` for what runs.\n",
            "README.md": "# Repo\n\n## Status of each replication\n\nRows.\n",
        },
    )
    findings = sweep_heading_references(root)
    assert _messages(findings) == [
        "CLAUDE.md:1: `## Status` names no heading in README.md, "
        "nearest present is `## Status of each replication`"
    ]


def test_a_rename_sharing_no_word_is_still_caught_and_suggests_nothing(tmp_path: Path) -> None:
    root = _repository(
        tmp_path,
        {
            "CLAUDE.md": "See [README.md](README.md)'s `## Status` for what runs.\n",
            "README.md": "# Repo\n\n## Where the numbers come from\n\nRows.\n",
        },
    )
    assert _messages(sweep_heading_references(root)) == [
        "CLAUDE.md:1: `## Status` names no heading in README.md"
    ]


def test_a_demoted_heading_fails_although_its_text_is_still_there(tmp_path: Path) -> None:
    # Nothing was renamed and nothing moved, and the reference still sends a
    # reader to a section that is not at the level the prose says.
    root = _repository(
        tmp_path,
        {
            "CLAUDE.md": "See [README.md](README.md)'s `## Status` for what runs.\n",
            "README.md": "# Repo\n\n### Status\n\nRows.\n",
        },
    )
    assert _messages(sweep_heading_references(root)) == [
        "CLAUDE.md:1: `## Status` names no heading in README.md, nearest present is `### Status`"
    ]


def test_a_span_attributed_to_a_document_this_repo_does_not_keep_is_reported(
    tmp_path: Path,
) -> None:
    # What a retired document leaves behind. Skipping an attribution that does
    # not resolve would make the sweep quiet about exactly that deletion.
    root = _repository(tmp_path, {"CLAUDE.md": "`docs/build-plan.md`'s `## The order` says.\n"})
    assert _messages(sweep_heading_references(root)) == [
        "CLAUDE.md:1: `## The order` is attributed to docs/build-plan.md, "
        "which this repo does not keep"
    ]


def test_a_past_tense_record_naming_a_retired_document_stays_quiet(tmp_path: Path) -> None:
    # The branch is keyed on the span rather than on the filename, so a
    # sentence saying a file used to hold something reports nothing.
    root = _repository(tmp_path, {"CLAUDE.md": "`docs/build-plan.md` used to hold both.\n"})
    assert sweep_heading_references(root) == []


def test_a_span_nothing_attributes_is_left_alone(tmp_path: Path) -> None:
    # An issue body's `## Done when` is not a rename of anything, and a
    # fallback requiring the heading to exist somewhere fails nine correct
    # sentences in this repo.
    root = _repository(tmp_path, {"docs.md": "An issue body opens with `## Done when`.\n"})
    assert sweep_heading_references(root) == []


def test_a_table_row_does_not_lend_its_attribution_to_the_next_row(tmp_path: Path) -> None:
    # Reading the table as one paragraph fails both rows below, which are
    # correct prose. Removing the table-row split is what this pins.
    root = _repository(
        tmp_path,
        {
            "docs.md": (
                "| Row | Note |\n"
                "| --- | --- |\n"
                "| A | [README.md](README.md)'s `## Status` lists it. |\n"
                "| B | An issue body opens with `## Done when`. |\n"
            ),
            "README.md": "# Repo\n\n## Status\n",
        },
    )
    assert sweep_heading_references(root) == []


def test_a_heading_span_wrapped_across_two_lines_still_resolves(tmp_path: Path) -> None:
    root = _repository(
        tmp_path,
        {
            "docs.md": "See [README.md](README.md)'s `## How work is\ncut and ordered` for it.\n",
            "README.md": "# Repo\n\n## How work is cut and ordered\n",
        },
    )
    assert sweep_heading_references(root) == []


def test_a_heading_quoted_inside_a_fence_is_not_a_reference(tmp_path: Path) -> None:
    root = _repository(
        tmp_path,
        {"docs.md": "```bash\ngrep -n '[README.md](README.md)' && echo '`## Gone`'\n```\n"},
    )
    assert sweep_heading_references(root) == []


# --- The anchor sweep, end to end ---------------------------------------------


def test_an_anchor_no_heading_produces_is_flagged(tmp_path: Path) -> None:
    root = _repository(tmp_path, {"docs.md": "# Doc\n\n[Jump](#the-order)\n\n## The ordering\n"})
    assert _messages(sweep_fragment_links(root)) == [
        "docs.md:3: `#the-order` names no anchor in docs.md, nearest present is `## The ordering`"
    ]


def test_an_anchor_matching_a_heading_resolves(tmp_path: Path) -> None:
    root = _repository(tmp_path, {"docs.md": "# Doc\n\n[Jump](#the-order)\n\n## The order\n"})
    assert sweep_fragment_links(root) == []


def test_a_repeated_headings_suffixed_anchor_resolves(tmp_path: Path) -> None:
    # The log's Contents links depend on the suffix, and a third entry adds a
    # second repeat of each of its four repeated texts.
    root = _repository(
        tmp_path,
        {
            "log.md": "[One](#the-verdicts)\n[Two](#the-verdicts-1)\n\n## The verdicts\n\n"
            "## The verdicts\n"
        },
    )
    assert sweep_fragment_links(root) == []


def test_a_cross_document_anchor_resolves_against_the_other_file(tmp_path: Path) -> None:
    root = _repository(
        tmp_path,
        {
            "docs/log.md": "[Terms](design.md#vocabulary)\n",
            "docs/design.md": "# Design\n\n## Vocabulary\n",
        },
    )
    assert sweep_fragment_links(root) == []


def test_a_cross_document_anchor_that_stopped_resolving_is_flagged(tmp_path: Path) -> None:
    root = _repository(
        tmp_path,
        {
            "docs/log.md": "[Terms](design.md#vocabulary)\n",
            "docs/design.md": "# Design\n\n## Pinned vocabulary\n",
        },
    )
    assert _messages(sweep_fragment_links(root)) == [
        "docs/log.md:1: `design.md#vocabulary` names no anchor in docs/design.md, "
        "nearest present is `## Pinned vocabulary`"
    ]


def test_an_anchor_into_a_document_this_repo_does_not_keep_is_flagged(tmp_path: Path) -> None:
    root = _repository(tmp_path, {"docs.md": "[Order](build-plan.md#the-order)\n"})
    assert _messages(sweep_fragment_links(root)) == [
        "docs.md:1: `build-plan.md#the-order` points at a document this repo does not keep"
    ]


def test_an_anchor_into_a_tracked_file_this_sweep_cannot_index_is_left_alone(
    tmp_path: Path,
) -> None:
    # The committed HTML essay is a prose surface this repo keeps and this
    # sweep cannot read headings from. Calling it missing is a false claim
    # about a tracked file.
    root = _repository(
        tmp_path,
        {
            "README.md": "# R\n\nSee [the essay](docs/essay.html#lesson-three).\n",
            "docs/essay.html": "<h2 id='lesson-three'>Lesson three</h2>\n",
        },
    )
    assert sweep_fragment_links(root) == []


def test_a_root_absolute_anchor_resolves_from_the_repository_root(tmp_path: Path) -> None:
    # A leading slash is repository-absolute on GitHub rather than a machine
    # path, and reading it as one sends every such link to a file nobody has.
    root = _repository(
        tmp_path,
        {"docs/design.md": "# D\n\n## Vocabulary\n\n[Terms](/docs/design.md#vocabulary)\n"},
    )
    assert sweep_fragment_links(root) == []


def test_an_external_fragment_link_is_left_alone(tmp_path: Path) -> None:
    root = _repository(tmp_path, {"docs.md": "[Spec](https://example.com/page#section)\n"})
    assert sweep_fragment_links(root) == []


def test_an_anchor_inside_a_fence_is_not_a_link(tmp_path: Path) -> None:
    root = _repository(tmp_path, {"docs.md": "```markdown\n[Gone](#no-such-heading)\n```\n"})
    assert sweep_fragment_links(root) == []


# --- The two whole-repo assertions ---------------------------------------------


def test_the_repo_has_references_to_sweep() -> None:
    """Name the shape rather than count the references.

    Both sweeps below arrive empty and stay empty, so a scan that matches
    nothing and a repo with nothing wrong in it are the same green suite. This
    is what tells them apart. A count would go stale on the next paragraph
    anybody writes, which is what `test_the_repo_has_markdown_to_sweep`
    already decided about files.
    """
    quoted = [one for one in heading_references(REPO_ROOT) if one.attributed.target]
    anchors = [link for link in fragment_links(REPO_ROOT) if link.document]
    assert quoted, "no quoted heading in this repo is attributed to a document it keeps"
    assert anchors, "no fragment link in this repo resolves to a document it keeps"


def test_no_prose_surface_quotes_a_heading_that_is_not_there() -> None:
    """A quoted heading is not a link, so nothing else here resolves it.

    A reader who cannot find the section guesses which one was meant, or
    concludes the instructions are stale and discounts the rest. CLAUDE.md is
    loaded at the start of every session, so the second reading is paid by
    every session after the drift lands.
    """
    findings = sweep_heading_references(REPO_ROOT)
    assert not findings, "\n".join(_messages(findings))


def test_every_fragment_link_resolves_to_a_heading() -> None:
    """CLAUDE.md says to verify the Contents anchors by hand when a heading
    changes. This is that, executed. An anchor nobody kept still renders as a
    working link, and GitHub answers it by leaving the reader at the top."""
    findings = sweep_fragment_links(REPO_ROOT)
    assert not findings, "\n".join(_messages(findings))


# --- The suite layer ----------------------------------------------------------
# A test named in prose is a reference into tests/ rather than into another
# document, and the suite is what gives a quoted number its authority. Each
# case below builds a small suite in a temporary folder, so the index is read
# from files whose contents the case states.

CITING_DOCUMENTS = (
    "README.md",
    "docs/replication-log.md",
    "data/README.md",
    "docs/candidate-ranking.md",
    "docs/rule-search.md",
)


def _cited_findings(tmp_path: Path, prose: str, suite: dict[str, str]) -> list[str]:
    tests = tmp_path / "tests"
    tests.mkdir()
    for name, body in suite.items():
        (tests / name).write_text(body, encoding="utf-8")
    document = tmp_path / "README.md"
    document.write_text(prose, encoding="utf-8")
    return _messages(sweep_cited_tests([document], tmp_path, suite_index(tests)))


PANELS = """
class TestThePanels:
    def test_the_large_cap_panel(self): ...

class TestTheVintages:
    def test_the_small_cap_file(self): ...

def test_the_manifest_reads(): ...
"""


class TestCitedTestsExist:
    def test_a_class_and_its_test_resolve(self, tmp_path: Path) -> None:
        prose = "`TestThePanels::test_the_large_cap_panel` pins the span.\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_test_under_the_wrong_class_names_the_class_it_is_under(self, tmp_path: Path) -> None:
        # README carried this exact mistake from the pull request that wrote
        # the sentence until a review loop found it by hand.
        prose = "`TestTheVintages::test_the_large_cap_panel` pins the span.\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == [
            "README.md:1: `TestTheVintages::test_the_large_cap_panel` names no test in"
            " the suite, nearest present is"
            " `tests/test_panels.py::TestThePanels::test_the_large_cap_panel`"
        ]

    def test_the_same_name_under_another_class_beats_a_closer_spelling(
        self, tmp_path: Path
    ) -> None:
        # The decoy shares as many words and sorts first, so only the rule
        # that prefers the same test name picks the class that holds it.
        suite = {
            "test_a.py": "class TestTheVintages:\n    def test_the_large_cap_file(self): ...\n",
            "test_b.py": PANELS,
        }
        prose = "`TestTheVintages::test_the_large_cap_panel` pins the span.\n"
        (finding,) = _cited_findings(tmp_path, prose, suite)
        assert finding.endswith(
            "nearest present is `tests/test_b.py::TestThePanels::test_the_large_cap_panel`"
        )

    def test_a_renamed_test_is_flagged(self, tmp_path: Path) -> None:
        prose = "`TestThePanels::test_the_mid_cap_panel` pins the span.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.endswith(
            "nearest present is `tests/test_panels.py::TestThePanels::test_the_large_cap_panel`"
        )

    def test_a_class_on_its_own_resolves_and_a_missing_one_is_flagged(self, tmp_path: Path) -> None:
        prose = "`TestThePanels` holds it, and `TestTheMidCaps` does not exist.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.startswith("README.md:1: `TestTheMidCaps` names no test in the suite")

    def test_a_bare_test_name_resolves_to_a_function_or_a_method(self, tmp_path: Path) -> None:
        prose = "`test_the_manifest_reads` and `test_the_small_cap_file` both run.\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_bare_test_name_the_suite_lacks_is_flagged(self, tmp_path: Path) -> None:
        prose = "`test_the_manifest_writes` runs.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.startswith("README.md:1: `test_the_manifest_writes` names no test")

    def test_a_continuation_takes_the_class_cited_before_it(self, tmp_path: Path) -> None:
        prose = (
            "| 1 | `TestTheVintages::test_the_small_cap_file` |\n"
            "| 2 | `TestThePanels::test_the_large_cap_panel` |\n"
            "| 3 | the same, and `::test_the_large_cap_panel` |\n"
        )
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_continuation_after_another_class_is_flagged(self, tmp_path: Path) -> None:
        # The replication log carried three of these. Each pointed back at a
        # row further up while a different class sat in between.
        prose = (
            "| 1 | `TestThePanels::test_the_large_cap_panel` |\n"
            "| 2 | `TestTheVintages::test_the_small_cap_file` |\n"
            "| 3 | `::test_the_large_cap_panel` |\n"
        )
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.startswith("README.md:3: `::test_the_large_cap_panel` names no test")

    def test_a_named_file_must_hold_the_test(self, tmp_path: Path) -> None:
        suite = {"test_panels.py": PANELS, "test_other.py": "def test_elsewhere(): ...\n"}
        prose = "`tests/test_other.py::TestThePanels::test_the_large_cap_panel` pins it.\n"
        (finding,) = _cited_findings(tmp_path, prose, suite)
        assert "names no test in tests/test_other.py" in finding

    def test_a_continuation_after_a_named_file_takes_that_citations_class(
        self, tmp_path: Path
    ) -> None:
        prose = (
            "`TestTheVintages::test_the_small_cap_file`, then\n"
            "`tests/test_panels.py::TestThePanels::test_the_large_cap_panel` and\n"
            "`::test_the_large_cap_panel`\n"
        )
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_named_file_holding_the_test_resolves(self, tmp_path: Path) -> None:
        prose = "`tests/test_panels.py::test_the_manifest_reads` and `::test_the_manifest_reads`\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_test_file_this_repo_does_not_keep_is_flagged(self, tmp_path: Path) -> None:
        prose = "`tests/test_panels.py` and `tests/test_gone.py` hold the pins.\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == [
            "README.md:1: `tests/test_gone.py` names tests/test_gone.py,"
            " which this repo does not keep"
        ]

    def test_a_file_named_beside_a_class_does_not_bind_it(self, tmp_path: Path) -> None:
        # README names a test file in a paragraph for one sentence and a class
        # in another file for the next. Binding the two failed twelve correct
        # citations on main.
        suite = {"test_panels.py": PANELS, "test_figure.py": "def test_draws(): ...\n"}
        prose = (
            "`TestThePanels` pins the numbers, and\n"
            "[tests/test_figure.py](tests/test_figure.py) holds the picture.\n"
        )
        assert _cited_findings(tmp_path, prose, suite) == []

    def test_a_parametrize_id_is_read_past(self, tmp_path: Path) -> None:
        prose = "`TestThePanels::test_the_large_cap_panel[A]` and `::test_the_large_cap_panel[B]`\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_an_inherited_test_belongs_to_the_subclass(self, tmp_path: Path) -> None:
        suite = {
            "test_runs.py": (
                "class _Shared:\n"
                "    def test_the_figures(self): ...\n"
                "\n"
                "class TestTheArchiveRuns(_Shared):\n"
                "    pass\n"
            )
        }
        prose = "`TestTheArchiveRuns::test_the_figures[C]` pins it.\n"
        assert _cited_findings(tmp_path, prose, suite) == []

    def test_a_citation_inside_a_fence_is_not_read(self, tmp_path: Path) -> None:
        # A tilde fence, because without blanking a backtick fence's own runs
        # pair with the span inside it and the case would pass either way.
        prose = "~~~text\n`TestTheMidCaps` pins it.\n~~~\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_span_shaped_otherwise_is_not_a_citation(self, tmp_path: Path) -> None:
        prose = (
            "`urca::ur.df`, `tests/test_*_figures.py`, `testpaths`, `Foo::bar`\n"
            "and `Testing` are not tests.\n"
        )
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_an_attribute_of_a_test_class_checks_the_class(self, tmp_path: Path) -> None:
        # README cites a constant a test class carries, which goes stale with
        # the class rather than with any test in it.
        prose = "`TestThePanels.MATLAB_5PCT` holds, and `TestTheMidCaps.LIMIT` does not.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.startswith("README.md:1: `TestTheMidCaps.LIMIT` names no test")

    def test_a_span_wrapped_across_a_line_does_not_hide_what_follows(self, tmp_path: Path) -> None:
        # The replication log wraps spans like the first one here. Reading a
        # span as ending at the line end pairs its closing backtick with the
        # next opening one, and the missing class after it goes unread.
        prose = (
            "The run prints `Verdict: REJECTS the\n"
            "no-cointegration null`, and `TestTheMidCaps` pins it.\n"
        )
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.startswith("README.md:2: `TestTheMidCaps` names no test")

    def test_a_continuation_does_not_reach_past_an_entry_heading(self, tmp_path: Path) -> None:
        prose = (
            "## Entry 1\n\n`TestThePanels::test_the_large_cap_panel` pins it.\n\n"
            "## Entry 2\n\n`::test_the_large_cap_panel` pins it too.\n"
        )
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding == (
            "README.md:7: `::test_the_large_cap_panel` continues no class cited before"
            " it in its section, nearest present is"
            " `tests/test_panels.py::TestThePanels::test_the_large_cap_panel`"
        )

    def test_a_continuation_reaches_past_a_lower_heading(self, tmp_path: Path) -> None:
        # The log's "What each row says" table continues citations from the
        # table under the heading before it.
        prose = (
            "`TestThePanels::test_the_large_cap_panel` pins it.\n\n"
            "### What each row says\n\n`::test_the_large_cap_panel` pins it too.\n"
        )
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_file_named_alone_keeps_the_class_before_it(self, tmp_path: Path) -> None:
        suite = {"test_panels.py": PANELS, "test_figure.py": "def test_draws(): ...\n"}
        prose = (
            "| 1 | `TestThePanels::test_the_large_cap_panel` |\n"
            "| 2 | drawn by `tests/test_figure.py` |\n"
            "| 3 | `::test_the_large_cap_panel` |\n"
        )
        assert _cited_findings(tmp_path, prose, suite) == []

    def test_a_continuation_stays_in_the_file_cited_before_it(self, tmp_path: Path) -> None:
        suite = {"test_panels.py": PANELS, "test_other.py": "def test_elsewhere(): ...\n"}
        prose = "`tests/test_other.py::test_elsewhere` and `::test_the_manifest_reads`\n"
        (finding,) = _cited_findings(tmp_path, prose, suite)
        assert "names no test in tests/test_other.py" in finding

    def test_a_class_citation_leaves_the_file_cited_before_it(self, tmp_path: Path) -> None:
        suite = {"test_panels.py": PANELS, "test_other.py": "def test_elsewhere(): ...\n"}
        prose = (
            "`tests/test_other.py::test_elsewhere`, then `TestThePanels` and\n"
            "`::test_the_large_cap_panel`, then\n"
            "`tests/test_other.py::test_elsewhere` and\n"
            "`TestTheVintages::test_the_small_cap_file`\n"
        )
        assert _cited_findings(tmp_path, prose, suite) == []

    def test_a_named_file_needs_the_node_id_pytest_would_take(self, tmp_path: Path) -> None:
        # The replication log cited four tests by file and bare name while
        # they sat under a class, which pytest refuses on the command line.
        prose = "`tests/test_panels.py::test_the_large_cap_panel` pins it.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.endswith(
            "nearest present is `tests/test_panels.py::TestThePanels::test_the_large_cap_panel`"
        )

    def test_a_named_file_reads_past_a_parametrize_id(self, tmp_path: Path) -> None:
        prose = "`tests/test_panels.py::TestThePanels::test_the_large_cap_panel[C]`\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == []

    def test_a_misspelt_bare_name_suggests_the_method_it_resembles(self, tmp_path: Path) -> None:
        prose = "`test_the_small_cap_files` runs.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.endswith(
            "nearest present is `tests/test_panels.py::TestTheVintages::test_the_small_cap_file`"
        )

    def test_a_missing_class_suggests_a_class_split_at_its_capitals(self, tmp_path: Path) -> None:
        # The method shares two words and the class one, so only comparing a
        # class with classes, word by capitalised word, suggests the class.
        prose = "`TestTheVintagesFile` holds it.\n"
        (finding,) = _cited_findings(tmp_path, prose, {"test_panels.py": PANELS})
        assert finding.endswith("nearest present is `tests/test_panels.py::TestTheVintages`")

    def test_a_name_sharing_no_word_suggests_nothing(self, tmp_path: Path) -> None:
        prose = "`test_qqq_zzz` runs.\n"
        assert _cited_findings(tmp_path, prose, {"test_panels.py": PANELS}) == [
            "README.md:1: `test_qqq_zzz` names no test in the suite"
        ]

    def test_the_index_holds_classes_their_tests_and_module_functions(self, tmp_path: Path) -> None:
        helper = "\nclass _Shared:\n    def test_the_figures(self): ...\n"
        (tmp_path / "test_panels.py").write_text(PANELS + helper, encoding="utf-8")
        (tmp_path / "helpers.py").write_text("def test_not_collected(): ...\n", "utf-8")
        assert suite_index(tmp_path) == {
            "test_panels.py": frozenset(
                {
                    "TestThePanels",
                    "TestThePanels::test_the_large_cap_panel",
                    "TestTheVintages",
                    "TestTheVintages::test_the_small_cap_file",
                    "test_the_manifest_reads",
                }
            )
        }

    def test_the_citing_documents_cite_tests(self) -> None:
        """An empty scan and a clean repo are the same green suite otherwise."""
        for name in CITING_DOCUMENTS:
            document = REPO_ROOT / name
            assert cited_tests(document.read_text("utf-8"), document), name

    def test_every_test_the_citing_documents_name_exists(self) -> None:
        """The suite is the single authority for every number the prose
        quotes. A sentence pointing at a test the suite does not hold quotes
        a number nothing asserts, and reads exactly like one that does."""
        documents = [REPO_ROOT / name for name in CITING_DOCUMENTS]
        findings = sweep_cited_tests(documents, REPO_ROOT, suite_index(REPO_ROOT / "tests"))
        assert not findings, "\n".join(_messages(findings))


# --- The cross-surface layer ---------------------------------------------------
# CLAUDE.md's sweep policy, executed. The template's sweeps for line anchors
# and for line numbers written in prose run here as one pattern, which has
# nothing to find, and its test keeps it that way. The figure sweeps do have
# something to find, and they assert that they found it rather than passing on
# an empty match.

FIGURE = REPO_ROOT / "docs" / "figures" / "reproduction_regime_map.png"
ESSAY_HTML = REPO_ROOT / "docs" / "gld-gdx-cointegration-lessons.html"
ESSAY_MD = REPO_ROOT / "blog" / "gld-gdx-cointegration-lessons.md"


class TestTheFigureHasThreeCopies:
    def test_the_inlined_figure_matches_the_committed_png(self) -> None:
        """Redrawing the figure and not re-inlining it is the failure here.

        The HTML is self-contained on purpose, so it carries the image rather
        than linking it. That makes the page publishable and makes the bytes a
        second copy, which is the thing a sweep exists to catch.
        """
        import base64
        import re

        html = ESSAY_HTML.read_text(encoding="utf-8")
        matches = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", html)
        assert len(matches) == 1, f"expected one inlined image, found {len(matches)}"
        assert base64.b64decode(matches[0]) == FIGURE.read_bytes()

    def test_every_figure_the_blog_embeds_exists(self) -> None:
        """A relative embed resolves from the Markdown file's own directory."""
        import re

        embeds = re.findall(r"\]\(([^)]*docs/figures/[^)]+\.png)\)", ESSAY_MD.read_text("utf-8"))
        assert embeds, "the blog post embeds no figure, so this sweep checks nothing"
        for embed in embeds:
            assert (ESSAY_MD.parent / embed).resolve().is_file(), f"missing embed: {embed}"

    def test_every_figure_any_markdown_file_embeds_exists(self) -> None:
        """The blog is not the only surface that embeds a figure.

        The replication log embeds the residual figure with a path relative to
        ``docs/``, which the blog's pattern above never matches. A sweep keyed
        on one document's path shape checks that document and nothing else.
        The pattern reads a GIF as well as a PNG, because the USD.CAD post
        embeds fourteen animated sketches, and a PNG-only pattern would skip them.
        """
        import re

        embeds = [
            (path, embed)
            for path in markdown_files(REPO_ROOT)
            for embed in re.findall(
                r"!\[[^\]]*\]\(([^)\s]*figures/[^)\s]+\.(?:png|gif))\)",
                blank_fences(path.read_text("utf-8")),
            )
        ]
        assert {path.name for path, _ in embeds} >= {
            "gld-gdx-cointegration-lessons.md",
            "replication-log.md",
            "coin-toss-expected-value-vs-growth.md",
            "price-spread-mean-reversion.md",
            "stationary-candidates-lessons.md",
            "survivorship-and-transaction-costs.md",
            "equity-seasonals-lessons.md",
            "post-earnings-drift-lessons.md",
            "factor-models-lessons.md",
            "commodity-seasonals-lessons.md",
            "buy-on-gap-lessons.md",
            "calendar-spreads-lessons.md",
            "conditional-parameter-optimization-lessons.md",
            "cross-sectional-momentum-lessons.md",
            "price-spread-ratio-lessons.md",
            "gold-miners-oil-lessons.md",
            "johansen-etf-lessons.md",
            "kalman-hedge-lessons.md",
            "vx-es-lessons.md",
            "aud-cad-rollover-lessons.md",
            "bollinger-band-lessons.md",
            "index-arbitrage-lessons.md",
            "usdcad-stationarity-lessons.md",
            "khandani-lo-reversal-lessons.md",
            "aud-cad-johansen-lessons.md",
            "roll-returns-lessons.md",
            "tu-hypothesis-tests-lessons.md",
            "crude-oil-calendar-spread-lessons.md",
            "crude-oil-reversal-momentum-lessons.md",
            "tu-momentum-lessons.md",
            "roll-momentum-lessons.md",
            "vx-calendar-spread-lessons.md",
            "capped-kelly-allocation-lessons.md",
            "capped-low-beta-lessons.md",
            "gld-gc-lessons.md",
            "xle-uso-roll-return-lessons.md",
            "vx-es-roll-return-lessons.md",
            "khandani-lo-small-caps-lessons.md",
            "levered-low-beta-lessons.md",
            "opening-gap-lessons.md",
            "pca-factor-momentum-lessons.md",
            "pead-edgar-rerun-lessons.md",
            "monte-carlo-leverage-lessons.md",
            "low-beta-holdout-lessons.md",
            "vix-filter-lessons.md",
            "usdcad-holdout-lessons.md",
        }, "a surface that embeds a figure went unread, so this checks less than it says"
        assert any(embed.endswith(".gif") for _, embed in embeds), "no GIF embed was read"
        for path, embed in embeds:
            target = (path.parent / embed).resolve()
            assert target.is_file(), f"{path.relative_to(REPO_ROOT)} embeds missing {embed}"

    def test_no_prose_surface_names_a_line_number(self) -> None:
        """A prose reference names a symbol, which survives an edit.

        This is empty today and the assertion is what keeps it empty. A line
        number in prose is invisible to every other sweep here, because it is
        not a link and resolves to nothing a checker can follow.
        """
        import re

        pattern = re.compile(r"[a-z_]+\.py[:#]L?\d")
        offenders = [
            f"{path.relative_to(REPO_ROOT)}:{n}"
            for path in markdown_files(REPO_ROOT)
            for n, line in enumerate(blank_fences(path.read_text("utf-8")).splitlines(), 1)
            if pattern.search(line)
        ]
        assert not offenders, "line references in prose: " + ", ".join(offenders)


def _unlinked_references(document: str) -> list[int]:
    """The line of every issue or pull request number left as plain text.

    CLAUDE.md's writing rules ask for every such number in a Markdown file to
    be a link, because GitHub renders a bare `#NN` in a repository file as
    plain text. Code spans, fences, HTML comments and quotations are exempt,
    since a link inside code breaks it and a quotation stays as written. A
    quotation is a straight or curly double-quoted span on one line. A
    blockquote is not exempt, because nothing marks one as a quotation rather
    than a note or a GitHub alert.

    A reference written out in words is held too, and so is every number in a
    run of them. "issues [4](...), 43 and 47" leaves two numbers bare, which is
    the half-linked list the rule names as failing. A run may wrap onto the
    next line at any point but never across a blank one. "issues 3-5" is a
    range of two numbers, while a number opening a date such as 2026-09-18 is
    not an issue at all.

    Everything blanked keeps its newlines, so the line a finding reports is the
    line the reference is on. The first version of this check blanked a
    wrapped link's newline away and reported every later finding one line
    early.
    """
    import re

    def blank(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    text = blank_code(document)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.DOTALL)
    text = re.sub(r'"[^"\n]*"|\u201c[^\u201d\n]*\u201d', blank, text)

    word = r"(?:issues?|PRs?|pull requests?)"
    gap = r"[ \t]*(?:\n[ \t]*)?"
    space = r"(?:[ \t]+(?:\n[ \t]*)?|[ \t]*\n[ \t]*)"
    target = r"(?:\([^)\n]*\)|\[[^\]\n]*\])"
    linked_number = rf"\[\d+\]{target}"
    number = rf"(?:{linked_number}|\d+(?!\d|-\d\d-\d\d))"
    join = (
        rf"(?:[ \t]*,{gap}(?:(?:and|or){space})?"
        rf"|{space}(?:and|or|through|to){space}|[ \t]*[-\u2013][ \t]*)"
    )
    link = re.compile(rf"\[(?:[^\]\n]|\n(?![ \t]*\n))*\]{target}")
    run = re.compile(
        rf"(?:\[{word}{gap}\d+\]{target}|\b{word}{gap}{number})(?:{join}{number})*",
        re.IGNORECASE,
    )
    bare_hash = re.compile(r"(?<![\w/&])(?:PR[ \t]?)?#\d+\b|\b(?:PR|issue)#\d+\b", re.IGNORECASE)

    spans = [m.span() for m in link.finditer(text)]

    def linked(pos: int) -> bool:
        return any(start <= pos < end for start, end in spans)

    hits = [m.start() for m in bare_hash.finditer(text) if not linked(m.start())]
    for m in run.finditer(text):
        for token in re.finditer(rf"{linked_number}|(\d+)", m.group(0)):
            pos = m.start() + token.start(1)
            if token.group(1) and not linked(pos):
                hits.append(pos)
    return sorted(text.count("\n", 0, pos) + 1 for pos in hits)


class TestIssueReferencesAreLinked:
    def test_a_bare_number_is_flagged(self) -> None:
        assert _unlinked_references("Closed by #12 last week.\n") == [1]

    def test_a_bare_pull_request_is_flagged(self) -> None:
        assert _unlinked_references("See PR #34.\n") == [1]

    def test_a_pull_request_glued_to_its_number_is_flagged(self) -> None:
        assert _unlinked_references("See PR#34 and issue#12.\n") == [1, 1]

    def test_a_number_in_words_is_flagged(self) -> None:
        assert _unlinked_references("This belongs to issue 10.\n") == [1]

    def test_a_number_wrapped_onto_the_next_line_is_flagged(self) -> None:
        assert _unlinked_references("the page put it ahead of issue\n41 in one place\n") == [2]

    def test_every_number_in_a_run_is_flagged(self) -> None:
        assert _unlinked_references("Pull requests 91 and 92 opened.\n") == [1, 1]

    def test_a_number_after_a_linked_one_in_a_run_is_flagged(self) -> None:
        assert _unlinked_references("issues [4](https://x/4), 43 and 47\n") == [1, 1]

    def test_a_range_after_a_linked_phrase_is_flagged(self) -> None:
        assert _unlinked_references("[issues 14](https://x/14) through 18\n") == [1]

    def test_a_fully_linked_run_is_left_alone(self) -> None:
        document = "issues [4](https://x/4), [43](https://x/43) and [47](https://x/47)\n"
        assert _unlinked_references(document) == []

    def test_a_linked_number_is_left_alone(self) -> None:
        document = (
            "[#12](https://github.com/o/r/issues/12) and "
            "[issue\n52](https://github.com/o/r/issues/52)\n"
        )
        assert _unlinked_references(document) == []

    def test_a_reference_style_link_is_left_alone(self) -> None:
        assert _unlinked_references("See [issue 4][i4].\n\n[i4]: https://x/4\n") == []

    def test_a_finding_after_a_wrapped_link_names_its_own_line(self) -> None:
        assert _unlinked_references("[issue\n52](https://x/52)\nsee issue 4\n") == [3]

    def test_an_unclosed_bracket_does_not_hide_what_follows(self) -> None:
        assert _unlinked_references("a [draft note\n\nsee issue 4 here\n\n[x](y)\n") == [3]

    def test_a_run_wrapped_after_its_first_number_is_still_read(self) -> None:
        assert _unlinked_references("issues [4](https://x/4), 43\nand 47\n") == [1, 2]

    def test_a_range_wrapped_before_its_end_is_still_read(self) -> None:
        assert _unlinked_references("[issues 14](https://x/14) through\n18\n") == [2]

    def test_a_hyphenated_range_flags_both_ends(self) -> None:
        assert _unlinked_references("issues 3-5\n") == [1, 1]

    def test_a_run_joined_by_or_flags_each_number(self) -> None:
        assert _unlinked_references("issues 3 or 4\n") == [1, 1]

    def test_a_comma_then_or_flags_each_number(self) -> None:
        assert _unlinked_references("issues 3, or 4\n") == [1, 1]

    def test_a_comma_list_with_a_final_and_flags_each_number(self) -> None:
        assert _unlinked_references("issues 3, 4, and 5\n") == [1, 1, 1]

    def test_a_finding_after_a_multiline_comment_names_its_own_line(self) -> None:
        assert _unlinked_references("<!-- a\nb -->\nissue 4\n") == [3]

    def test_a_link_with_a_title_is_left_alone(self) -> None:
        assert _unlinked_references('[issue 4](https://x/4 "the title")\n') == []

    def test_a_number_right_after_a_link_is_flagged(self) -> None:
        assert _unlinked_references("[x](https://x)#4\n") == [1]

    def test_findings_come_back_in_line_order(self) -> None:
        assert _unlinked_references("issue 4\nsee #5\n") == [1, 2]

    def test_a_word_ending_in_issue_is_not_a_reference(self) -> None:
        assert _unlinked_references("tissue 4 and https://x/#12\n") == []

    def test_a_run_does_not_bridge_a_blank_line(self) -> None:
        assert _unlinked_references("## Open issues\n\n1. First\n") == []

    def test_a_date_is_not_an_issue(self) -> None:
        assert _unlinked_references("the issue 2026-09-18 raised\n") == []

    def test_a_code_span_and_a_fence_are_left_alone(self) -> None:
        assert _unlinked_references("Write `Part of #NN` here.\n\n```\nCloses #7\n```\n") == []

    def test_a_quotation_is_left_alone(self) -> None:
        assert _unlinked_references('One card read "#27 is planned too" once.\n') == []

    def test_a_curly_quotation_is_left_alone(self) -> None:
        assert _unlinked_references("He wrote \u201csee issue 12\u201d once.\n") == []

    def test_a_blockquote_is_not_a_quotation(self) -> None:
        assert _unlinked_references("> **Note:** issue 4 is open.\n") == [1]

    def test_an_html_comment_is_left_alone(self) -> None:
        assert _unlinked_references("<!-- see issue 4 -->\n") == []

    def test_an_anchor_and_an_html_entity_are_left_alone(self) -> None:
        assert _unlinked_references("Jump to x#2 or use &#38; here.\n") == []

    def test_every_markdown_file_links_its_issue_references(self) -> None:
        offenders = [
            f"{path.relative_to(REPO_ROOT)}:{n}"
            for path in markdown_files(REPO_ROOT)
            for n in _unlinked_references(path.read_text("utf-8"))
        ]
        assert not offenders, "unlinked issue or pull request numbers: " + ", ".join(offenders)


_UNITS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen"
    " fourteen fifteen sixteen seventeen eighteen nineteen"
).split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_WORD = r"[A-Za-z][a-z]+(?:-[a-z]+)?"
_COUNT_LEAD = re.compile(r"^([A-Z][a-z]+(?:-[a-z]+)?) things?\b")
_NUMBERED_ITEM = re.compile(r"^\d+\.[ \t]")
_CLOSING_NOTE = "Nothing checks this entry"
_COUNTED_HEADINGS = frozenset({"What the entry concludes", "What this entry cannot say"})


def _number(word: str) -> int | None:
    """The value of a number word up to ninety-nine, or None for any other word."""
    word = word.lower()
    if word in _UNITS:
        return _UNITS.index(word)
    tens, _, unit = word.partition("-")
    if tens not in _TENS or (unit and unit not in _UNITS[1:10]):
        return None
    return 20 + 10 * _TENS.index(tens) + (_UNITS.index(unit) if unit else 0)


def _counted_items(body: str) -> tuple[int, int] | None:
    """The count a section's lead sentence states, and the items it lists.

    The replication log opens "What the entry concludes" and "What this entry
    cannot say" with a sentence such as "Four things." and then lists them. A
    section whose first paragraph opens on no such count is not read, and
    returns None.

    The first paragraph after the lead that opens on an item marker decides
    how items are written. A numbered item at the margin starts a numbered
    list, and only margin-level numbers count, so a list nested under one item
    is not counted. The list runs until a paragraph opens at the margin
    without a number, which is where the closing "Nothing checks this entry"
    note sits. A line that wraps back to the margin inside an item does not
    end it, since no blank line comes before it.

    Otherwise each paragraph that opens in bold at the margin is one item, and
    a numbered list between them is part of the item above it. The count stops
    at the closing note, so nothing written after it reads as an item.
    """
    parts = re.split(r"\n[ \t]*\n", body.strip("\n"), maxsplit=1)
    lead = _COUNT_LEAD.match(parts[0].strip())
    stated = _number(lead.group(1)) if lead else None
    if not stated:
        return None
    lines = parts[1].split("\n") if len(parts) > 1 else []
    starts = [
        i for i, line in enumerate(lines) if line.strip() and (i == 0 or not lines[i - 1].strip())
    ]
    first = next(
        (i for i in starts if lines[i].startswith("**") or _NUMBERED_ITEM.match(lines[i])), None
    )
    if first is None:
        return stated, 0
    listed = 0
    if lines[first].startswith("**"):
        for i in starts:
            if lines[i].startswith(_CLOSING_NOTE):
                break
            listed += lines[i].startswith("**")
        return stated, listed
    opens = set(starts)
    for i in range(first, len(lines)):
        if _NUMBERED_ITEM.match(lines[i]):
            listed += 1
        elif i in opens and not lines[i][0].isspace():
            break
    return stated, listed


def _count_disagreements(document: str) -> list[str]:
    """Every replication log section whose stated count misses its list."""
    found = []
    for section in entry_sections(document):
        counted = _counted_items(section.body)
        if counted is not None and counted[0] != counted[1]:
            word = _COUNT_LEAD.match(section.body.strip()).group(1).lower()
            found.append(
                f"line {section.first_line}, Entry {section.entry}, "
                f"{section.heading.text}: says {word}, lists {counted[1]}"
            )
    return found


_ROW_LEAD = re.compile(rf"^({_WORD})(?: computed)? rows?\b(?!\s+(?:is|are)\b)", re.MULTILINE)
_ROW_SPLIT = re.compile(
    rf"\b({_WORD})\s+rows?\s+(?:is|are)\s+(?:a\s+)?(?:replications?|claims?)"
    rf"\s+and\s+({_WORD})\s+(?:is|are)\s+not\b"
)
_ENTRY_INTRO = re.compile(r"(?ms)^## Entry (\d+)\b.*?(?=^##|\Z)")


def _row_split_disagreements(document: str) -> list[str]:
    """Every entry whose split of its rows does not add up to its row count.

    An entry's opening, the text between its `## Entry N` heading and its
    first subheading, states how many rows it has, as in "Nine rows, all
    derivable from". Several entries then split those rows in a sentence such
    as "One row is a replication and eight are not". Adding a row means
    editing both, and Entry 6 once gained a ninth row while its split still
    said seven.
    """
    found = []
    text = blank_fences(document)
    for intro in _ENTRY_INTRO.finditer(text):
        counts = (_number(m.group(1)) for m in _ROW_LEAD.finditer(intro.group(0)))
        rows = next((n for n in counts if n), None)
        for split in _ROW_SPLIT.finditer(intro.group(0)):
            parts = _number(split.group(1)), _number(split.group(2))
            if None in parts or sum(parts) == rows:
                continue
            line = text.count("\n", 0, intro.start() + split.start()) + 1
            found.append(
                f"line {line}, Entry {intro.group(1)}: {parts[0]} and {parts[1]} rows "
                f"make {sum(parts)}, and the entry opens on {rows}"
            )
    return found


def _entry(body: str, heading: str = "What this entry cannot say") -> str:
    return f"## Entry 7: a title\n\n### {heading}\n\n{body}"


NOTE = "Nothing checks this entry against the suite, for the reason Entry 1 states.\n"


class TestEntrySections:
    def test_a_section_runs_to_the_next_subheading(self) -> None:
        sections = entry_sections("## Entry 3: x\n\n### A\n\nbody a\n\n### B\n\nbody b\n")
        assert [(s.entry, s.heading.text, s.first_line) for s in sections] == [
            (3, "A", 3),
            (3, "B", 7),
        ]
        assert "body b" not in sections[0].body

    def test_a_section_outside_an_entry_belongs_to_none(self) -> None:
        sections = entry_sections("## How to read an entry\n\n### A\n\n## Entry 2: y\n\n### B\n")
        assert [(s.entry, s.heading.text) for s in sections] == [(2, "B")]

    def test_a_hash_line_inside_a_fence_does_not_end_a_section(self) -> None:
        sections = entry_sections("## Entry 1: x\n\n### A\n\n```\n### not a heading\n```\n\ntail\n")
        assert len(sections) == 1 and "tail" in sections[0].body

    def test_a_deeper_heading_stays_inside_its_section(self) -> None:
        sections = entry_sections("## Entry 1: x\n\n### A\n\n#### Deeper\n\ntail\n")
        assert len(sections) == 1 and "tail" in sections[0].body

    def test_a_level_one_heading_ends_the_entry(self) -> None:
        sections = entry_sections("## Entry 1: x\n\n### A\n\n# Appendix\n\n### B\n")
        assert [(s.entry, s.heading.text) for s in sections] == [(1, "A")]

    def test_a_level_two_heading_that_is_no_entry_ends_the_entry(self) -> None:
        sections = entry_sections("## Entry 1: x\n\n### A\n\n## Appendix\n\n### B\n")
        assert [(s.entry, s.heading.text) for s in sections] == [(1, "A")]

    def test_a_heading_naming_an_entry_later_on_is_no_entry(self) -> None:
        assert entry_sections("## Notes on Entry 3\n\n### A\n") == []

    def test_a_repeated_subheading_carries_githubs_suffix(self) -> None:
        sections = entry_sections("## Entry 1: x\n\n### A\n\n## Entry 2: y\n\n### A\n")
        assert [s.heading.slug for s in sections] == ["a", "a-1"]


class TestCountedListsMatchTheirCounts:
    def test_a_bold_list_matching_its_count_passes(self) -> None:
        assert _count_disagreements(_entry("Two things.\n\n**One.** a\n\n**Two.** b\n")) == []

    def test_a_bold_list_one_short_is_flagged(self) -> None:
        document = _entry("Four things.\n\n**One.** a\n\n**Two.** b\n\n**Three.** c\n\n" + NOTE)
        assert _count_disagreements(document) == [
            "line 3, Entry 7, What this entry cannot say: says four, lists 3"
        ]

    def test_a_bold_list_one_over_is_flagged(self) -> None:
        document = _entry("Two things.\n\n**A.** a\n\n**B.** b\n\n**C.** c\n")
        assert _count_disagreements(document) == [
            "line 3, Entry 7, What this entry cannot say: says two, lists 3"
        ]

    def test_an_indented_bold_paragraph_is_not_an_item(self) -> None:
        body = "Two things.\n\n**A.** a\n\n   **x** inside A\n\n**B.** b\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_ten_item_numbered_list_is_counted(self) -> None:
        body = "Ten things.\n\n" + "".join(f"{i}. x\n" for i in range(1, 11))
        assert _count_disagreements(_entry(body)) == []

    def test_a_singular_count_is_read(self) -> None:
        assert _counted_items(entry_sections(_entry("One thing.\n\n**A.** a\n"))[0].body) == (1, 1)

    def test_a_zero_count_is_not_read(self) -> None:
        assert _counted_items(entry_sections(_entry("Zero things.\n\n**A.** a\n"))[0].body) is None

    def test_a_count_in_lower_case_or_mid_sentence_is_not_read(self) -> None:
        for lead in ("four things.", "The run says four things."):
            body = entry_sections(_entry(f"{lead}\n\n**A.** a\n"))[0].body
            assert _counted_items(body) is None

    def test_number_words_read_to_ninety_nine(self) -> None:
        words = ("twenty", "twenty-nine", "ninety-nine", "twenty-zero", "Thirty-eight")
        assert [_number(w) for w in words] == [20, 29, 99, None, 38]

    def test_the_closing_note_is_not_an_item(self) -> None:
        document = _entry("Two things.\n\n**One.** a\n\n**Two.** b\n\n" + NOTE)
        assert _count_disagreements(document) == []

    def test_a_count_over_items_written_as_prose_is_flagged(self) -> None:
        document = _entry("Two things.\n\nThe first is a. The same applies to b.\n\n" + NOTE)
        assert _count_disagreements(document) == [
            "line 3, Entry 7, What this entry cannot say: says two, lists 0"
        ]

    def test_a_numbered_list_is_counted(self) -> None:
        document = _entry("Three things.\n\n1. **A.** a\n2. **B.** b\n", "What the entry concludes")
        assert _counted_items(entry_sections(document)[0].body) == (3, 2)

    def test_a_list_nested_under_an_item_is_not_counted(self) -> None:
        body = "Two things.\n\n1. **A.** a\n   1. sub\n   2. sub\n\n   more of A\n2. **B.** b\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_loose_list_is_counted_across_its_blank_lines(self) -> None:
        body = "Two things.\n\n1. **A.** a\n\n   more of A\n\n2. **B.** b\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_numbered_list_ends_at_a_paragraph_back_at_the_margin(self) -> None:
        body = "Two things.\n\n1. **A.** a\n2. **B.** b\n\nA later note.\n\n1. not an item\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_numbered_list_inside_a_bold_item_is_part_of_that_item(self) -> None:
        body = "Two things.\n\n**A.** a, in three parts.\n\n1. **x**\n2. **y**\n3. **z**\n\n"
        body += "**B.** b\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_section_with_no_count_is_not_read(self) -> None:
        document = _entry("The run says this.\n\n**One.** a\n\n**Two.** b\n")
        assert _counted_items(entry_sections(document)[0].body) is None

    def test_a_wrapped_line_back_at_the_margin_stays_in_its_item(self) -> None:
        body = "Two things.\n\n1. **A.** a long item that\nwraps at the margin.\n2. **B.** b\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_numbered_line_inside_a_paragraph_does_not_start_the_list(self) -> None:
        body = "Two things.\n\nA note that wraps onto\n2008. a year.\n\n1. **A.** a\n2. **B.** b\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_bold_paragraph_after_the_closing_note_is_not_an_item(self) -> None:
        body = "Two things.\n\n**A.** a\n\n**B.** b\n\n" + NOTE + "\n**An aside.** c\n"
        assert _count_disagreements(_entry(body)) == []

    def test_a_count_past_twelve_is_read(self) -> None:
        body = "Thirteen things.\n\n**A.** a\n\n**B.** b\n"
        assert _count_disagreements(_entry(body)) == [
            "line 3, Entry 7, What this entry cannot say: says thirteen, lists 2"
        ]

    def test_a_word_that_is_not_a_number_is_not_a_count(self) -> None:
        body = "Several things.\n\n**A.** a\n"
        assert _counted_items(entry_sections(_entry(body))[0].body) is None

    def test_the_counted_headings_are_the_two_the_log_counts_under(self) -> None:
        document = (REPO_ROOT / "docs" / "replication-log.md").read_text("utf-8")
        counted = {s.heading.text for s in entry_sections(document) if _counted_items(s.body)}
        assert (
            counted
            == _COUNTED_HEADINGS
            == {
                "What the entry concludes",
                "What this entry cannot say",
            }
        )

    def test_every_counted_section_in_the_log_opens_on_a_count(self) -> None:
        document = (REPO_ROOT / "docs" / "replication-log.md").read_text("utf-8")
        unread = [
            f"line {s.first_line}, Entry {s.entry}, {s.heading.text}"
            for s in entry_sections(document)
            if s.heading.text in _COUNTED_HEADINGS and _counted_items(s.body) is None
        ]
        assert len(entry_sections(document)) > 0
        assert unread == []

    def test_every_count_in_the_replication_log_matches_its_list(self) -> None:
        document = (REPO_ROOT / "docs" / "replication-log.md").read_text("utf-8")
        assert _count_disagreements(document) == []


def _intro(rows: str, split: str) -> str:
    return f"## Entry 2: x\n\n{rows}\n\n{split}\n"


class TestRowSplitsAddUpToTheRowCount:
    def test_a_split_that_adds_up_passes(self) -> None:
        document = _intro(
            "Nine rows, all derivable.", "One row is a replication and eight are not."
        )
        assert _row_split_disagreements(document) == []

    def test_a_split_one_short_is_flagged(self) -> None:
        document = _intro(
            "Nine rows, all derivable.", "One row is a replication and\nseven are not."
        )
        assert _row_split_disagreements(document) == [
            "line 5, Entry 2: 1 and 7 rows make 8, and the entry opens on 9"
        ]

    def test_a_split_of_claims_reads_the_same(self) -> None:
        document = _intro(
            "Twelve rows, and all.", "Two rows are claims and ten are not replications."
        )
        assert _row_split_disagreements(document) == []

    def test_a_computed_row_count_and_a_hyphenated_number_are_read(self) -> None:
        document = (
            "## Entry 2: x\n\nTwenty-one computed rows.\n\n"
            "Three rows are replications and eighteen are not.\n"
        )
        assert _row_split_disagreements(document) == []

    def test_a_split_below_the_first_subheading_is_not_read(self) -> None:
        document = (
            "## Entry 2: x\n\nNine rows.\n\n### Detail\n\n"
            "Two rows are replications and two are not.\n"
        )
        assert _row_split_disagreements(document) == []

    def test_a_single_row_is_read(self) -> None:
        document = _intro("One row, derivable.", "One row is a replication and zero are not.")
        assert _row_split_disagreements(document) == []

    def test_a_row_lead_that_is_not_a_number_is_skipped(self) -> None:
        rows = "Several rows are dropped.\n\nNine rows, all derivable."
        document = _intro(rows, "One row is a replication and eight are not.")
        assert _row_split_disagreements(document) == []

    def test_a_split_does_not_count_as_its_own_row_count(self) -> None:
        document = "## Entry 2: x\n\nTwo rows are claims and seven are not.\n"
        assert _row_split_disagreements(document) == [
            "line 3, Entry 2: 2 and 7 rows make 9, and the entry opens on None"
        ]

    def test_a_split_that_is_not_numbers_is_skipped(self) -> None:
        document = _intro("Nine rows.", "Some rows are replications and others are not.")
        assert _row_split_disagreements(document) == []

    def test_a_split_in_a_later_entry_names_its_own_line(self) -> None:
        later = _intro("Nine rows.", "One row is a replication and seven are not.")
        assert _row_split_disagreements("## Entry 1: a\n\nNine rows.\n\n" + later) == [
            "line 9, Entry 2: 1 and 7 rows make 8, and the entry opens on 9"
        ]

    def test_a_split_inside_a_fence_is_not_read(self) -> None:
        split = "```\nOne row is a replication and seven are not.\n```"
        assert _row_split_disagreements(_intro("Nine rows.", split)) == []

    def test_a_split_outside_an_entry_is_not_read(self) -> None:
        document = "## Appendix 3\n\nNine rows.\n\nOne row is a replication and seven are not.\n"
        assert _row_split_disagreements(document) == []

    def test_the_log_has_row_splits_to_read(self) -> None:
        document = blank_fences((REPO_ROOT / "docs" / "replication-log.md").read_text("utf-8"))
        assert len(_ROW_SPLIT.findall(document)) >= 9

    def test_every_row_split_in_the_replication_log_adds_up(self) -> None:
        document = (REPO_ROOT / "docs" / "replication-log.md").read_text("utf-8")
        assert _row_split_disagreements(document) == []


def test_a_table_with_no_title_is_flagged() -> None:
    text = "Some prose.\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n"
    findings = untitled_tables(text, Path("x.md"))
    assert [finding.line_number for finding in findings] == [3]


def test_a_table_under_a_title_is_left_alone() -> None:
    text = "**Table:** What A holds\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n"
    assert untitled_tables(text, Path("x.md")) == []


def test_a_table_inside_a_fence_is_left_alone() -> None:
    text = "```text\n| A | B |\n| --- | --- |\n```\n"
    assert untitled_tables(text, Path("x.md")) == []


def test_every_table_in_the_repo_has_a_title() -> None:
    fixtures = ("tests", "fixtures", "substack")
    findings = [
        finding
        for path in markdown_files(REPO_ROOT)
        if path.relative_to(REPO_ROOT).parts[:3] != fixtures
        for finding in untitled_tables(path.read_text(encoding="utf-8"), path)
    ]
    assert findings == [], "\n".join(str(finding) for finding in findings)


@pytest.mark.parametrize(
    ("text", "lines"),
    [
        ("**Table:** One\n\n| A |\n| --- |\n\n| B |\n| --- |\n", [6]),
        ("**Table:** One\n\nProse.\n\n| A |\n| --- |\n", [5]),
        ("**Table:** One\n| A |\n| --- |\n", []),
        ("**Table:**\n\n| A |\n| --- |\n", [3]),
        ("See **Table:** One\n\n| A |\n| --- |\n", [3]),
        ("Prose.\n\n| A | B |\n| :--- | ---: |\n", [3]),
    ],
    ids=["two-under-one", "prose-between", "touching", "empty", "prefixed", "aligned"],
)
def test_a_title_covers_only_the_table_right_below_it(text: str, lines: list[int]) -> None:
    assert [f.line_number for f in untitled_tables(text, Path("x.md"))] == lines
