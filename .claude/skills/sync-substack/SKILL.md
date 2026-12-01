---
name: sync-substack
description: Create a Substack draft from a blog/*.md post, or bring an existing draft or published post back in line with its Markdown. Use when asked to create or publish a post on Substack, to push a post's Markdown edits to its draft, to pull the owner's Substack editor edits back into the Markdown, or to check that a draft and its Markdown still say the same thing.
---

# Sync a blog post with Substack

Each post in `blog/` exists twice. The Markdown is the copy the repository
reviews and tests, and the Substack draft is the copy readers see. The owner
also edits drafts directly in Substack's editor. So the two copies drift unless
every change lands in both, in both directions, and a write to Substack never
destroys an edit the owner made there.

The work runs inside the owner's signed-in Substack page, because the API it
calls needs that page's session. That is why the converter exists twice beside
this file.

1. `md2substack.py` converts a post locally and prints the hashes a write is
   checked against.
2. `md2substack.js` is the same converter for the page. The page fetches the
   Markdown from GitHub at a pinned commit, converts it, and refuses to write
   unless the result hashes to the local conversion.

`tests/test_substack_converter.py` pins the converter's output on the fixtures
under `tests/fixtures/substack/`, converts every committed post, and checks
that the two files agree. The Python
file's docstring lists what each Markdown shape becomes.

A third file, `substack_sync.js`, syncs an existing draft from the page in one
call. `tests/test_substack_sync.py` runs it against a fake server and pins
each refusal and each way a write can fail.

## Sync first, and test behind it (owner directive, 2026-10-25)

The owner judges an edit by reading the post's draft on Substack. So the time
from an edit to a synced draft is the feedback loop, and nothing that can run
after the sync waits in front of it. The owner asked on 2026-10-25 to put the
Substack update ahead of everything else and to shorten that loop.

An edit to an unpublished post goes in this order.

1. **Commit and push it.** This step cannot move after the sync, because the
   page reads the Markdown and the figures from GitHub at a pushed commit and
   records that commit as the draft's baseline. Pushing takes about 5
   seconds.
2. **Sync the draft.** Every check this file names before a write still runs,
   the comparison with the live draft first among them.
3. **Reply to the owner.**
4. **Watch CI in the background.** CI runs `ruff` and the suite on the
   pull request, so neither runs on the laptop, except the tests that read
   the owner's archive, which skip in CI because it has none. Run locally
   only the tests the edit added or changed, and the archive-reading tests
   of a post whose numbers or figures the edit touched. Report only a failure. A failure
   means read the failed job's log, fix the cause, push and sync again, and
   say so.

This holds for every edit, including one that changes a pinned number, a
figure or a test, which before this ruling ran the full suite first. A
published or scheduled post is outside it, because every write to one waits
for the owner, as `## Update a published post` says.

The price is that a draft can carry a mistake a test would have caught, for
the minutes until the tests finish. The draft is unpublished, so only the
owner sees it, and the next sync replaces it.

## This file and the owner's notes

The owner keeps private notes outside this repository with a record per post.
Each record holds the draft's id, the commit it was last synced to, the hashes
it read back with, and any choice the owner made for that post, such as
leaving its subtitle blank. Those records stay private, because this repository
is public.

This file is the authority for procedure. When it and the notes disagree on how
to do something, this file wins and the notes get corrected. When they
disagree on a fact about one post, the notes win, since this file holds none.

Nothing account-specific goes into this repository. That covers draft ids,
byline ids, cookies, tokens, session ids and the URLs of uploaded images.

## Before any write

1. **Know which writes need the owner.** Creating an unpublished draft and
   syncing one need no ask, by the owner's standing approval of 2026-10-10,
   which `CLAUDE.md`'s `## Write-ups and their Substack drafts` records.
   Publishing, scheduling and sending stay the owner's call, and so does any
   write to a post that is already published, as the last section explains.
   A draft the owner has scheduled counts as published, because a write to it
   changes what goes out.
   The standing approval covers the write and not the comparison before it.
   Every sync still compares the live draft with its recorded baseline first,
   and an edit the owner made in the editor goes into the Markdown rather
   than being overwritten.
2. **Look for an existing draft.** Read the owner's notes, then list the
   drafts. Sessions have twice been sent to create a draft that already
   existed, and only this lookup stopped a duplicate.
   `GET /api/v1/post_management/drafts?offset=0&limit=50&order_by=draft_updated_at&order_direction=desc`
   lists unpublished drafts. `GET /api/v1/drafts` looks like the same list but
   returned only published posts, so it misses every draft. Check
   `/api/v1/post_management/scheduled?offset=0&limit=50&order_by=trigger_at&order_direction=asc`
   and `/api/v1/post_management/published` too. The published list refused a
   request with no `order_by`, and `order_by=post_date&order_direction=desc`
   worked. The scheduled list needs `order_by=trigger_at&order_direction=asc`
   and refuses `order_by=post_date`.
3. **Pin the commit.** The page reads the Markdown and the figures from
   `raw.githubusercontent.com` at a commit, so that commit must be pushed. Run
   `git log` on the post right before writing, not only at the start, because
   a pull request that merges meanwhile changes what the draft should hold.

## Check the post before converting it

1. **The subtitle fits in 255 characters.** Substack refuses a longer
   `draft_subtitle` with "Subtitle is too long", and 255 passed where 256
   failed. `--summary` prints `subtitle_length`, counted in UTF-16 units as
   the page's `subtitle.length` counts it, so an emoji counts as two. A
   longer subtitle is the
   owner's call. The choices so far have been to shorten the Markdown, or to
   create the draft with a blank subtitle and keep the Markdown as approved.
   Never cut it on Substack alone, since that makes the two copies differ.
2. **The subtitle holds no Markdown beyond escapes.** The converter drops the
   backslash from `\$` and `\~` in the subtitle through the same function the
   body uses. Anything else there, such as a link or emphasis inside the
   line, reaches Substack as typed. Remove it from the value sent, and say so
   in the report.
3. **Every equation renders as Substack draws it.** Substack renders LaTeX with
   MathJax 3, recognisable by its `mjx-` elements, with the TeX packages `base`,
   `ams`, `newcommand`, `noundefined`, `require`, `autoload` and
   `configmacros`. It has no `textmacros`, so inside `\text{}` and `\texttt{}`
   every character prints as typed. A `\%` there prints its backslash, so write
   `8.7\%` in math mode rather than inside `\text{}`. A `\_` there prints its
   backslash too, so write `\texttt{VX}\_\texttt{ES.m}` rather than
   `\texttt{VX\_ES.m}`. Fix the Markdown first, then the draft. The converter
   writes a pipe table's cells by the same rule, with every special character
   outside `\text{}`, and its docstring states the rule.
   `test_no_committed_post_escapes_a_character_inside_text` fails when a
   committed post's math fence holds a text command, such as `\text{}` or
   `\mbox{}`, with any backslash in it other than `\$`, `\{` or `\}`.
4. **Every equation and table fits a phone's width (owner directive,
   2026-10-20).** Substack draws a display equation wider than the text
   column with a sideways scroll bar, so on a phone its ends look cut off.
   At a 375-pixel viewport the column is
   343 pixels wide, so keep every math block at or under 320 pixels, which
   also fits a 360-pixel phone. Measure rather than guess, as the section
   below says. Three fixes have worked, and none changes a figure.
   1. Break an equation whose parts sit side by side, joined by `\qquad` or
      `\quad\Rightarrow\quad`, onto separate lines with `aligned` or
      `gathered`.
   2. Turn a table with long row labels and several number columns on its
      side, so the long labels become short column heads, and say so in any
      sentence that names a row or a column.
   3. Start a table's array with `\small`, about 15 percent narrower.

   Write this way from the first draft of a post rather than fixing it at
   sync time. On 2026-10-20 the owner read the equity seasonals draft on a
   phone and found five equations and three tables clipped.
5. **The post names no issue or pull request.** The owner's rule for blog
   posts is to say what an issue held rather than cite it.
6. **The post uses only shapes the converter handles.** The Python file's
   docstring lists them. A pipe table becomes a LaTeX `array` in a math
   block, by the owner's ruling of 2026-10-10, and its cells lose their links
   and inline formatting. A cell reads only the inline Markdown the body
   reads, which is code spans, `**`, `*`, links, images and backslash
   escapes. Everything else in a cell shows as typed, such as `_em_`,
   `__strong__`, `~~strike~~`, `<br>`, an HTML entity, an autolink or
   `$math$`, and that is part of the price the owner accepted. Read the
   converted table before sending it, since a cell that relied on a link
   loses it. A shape the docstring does not list,
   such as a block quote, a horizontal rule, or a fence or second paragraph
   indented under a list item, comes out as a paragraph of literal Markdown.
   A new shape needs the converter to learn it first, in both languages and
   with the fixtures extended. The test suite fails when a committed post
   leaves a paragraph opening `|`, `#`, `![` or a space.

To check an equation the way Substack draws it, open any published post page,
where `window.MathJax` exists, and run `MathJax.tex2mml(expr, {display: true})`.
Look for `merror` and for a backslash inside `mtext`. A KaTeX check does not
catch either failure, because KaTeX supports `\%` inside `\text{}` and MathJax
without `textmacros` does not.

To measure a block's width, use the same page in the built-in browser with
its viewport set to 375 by 812. Render the block with
`MathJax.tex2chtml(expr, {display: true})`, set the result's font size to
101.8 percent as Substack's own blocks do, place it inside a clone of a
`[data-component-name="Latex"]` element in the post body, and read the width
of its `mjx-math` element. Measure every math block in the post at the
pushed commit, since a table converted from pipes counts too.

## Work from the drafts list page

Run every script from the drafts list page, never from the editor. The editor
autosaves, and an editor tab open on an older version has saved it back over
five later writes made through the API. If the owner has an editor tab open on
the post, ask them to leave it before writing and to reload it afterwards.

Three limits of the browser decide how the scripts are built.

1. **The output filter.** The Claude in Chrome extension blocks raw draft text
   in its output and hides strings that look like hashes. So compare inside
   the page and return booleans and counts, such as `{convOk: true, blocks: 70}`.
   `SYNC.syncTo` also returns a 12-digit hash prefix after a write, and
   `### Sync in one call` says what to record when the filter hides it.
2. **No local server.** An https page cannot fetch from `http://127.0.0.1`, and
   a POST to a local receiver hung on Chrome's local-network prompt and froze
   the tab. So the page reads from `raw.githubusercontent.com` instead.
3. **No large inline payloads.** Typing a converted tree of 30 to 40 KB into a
   script went wrong. Converting in the page with `md2substack.js` is the
   route that worked. Sending the tree gzipped and base64-encoded, unpacked in
   the page with `DecompressionStream` and checked by hash, also worked.

When the extension cannot script the page, stop and tell the owner. Do not
route around the extension to reach the signed-in page another way.

## Restore the page's functions

A page keeps what a script defined only until its tab closes, and a closed
browser pane closes the tab. Pasting the functions back in cost about 10 KB of
script each time, twice on 2026-10-20. So the page fetches both files from
`raw.githubusercontent.com` instead, checks each one's sha256 and evaluates it.

1. **Pick a pushed commit that holds both files**, such as the head of
   `main`, and hash them there.

   ```bash
   for f in md2substack.js substack_sync.js; do git show <commit>:.claude/skills/sync-substack/$f | shasum -a 256; done
   ```

2. **Send the restore.** A hash may be cut to its first 8 or more digits. A
   file that does not hash as given is never evaluated, and the call names it.

```javascript
await (async () => {
  const COMMIT = "<full commit sha>";
  const WANT = { "md2substack.js": "<sha256>", "substack_sync.js": "<sha256>" };
  const sha = async (s) => Array.from(new Uint8Array(await crypto.subtle.digest(
    "SHA-256", new TextEncoder().encode(s)))).map((b) => b.toString(16).padStart(2, "0")).join("");
  for (const [name, want] of Object.entries(WANT)) {
    const r = await fetch(
      `https://raw.githubusercontent.com/l3a0/quantitative-trading/${COMMIT}/.claude/skills/sync-substack/${name}`);
    const src = r.ok ? await r.text() : "";
    if (!/^[0-9a-f]{8,64}$/.test(want) || !(await sha(src)).startsWith(want)) return { refused: name };
    try { (0, eval)(src); } catch (e) { return { refused: name, error: String(e) }; }
  }
  return { ready: typeof M2S === "object" && typeof SYNC === "object" };
})()
```

The eval is indirect, so each file's top-level `var` becomes a property of the
page's global object and outlives the call. A `ready` of false means a file
evaluated without defining its name. An `error` beside `refused` means the
eval threw, and an `EvalError` there means the page's content security policy
forbids eval. On 2026-10-21 the restore ran on the drafts list page, in the
desktop app's built-in browser pane, and returned `ready: true`. So
Substack's content security policy allows the indirect eval there.

## Create a draft

1. **Upload each figure.** In the page, fetch the figure from
   `raw.githubusercontent.com` at the pinned commit and send it to
   `POST /api/v1/image` with body `{image: dataUrl}`. Check that the served
   image's bytes hash to the committed file's. Write `images.json`, which maps
   each file name to the `url` the upload returned and the figure's `width`,
   `height` and `bytes`. The converter takes each node's `type` from the file
   name's extension, and refuses a figure that is not `.png`, `.gif`, `.jpg`
   or `.jpeg`.
2. **Convert locally.** Run the converter with `--summary` and keep the hashes
   it prints. `md_sha256` hashes the file's bytes with one leading byte
   order mark removed. That is what the page hashes after fetching the file,
   since fetch's `text()` drops the mark, so it goes into the driver's
   `EXPECT.md`.

   ```bash
   python3 .claude/skills/sync-substack/md2substack.py --summary blog/<post>.md images.json
   ```

3. **Dry-run in the page.** Send `md2substack.js` followed by a driver like the
   one below. It checks the Markdown's hash before converting it, so a wrong
   file is never converted. It refuses to write unless the Markdown and its
   conversion both hash to what the local run printed, unless a flag set by a
   separate call says to go, and unless the drafts, scheduled and published
   lists all load and none holds the title. The first call only reports, so a
   mistake costs nothing. The driver reads the flag and clears it on its first
   line, so a script that throws partway cannot leave it set for the next one.
4. **Create.** Set `window.__GO = "create"` in its own call, then send the same
   script again. Leave `draft_bylines` empty. The owner sets the byline in the
   editor.
5. **Read it back.** `GET /api/v1/drafts/<id>` returns `draft_body` as a JSON
   string. Parse it, then check that `M2S.canon` of it hashes to the local
   `body_sha256` and that `M2S.walkLines(body).join("\n")` hashes to the local
   `walk_sha256`. Check the block count and where the widgets sit too.
6. **Record it.** The draft's id, the commit and the hashes go into the
   owner's notes. They are the baseline the next sync compares against.

A draft created this way gets the publication's default audience, which the
owner sets at publish.

```javascript
// md2substack.js goes above this line, unchanged.
const GO = window.__GO;
window.__GO = null;
const COMMIT = "<full commit sha>";
const POST = "blog/<post>.md";
const EXPECT = { md: "<md_sha256>", conversion: "<conversion_sha256>" };
const IMAGES = { /* the contents of images.json */ };
const LISTS = [
  "/api/v1/post_management/drafts?offset=0&limit=50&order_by=draft_updated_at&order_direction=desc",
  "/api/v1/post_management/scheduled?offset=0&limit=50&order_by=trigger_at&order_direction=asc",
  "/api/v1/post_management/published?offset=0&limit=50&order_by=post_date&order_direction=desc",
];
const sha = async (s) => Array.from(new Uint8Array(await crypto.subtle.digest(
  "SHA-256", new TextEncoder().encode(s)))).map((b) => b.toString(16).padStart(2, "0")).join("");
// The posts in one list, or null unless the request succeeded and returned an array.
const posts = async (path) => {
  const r = await fetch(path);
  const list = r.ok ? await r.json() : null;
  return list && Array.isArray(list.posts) ? list.posts : null;
};
const md = await (await fetch(
  `https://raw.githubusercontent.com/l3a0/quantitative-trading/${COMMIT}/${POST}`)).text();
const out = { mdOk: (await sha(md)) === EXPECT.md };
if (out.mdOk) {
  const draft = M2S.convert(md, IMAGES);
  out.convOk = (await sha(M2S.canon(draft))) === EXPECT.conversion;
  out.subtitleLength = draft.subtitle.length;
  out.blocks = draft.body.content.length;
  if (out.convOk && GO === "create") {
    const lists = await Promise.all(LISTS.map(posts));
    if (lists.some((list) => list === null)) {
      out.refused = "a post list did not load as an array";
    } else if (lists.flat().some((p) => p.draft_title === draft.title || p.title === draft.title)) {
      out.refused = "a post with this title exists";
    } else {
      const r = await fetch("/api/v1/drafts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          draft_title: draft.title,
          draft_subtitle: "<the subtitle as checked above, or an empty string>",
          draft_body: JSON.stringify(draft.body),
          draft_bylines: [],
          type: "newsletter",
        }),
      });
      out.created = { status: r.status, ok: r.ok };
    }
  }
}
out;
```

The owner's notes do not record the fields these lists return. The drafts check
this file carried first read an array under `posts`, each entry with a
`draft_title`. So the driver reads `posts` from all three lists and matches the
title against both `draft_title` and `title`. When it refuses because a list
did not load as an array, read that list's response and correct the driver
here rather than dropping the check.

## Sync an existing draft

A sync converts the post with the figures the draft already holds, so nothing
is uploaded again. Build `images.json` from the live draft's `image2` nodes.
Key each entry by the figure's file name, the last part of the path in the
Markdown's image line. Take `url` from the node's `src`, and `width`, `height`
and `bytes` from the attributes of the same names. The local conversion then
reproduces the draft's image nodes. The one exception is a GIF node synced
before 2026-10-13, which carries `image/png` where the conversion writes
`image/gif`, as `## When the converter's output changes` says.

Most syncs push the owner's latest Markdown edit to a draft nobody touched in
the editor. For those, `SYNC.syncTo` runs the steps below in one call, as
`### Sync in one call` says. It refuses whenever a step needs judgement, and
then the steps are the procedure.

1. **Read the live draft and compare it with its baseline.** Walk its body
   with `M2S.walkLines` and hash the lines in the page. A walk hash equal to
   the baseline in the owner's notes means the draft carries no text edits
   since the last sync. It says nothing about formatting, because the walk
   leaves out three things.
   1. A heading's level.
   2. A mark's attributes, such as a `textStyle` colour or a highlight colour.
   3. A block's `textAlign`.

   So also hash `M2S.canon` of the live body and compare it with the body
   hash the notes recorded at the last sync. Where the notes record none,
   compare the live body with the conversion of the last synced commit node by
   node, attributes included. The sync goes ahead only when both comparisons
   match. A body that differs while the walk matches carries a formatting
   change, or an attribute the editor added on a save, and step 3 finds out
   which.
2. **Compare the title and subtitle too.** Check `draft_title` and
   `draft_subtitle` against the conversion's `title` and `subtitle`. Respect
   any choice the notes record for the post, such as a subtitle left blank
   or worded differently on purpose. A change the owner made to either in
   the editor goes into the Markdown like any other owner edit, under step 4.
3. **When it differs, find out why before writing anything.** The version
   history is readable. `GET /api/v1/drafts/<id>/versions` lists the saves, and
   `POST /api/v1/drafts/<id>/load_version` with body
   `{"version_key": "<key>"}` returns one without restoring it. Compare the
   draft with the conversions of several earlier commits too. An editor tab
   left open on an old version saves that version back, and the difference
   then is a revert rather than an edit.
4. **Sort each difference into one of three kinds.**
   1. Text the owner changed goes into the Markdown first, through the usual
      pull request, and the draft is then written from that Markdown.
   2. A change the editor made on its own is restored in the sync's write,
      and the owner is told why.
      One editor save turned `4\%` into `4%` inside a LaTeX block, which breaks
      the block, and added a trailing space to a paragraph. Neither changes
      the visible text, so neither is an owner edit.
   3. A node the owner added that Markdown cannot express is kept by copying
      it into the new conversion at the same place. Subscribe widgets the
      owner inserted, highlight marks and coloured text are the cases so far.
5. **Patch the changed blocks in place.** Replace only the top-level blocks
   that differ, and never rebuild the whole body from Markdown, because a
   rebuild silently drops everything in the third kind above. A comparison
   that covered only top-level paragraphs and headings once let a rebuild
   overwrite the owner's edits inside list items. So compare every node that
   carries text, including list items, captions, LaTeX blocks, image alt text
   and marks.
6. **Guard the write.** Build the patched body in the page and check that it
   hashes to the local conversion with the owner's nodes spliced in, before
   sending it. Splicing by index has put a new list item on the wrong block,
   and only this whole-document hash caught it. Then send
   `PUT /api/v1/drafts/<id>` only if `draft_updated_at` and each replaced
   block still read as they did, so an edit made in between is refused rather
   than overwritten.
7. **Verify both directions.** Every text unit in the draft is in the
   Markdown, and every one in the Markdown is in the draft. Record the new
   walk hash and body hash in the owner's notes as the next baseline.

A run-level patch can split one text run into two neighbours with the same
marks. They read identically but walk as two lines. When a draft's walk differs
by only such a split, merge neighbouring runs that carry the same marks on both
sides before comparing, and say in the notes that this draft needs it.

### Sync in one call

`SYNC.syncTo`, from `substack_sync.js`, needs the page restored as
`## Restore the page's functions` says. Its header comment lists what it
checks. It takes what the owner's notes and a local conversion already hold,
so no part of a post is pasted into the page. It never writes to a published
or scheduled post, which `## Update a published post` covers.

```javascript
await SYNC.syncTo({
  draft: "<draft id from the notes>",
  post: "blog/<post>.md",
  base: "<full sha of the commit the notes say was last synced>",
  commit: "<full sha of the commit to sync to>",
  expect: {
    md: "<md_sha256>", conversion: "<conversion_sha256>",
    body: "<body_sha256>", walk: "<walk_sha256>",
    liveBody: "<the body hash the notes recorded at the last sync, if any>",
  },
  write: true,
})
```

The four hashes from `--summary` describe the post at `commit`, so convert
that commit's copy of the post rather than the working tree's, with
`images.json` built as the start of this section says. Each hash may be cut to
its first 8 or more digits, and `git rev-parse` gives a short commit in full.
Without `write: true` the call checks everything and writes nothing.

`liveBody` may be left out, where the notes record no body hash. The call
then rests step 1 on its comparison with the conversion of `base`, which is
the node-by-node fallback step 1 describes, with widgets compared by type
alone.

The function builds its own map of figures in the page. It pairs the figure
names in the Markdown at `base` with the live draft's image nodes, in order,
so no image URL is pasted or committed. A figure that is new or uploaded again
since `base` goes in an `images` argument, shaped like `images.json` and
holding only those figures. The call adds them to the map for `commit` and
leaves the map for `base` as the draft holds it.

It returns a `refused` reason, before any write, in these cases.

1. The configuration is unusable, or a read of either Markdown file or of the
   draft fails.
2. The draft is published or scheduled.
3. The Markdown does not hash as expected, or the live body does not hash to
   `liveBody`. A moved live body means the draft changed since the last
   sync, and step 1 above applies.
4. The figures at `base` do not pair with the draft's images, a figure at
   `commit` has no image in the map, which the reason names, or a conversion
   throws.
5. The conversion does not hash as expected.
6. The live body differs from the conversion of `base` in anything but its
   subscribe widgets. That covers every node the owner added that Markdown
   cannot express, such as a highlight, which the splice would otherwise
   drop, and step 4 above applies. It also covers a draft last synced with an
   older converter, and `## When the converter's output changes` applies.
7. The change would add or drop a widget, or the patched body or its walk
   does not hash as expected.
8. The draft moved between the first read and the write.

The call does not refuse on the title or subtitle, since it writes neither. A
post whose subtitle runs past 255 units keeps a blank one on Substack, and on
2026-10-20 that was 20 of the 48 posts. It reports `titleSame` and
`subtitleSame`, and a false one that the notes do not explain is an owner edit
for step 2 above.

A call that writes returns `failed` instead when the write is refused, the
read-back fails, or the body read back is not the body sent. Nothing after a
`failed` goes into the notes, and the next sync starts from step 1. On
success, `readBack` is true and the notes take three values for the next sync.

1. `commit` as the next `base`.
2. `walk_sha256` as the next walk hash, since the body read back is exactly
   the one whose walk was checked.
3. `bodyAfter`, the first 12 digits of the stored body's hash, as the next
   `liveBody`. `backIsConversion` is true when that hash is the local
   `body_sha256`, which holds whenever the draft's widgets are the converter's.
   Where the extension hides `bodyAfter` as a hash, record `body_sha256` when
   `backIsConversion` is true, and no body hash otherwise.

## When the converter's output changes

A change to the converter that changes what it produces for a post changes
that post's `conversion_sha256`. A change to the body also moves
`body_sha256`, and a change to its text moves `walk_sha256`. A change to the
title or subtitle alone moves only `conversion_sha256`, since the other two
hash the body. The hashes in a draft's record were read back from the live
draft, so the first comparison in a sync still holds against them. What stops
holding is the fallback, which compares the live body with a fresh conversion
of the last synced commit.

1. **Compare with the recorded hashes first.** They come from the live draft
   and do not depend on the converter.
2. **Convert old commits with the old converter.** Where the record holds no
   body hash, convert the last synced commit with the converter as it stood
   at that sync. `git log` on `md2substack.py` names the commits, and
   `git show <commit>:.claude/skills/sync-substack/md2substack.py` gives the
   file. A draft synced before the converter was checked into this
   repository has no such commit. For one of those, compare the live body
   with the new conversion node by node, and treat every difference as one
   to look at under step 4 of the sync rather than as the converter's.
3. **Expect the new conversion to differ in the touched blocks only.** Those
   differences come from the converter rather than the owner, so the sync
   writes them from the new conversion, and the report names each one. A
   published or scheduled post still waits for the owner's approval in chat
   before any write, as `## Update a published post` says.
4. **Record a fresh baseline.** Once the write is verified, its hashes go into
   the owner's notes as the next baseline.

The converter learned pipe tables, headings of four to six hashes and linked
images on 2026-10-10, and the subtitle lost its escapes the same day. A draft
made from a post with a table, a deep heading or a linked image gets new body,
walk and conversion hashes from that change. A draft made from a post with a
`\$` or `\~` in its subtitle gets a new conversion hash only. Every other
committed post converts to the hashes it had before, as
[PR #486](https://github.com/l3a0/quantitative-trading/pull/486) measured.

On 2026-10-13 each image node's `type` stopped being `image/png` for every
figure and became the media type its file's extension names, so a GIF is
`image/gif`. Substack's upload endpoint returns that type for a GIF, and its
editor writes it for a source ending `.gif`. A draft made from a post that
embeds a GIF or a JPEG gets new body and conversion hashes from that change,
and its walk hash stays, since the walk leaves out an image's type. A draft synced
before the change carries `image/png` on each GIF node. So the first sync
after it rewrites the `type` of every GIF node from the new conversion, under
step 3 above, and its report names each node it rewrote. A post whose
figures are all PNGs converts to the hashes it had before, which on that day
was every committed post.

The subscribe widget's caption has changed twice. On 2026-10-17 it became
"come along on my learning journey. enjoy the ride!", and on 2026-10-21 it
became "join my learning journey. enjoy the ride!". Every post carries
widgets, so each change moved every post's conversion hash. The block-by-block
comparison is unaffected by either change, because it treats any two widgets
as equal. A sync keeps each live widget as it is, so it never changes a live
caption. Only a new draft takes the caption from the converter. The walk check
in `SYNC.syncTo` does see the caption, though, because the patched body keeps
the live widgets and the walk reads their text. So the one-call sync refuses
any draft whose caption differs from the converter's, with "the patched body".
Restore the page's functions from a commit whose converter writes the caption
the drafts carry.

So changing the caption on drafts that already exist is a write of its own.
Each one replaces the caption text in the raw body and changes nothing else,
guarded on the draft's save time and body being unchanged since the read. That
write moves the draft's body and walk hashes, since the walk reads each
caption's text. A hash recorded before it matches the live body once the new
caption is mapped back to the old one. A published or scheduled post waits for
the owner's approval, as for any other write to one.

## Update a published post

Every write here waits for the owner's approval in chat. The standing approval
for unpublished drafts does not reach a published post, because both steps
below act on a post readers can already see. A scheduled draft falls under
this section too.

A published post takes two steps, and the first alone changes nothing a reader
sees.

1. `PUT /api/v1/drafts/<id>` changes the post's draft only. The public
   `GET /api/v1/posts/<slug>` keeps serving the old body.
2. The live post changes when the owner, or a session the owner approved for
   that post, clicks the editor's Update button and then "Update now" in the
   panel that opens. On 2026-10-03 that panel offered no email option, sent
   no email, and kept the original publish date.

The public API can serve the old body for a few seconds after an update, so
re-read it with a query string that defeats the cache before concluding the
update failed. Patch a published post in place, as for a draft. One published
post carries the owner's highlight marks and coloured status words, and a
rebuild would drop them.
