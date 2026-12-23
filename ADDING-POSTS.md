# Adding posts

The site has two places for writing:

| Section | URL | Use it for | What you add |
|---|---|---|---|
| **Blog** | `/blog/` | Articles written in Markdown | one `.md` file, or a folder with `index.md` and images |
| **Interactive posts** | `/interactive/` | Complete HTML pages with charts, sliders or simulations | a folder with `index.md` (title, date, tags) and the `.html` page |

Both show up under *Latest writing* on the home page, in search, in the tag pages and in the RSS feed.
Interactive posts get a small violet **Interactive** label in lists.

3D models (STL files) can be shown in any post or project with the [`stl` shortcode](#2d-a-3d-model-stl-stl).

Links to other sites go on the **Resources** page ([section 4](#4-resources-links-to-other-sites)),
your local model commands in a panel on the home page ([section 5](#5-local-model-setups-on-the-home-page)),
and model test results in posts made by a script ([section 6](#6-model-test-posts)).
To write in [Obsidian](https://obsidian.md) instead of a text editor, open `content/` as a vault
([section 7](#7-editing-in-obsidian)).

Every post can also have a Chinese version (or be written in Chinese only), see
[Writing in two languages](#3-writing-in-two-languages).

You don't need anything except a text editor and Git to publish. Every push to `main` builds the
site on GitHub and publishes it within a minute or two. Installing Hugo is optional, but it lets you
preview a post before anyone else sees it (see [Preview on your computer](#preview-on-your-computer)).

---

## 1. A Markdown post

### The quick way

Create a file in `content/blog/`. The file name becomes the URL, so use lowercase words and hyphens:

```
content/blog/designing-a-bandgap.md   →   https://auroraldiffraction.github.io/blog/designing-a-bandgap/
```

Start the file with front matter between `---` lines, then write Markdown below it:

```markdown
---
title: "Designing a bandgap reference"
date: 2026-11-01
description: "One-line summary shown in lists, search results and link previews."
tags: ["analog", "references"]
toc: true          # optional: table of contents in a sidebar
draft: false       # true keeps it off the live site
---

A bandgap reference adds a voltage that falls with temperature to one that rises...

## Why the base-emitter voltage drifts

Text, $g_m r_o$ maths, code blocks, figures and so on.
```

If Hugo is installed, `hugo new content blog/designing-a-bandgap.md` creates this file for you from the
template in `archetypes/blog.md`. The template starts with `draft: true`, so change it to `false` (or
delete the line) when you're ready to publish.

### A post with images

Make the post a folder and put the images next to it. The folder name becomes the URL:

```
content/blog/my-first-chip/
├── index.md          ← the post (same front matter as above)
├── layout.png
└── waveform.svg
```

In `index.md`, refer to the images by file name:

```markdown
![Top-level layout of the chip](layout.png "Optional caption shown under the figure")
```

Images shared between posts can go in `static/images/` instead, and are referenced with a leading slash:
`![Alt text](/images/whatever.png)`.

### What else a post can contain

Code with highlighting and a copy button, `$…$` and `$$…$$` equations, Mermaid diagrams, callout
boxes, spec tables and numbered citations with a reference list. `README.md` has the full table and
`content/blog/markdown-guide.md` shows every feature in use (it's a draft, so it only appears with
`hugo server -D`).

### Front matter fields

| Field | Required | What it does |
|---|---|---|
| `title` | yes | Post title |
| `date` | yes | Publication date (`2026-11-01`). Posts with a future date stay hidden until that day. |
| `description` | recommended | Summary in lists, search and link previews. Without it, the first paragraph is used. |
| `tags` | no | List of tags, e.g. `["analog", "layout"]`. Avoid `/` in a tag name. |
| `toc` | no | `true` adds a table of contents |
| `draft` | no | `true` hides the post from the live site |
| `math` | no | `true` forces KaTeX on (it is normally detected automatically) |
| `cover` | no | `image`, `alt`, `caption` for a picture at the top and in link previews |
| `references` | no | Sources for `[@key]` citations (see README) |
| `original` | no | On a translation: the language the post was first written in (`en` or `zh`). Shows “Originally written in …” with a link. See [section 3](#3-writing-in-two-languages). |

---

## 2. HTML in a post

There are two cases, depending on how much HTML you have.

### 2a. A bit of HTML inside a Markdown post

Raw HTML is allowed in Markdown, so for a small element you can paste it straight into a normal blog
post and it appears in the site's styling:

```markdown
Some Markdown text.

<details>
  <summary>Derivation</summary>
  <p>The long algebra goes here.</p>
</details>

<iframe width="560" height="315" src="https://www.youtube.com/embed/VIDEO_ID" title="Talk" allowfullscreen></iframe>

More Markdown text.
```

This also works for an embedded video, a `<table>` with merged cells, or a small `<script>` widget.
Leave a blank line before and after an HTML block so the Markdown around it is still processed.

Don't paste a complete HTML document (one with its own `<html>`, `<head>` and `<style>`) into a
Markdown post: its styles would clash with the site's. Put it next to the post and show it with the
[`embed` shortcode](#2c-an-html-page-inside-a-markdown-post-embed) instead, or make it an
interactive post of its own.

### 2b. A complete HTML page → an interactive post

Use this for a self-contained page, such as an explainer with live plots exported from Claude or
written by hand. The page keeps its own design and scripts. It can be shown two ways:

- **Full page** (`fullpage: true`): the site header, then your page right underneath, edge to edge,
  as if it were a page of the site. The title, date, tags, an **Open full page** button and any notes
  follow below the page. The gm/ID tutorial uses this, and new posts made from the template do too.
- **Framed** (`fullpage: false`, or leave it out): the site's title, date and tags on top, then the
  page in a rounded panel.

Either way the page sits in a frame that grows to its full height, so readers scroll the site
normally and never get a second scrollbar. To make every interactive post full page without
writing `fullpage` in each, set `interactiveFullPage: true` under `params` in `config.yml`; a post's
own `fullpage` still wins.

**Steps**

1. Create a folder for the post in `content/interactive/`. The folder name becomes the URL:

   ```
   content/interactive/sar-adc-explorer/
   ```

2. Copy your HTML file into that folder. Name it `page.html` (or keep its own name, see the `html:`
   field below). Any images, scripts or data files the page loads with relative paths
   (`src="chart.png"`) go in the same folder, and they are published with it.

3. Next to it, create `index.md` with the post's details:

   ```markdown
   ---
   title: "SAR ADC explorer"
   date: 2026-11-01
   description: "Step through a successive-approximation conversion bit by bit."
   tags: ["analog", "data converters"]
   html: "page.html"
   fullpage: true
   ---
   ```

   With Hugo installed, `hugo new content interactive/sar-adc-explorer/index.md` creates this file
   from `archetypes/interactive.md`. As with blog posts, that template starts as a draft.

   The folder now looks like this:

   ```
   content/interactive/sar-adc-explorer/
   ├── index.md      ← title, date, description, tags
   ├── page.html     ← the interactive page, unchanged
   └── chart.png     ← anything page.html loads (optional)
   ```

4. Preview it if you like, then commit and push (see below).

The gm/ID tutorial, `content/interactive/gm-id-method/`, is a working example of this setup.

**Extra front matter fields for interactive posts**

| Field | What it does |
|---|---|
| `html` | Which HTML file in the folder to show. Can be left out if the folder has only one `.html` file. |
| `fullpage` | `true`: show the page full page under the site header. `false`: show it framed in the post layout. Default: `interactiveFullPage` in `config.yml` (off). |
| `height` | Leave it out and the frame grows to fit the page. `height: screen` makes it exactly the height of the window below the site header, with the page scrolling inside it: use this for app-like pages (a full-height canvas, a game, a page with its own sticky menus or scrolling panels), which would otherwise keep stretching or lose their sticky parts. A number such as `height: 800` fixes it in pixels. |

Anything you write in `index.md` below the front matter (notes, a download link, references with
`[@key]` citations) appears in a normal text panel underneath the interactive page (in full-page
mode, under the title and tags that follow the page). Leave it empty for none.

**Making a page fit in well**

- **Light and dark mode.** The site tells the page which theme is active by setting
  `data-theme="dark"` or `data-theme="light"` on the page's `<html>` element, and updates it when
  the reader flips the theme switch. A page whose CSS uses `:root[data-theme="dark"] { … }` follows
  along (the gm/ID page does this). A page that doesn't simply keeps its own colours.
- **Links.** Links to other pages open in the whole browser window. Links to a section of the same
  page (`href="#results"`) scroll to that section.
- **Fonts and libraries.** Loading them from a CDN (Google Fonts, cdnjs, jsDelivr) is fine.
- **Search.** The page's visible text is indexed, so readers can find it with the site search.
- **Title.** Framed, the site shows the `title` from `index.md` above the frame. Full page, the
  page's own heading is what readers see first, so give the page one; the site's title follows
  below the page and is used for the browser tab, search and link previews.
- **Background.** Full page, the page's own background fills the window, so give `body` a
  background colour (dark and light) rather than leaving it transparent.

**A project page made from an HTML page.** Projects can do this too: put the HTML page in the
project's folder and set `html: "page.html"` and `fullpage: true` in `index.md`. The project page then
shows that page full page, and the HTML file also keeps its own address. `content/projects/iic-osic-mcp/`
works this way: edit `page.html` (English) or `page-zh.html` (Chinese) and both addresses change.

### 2c. An HTML page inside a Markdown post: `embed`

To show a complete HTML page (a small simulator, a chart, a calculator) in the middle of a normal
blog post, put the `.html` file in the post's folder and use the `embed` shortcode where it should
appear:

```markdown
Here is the step response; drag the damping slider.

{{< embed "step-response.html" >}}

The overshoot drops as ζ rises…
```

The page appears in a frame inside the text, follows the light/dark theme and grows to its own
height. Under it is a small **Open full page** link. More options:

```markdown
{{< embed src="step-response.html" size="m" caption="Drag the **damping** slider" >}}
{{< embed src="/demos/bode.html" size="screen" width="wide" >}}
{{< embed src="smith.html" ratio="1:1" width="text" open="false" >}}
{{< embed src="https://example.org/tool/" height="600" >}}
```

| Option | Values |
|---|---|
| `src` (or the first value) | A file in the post's folder (`demo.html`), a file under `static/` (`/demos/bode.html` for `static/demos/bode.html`, handy for a page used by several posts), or a full `https://` address. |
| `size` | `auto`: grow to fit the page (default for your own pages). Fixed heights with the page scrolling inside: `xs` 240 px, `s` 360 px, `m` 520 px (default for other sites), `l` 720 px, `xl` 900 px. `screen`: the height of the window below the site header. |
| `height` | An exact height instead of `size`: `600` (pixels) or any CSS length such as `"70vh"`. |
| `ratio` | Keep a shape instead: `"16:9"`, `"4:3"`, `"1:1"`. The height follows the width. |
| `width` | `text`: the width of the text (default). `wide`: out to the edges of the reading panel. `full`: the whole width of the window. |
| `caption` | Text under the frame; Markdown is allowed. |
| `title` | The name screen readers announce (default: the caption, or the file name). |
| `open` | `false` hides the **Open full page** link. |
| `border` | `false` drops the frame's border, shadow and rounded corners, for pages that should blend in. |

A post with embedded pages needs to be a folder (`content/blog/my-post/index.md` with the `.html`
files next to it), just like a post with images. Pages from other sites can't be measured, so they
never grow to fit: give them a `size`, `height` or `ratio` (`m` otherwise). Some sites refuse to be
shown in frames at all; for those, link to them instead. A typo in `src` shows up as a warning when
Hugo builds.

**About other `.html` files in `content/`**

Only Markdown files become pages on this site (set by `contentTypes` in `config.yml`). An `.html`
file anywhere in `content/` is published unchanged at the matching address. For example,
`content/blog/scratch.html` would be reachable at `/blog/scratch.html`, but with no site header and
no entry in any list. To have an HTML page listed and shown in the site, use the folder setup above,
or `embed` it in a post.

### 2d. A 3D model (STL): `stl`

To show a 3D-printing model that readers can turn around, zoom into and download, put the `.stl`
file in the post's (or project's) folder and use the `stl` shortcode where it should appear:

```markdown
{{< stl "cup-holder.stl" >}}
```

The model sits on a build plate (Z up, as in a slicer), spins slowly until the reader touches it,
and follows the light/dark theme. Under it are the size in mm, the triangle count and a
**Download STL** link. Buttons in the top right corner reset the view, start or stop the rotation,
show or hide the edges, switch to wireframe and go full screen. More options:

```markdown
{{< stl src="cup-holder.stl" caption="Three-level cup holder" height="560" width="wide" >}}
{{< stl src="/models/bracket.stl" color="#d79a5e" rotate="false" grid="false" download="false" >}}
```

| Option | Values |
|---|---|
| `src` (or the first value) | A file in the post's folder (`model.stl`), or a file under `static/` (`/models/x.stl` for `static/models/x.stl`). Binary and ASCII STL both work. |
| `caption` | Text under the viewer; Markdown is allowed. |
| `title` | The name screen readers announce (default: the caption, or the file name). |
| `height` | `480` pixels by default; any number or CSS length such as `"70vh"`. |
| `width` | `text` (default), `wide` (to the edges of the reading panel) or `full` (the whole window). |
| `color` | Model colour, any CSS colour. Default: the site's green, lighter or darker with the theme. |
| `rotate` | `false` keeps the model still instead of spinning. |
| `edges` | `false` hides the outline of sharp edges. |
| `grid` | `false` hides the build plate grid (a line every 1, 5, 10 or 50 mm, depending on the model's size). |
| `download` | `false` hides the **Download STL** link. |

The viewer uses three.js from jsDelivr, loaded only on pages that have an `stl` shortcode, and it
only starts when the reader scrolls near it. Several models on one page are fine.

**A project per model.** `content/projects/cup-holder-3-level/` is a working example: the STL, a
`cover.jpg` for the project list and link previews, and `index.md` with the viewer. Its cover has
`hidden: true`, which keeps the picture on the project card but leaves it off the page itself,
where the 3D view is already shown:

```yaml
cover:
  image: "cover.jpg"
  alt: "Render of the three-level cup holder"
  hidden: true
```

A good cover is a screenshot of the viewer itself (press the full-screen button first). Without a
cover, the card draws a waveform from the title.

**Keep files small.** GitHub refuses files over 100 MB and the reader downloads the whole STL.
Most printable parts are 0.5–10 MB. For a very detailed model, export it from the CAD tool with a
coarser tessellation, or reduce it in a mesh tool (e.g. Blender's *Decimate*) before adding it.

---

## 3. Writing in two languages

The site has an English side and a Chinese (简体中文) side:

| Language | Addresses | Interface |
|---|---|---|
| English | `/`, `/blog/…`, `/interactive/…` (unchanged) | English |
| 简体中文 | `/zh/`, `/zh/blog/…`, `/zh/interactive/…` | Chinese |

The **EN / 中** button in the header switches language. On a post that has a translation it opens
the translation; otherwise it opens the other language's home page.

### The rule: same file name, with `.zh` before `.md`

A translation sits next to the original and has the same name with `.zh` added. Hugo pairs the two
files by name, so nothing else needs linking:

| You want | Files |
|---|---|
| English only (as before) | `content/blog/designing-a-bandgap.md` |
| English and Chinese | `content/blog/designing-a-bandgap.md` + `content/blog/designing-a-bandgap.zh.md` |
| Chinese only | `content/blog/designing-a-bandgap.zh.md` |
| Post with images | `content/blog/my-first-chip/index.md` + `index.zh.md` in the same folder. The images are shared, so add them once. |

Both versions use the same URL name: `/blog/designing-a-bandgap/` and `/zh/blog/designing-a-bandgap/`.

A Chinese post uses the same front matter, written in Chinese. **Keep the tags in English** (the
same tags as the English version), so both languages share one set of tag pages:

```markdown
---
title: "带隙基准源设计"
date: 2026-11-01
description: "列表、搜索和链接预览中显示的一句话摘要。"
tags: ["analog", "references"]
original: en
---

带隙基准源把随温度下降的电压与随温度上升的电压相加……
```

### Marking a translation: `original`

On a translated post, set `original:` to the language the post was first written in (`en` or
`zh`). The translation then shows a small note under the date:

- English page translated from Chinese: *Originally written in **Chinese**.*
- Chinese page translated from English: *本文原文为**英文**。*

The language name links to the original post. Leave `original` out on the original itself (or set it
to the page's own language, which shows nothing). It works on blog posts, interactive posts,
projects and the About page.

### Posts that only exist in one language

You don't have to translate everything. A post with no translation still shows on the other side,
in the home page, the Blog/Interactive/Projects lists, the tag pages and search, with a small
**EN** or **中** label. Clicking it opens the post in its own language. As soon as you add the
translation, the label disappears and each side shows its own version.

The RSS feeds are per language (`/index.xml` and `/zh/index.xml`) and only contain posts written or
translated into that language.

### Interactive posts in two languages

Add `index.zh.md` next to `index.md` in the post's folder. Then either:

- **reuse the English page:** `html: "page.html"` in `index.zh.md` (the interactive page stays in
  English, the title, description and notes around it are Chinese), or
- **use a translated page:** save it next to the original as `page.zh.html` and put
  `html: "page.zh.html"` in `index.zh.md`.

```
content/interactive/gm-id-method/
├── index.md        ← html: "page.html"
├── index.zh.md     ← html: "page.zh.html", original: en
├── page.html
└── page.zh.html    ← optional translated page
```

If you translate the HTML page itself, also change `<html lang="en">` to `<html lang="zh-CN">` at
its top, so browsers pick Chinese fonts and line breaking.

### Section pages, About and Search

Each section has a Chinese title and description in `content/blog/_index.zh.md`,
`content/interactive/_index.zh.md` and `content/projects/_index.zh.md`. The Chinese search page
is `content/search.zh.md`. For a Chinese About page, add `content/about.zh.md` (same front matter as
`about.md`, with `layout: about`). Until it exists, the 关于 menu item opens the English page.

### Where the rest of the Chinese text lives

| What | Where |
|---|---|
| Home page text (subtitle, intro, buttons), site description, date format | `languages.zh.params` in `config.yml` (English: `languages.en.params`) |
| Interface words: menu, “Latest writing”, “min read”, search messages… | `themes/auroral/i18n/zh.yaml` (English: `en.yaml`) |

### Translating with AI

Copy the original file to the `.zh.md` (or plain `.md`) name, translate the title, description
and body, keep `date`, `tags`, `html`, image names, code and maths unchanged, and add `original:`.
Read it through once before publishing: AI translations often slip on technical terms
(e.g. 跨导 for transconductance, 反型 for inversion).

---

## 4. Resources: links to other sites

The **Resources** tab (`/resources/`) lists links to other sites, grouped by category, with buttons
to show one category and a box to filter by text. The links live in one file,
`data/resources.yaml`:

```yaml
categories:
  - id: analog                                   # used by links below, and as /resources/#analog
    name: { en: "Analog and IC design", zh: "模拟与集成电路设计" }
    description: "Reading and references for analog circuits."   # optional

links:
  - title: ngspice
    url: https://ngspice.sourceforge.io/
    category: [eda, analog]                      # one id, or a list to show it in several groups
    description: "Open-source mixed-signal circuit simulator."    # optional
    tags: [simulator, free]                      # optional small labels
```

- Categories appear in the order written; links appear in each category in the order written.
- A new category is one more entry under `categories:`; a link whose category isn't listed there
  goes under **Other**.
- Any `name`, `title` or `description` can be plain text (shown in both languages) or one text per
  language, `{ en: "…", zh: "…" }`.
- Links are also found by the site search.
- Text above the links (an introduction) goes in `content/resources/_index.md` and
  `_index.zh.md`.

## 5. Local model setups on the home page

The home page has a panel, under *Latest writing*, with the `llama serve` commands for the models
you run locally, grouped by machine: each machine shows its specs and a button per model (with its decode speed),
and a button expands to show that model's details and a copyable command.
It comes from `data/llama.yaml`:

```yaml
title: { en: "Local models on my hardware", zh: "在我自己的硬件上运行的模型" }
intro: "The `llama serve` commands I use at home."

machines:                     # the computers the setups run on
  - id: desktop
    name: "Desktop PC"
    specs: ["RTX 4070 Ti SUPER, 16 GB", "Core i7-14700KF", "32 GB DDR5-6800"]

setups:                       # one button each, grouped under their machine
  - name: "Qwen4 35B A3B"     # required: button label
    machine: desktop          # id from machines (else under "Other hardware")
    model: "unsloth/Qwen4-35B-A3B-GGUF"
    modelUrl: "https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF"
    quant: "UD-Q2_K_XL"
    prefill: 1850             # tok/s, prompt processing
    decode: 107               # tok/s, generation
    context: 130000           # tokens, shown as 130k (131072 as 128k)
    kv: q4_0                  # KV cache type, shown under the context
    statsNote: "Mean over 150 answers."              # how the numbers were measured
    notes: "Experts of 24 blocks in system RAM."     # Markdown
    post: /blog/qwen4-35b-a3b-razavi-bench/         # link to a write-up
    shell: powershell         # highlighting: bash (default), powershell, cmd
    command: |                # required: the command, line breaks kept
      llama serve `
        -m "model.gguf" `
        -ngl all
```

Each model's details open with a small strip of three numbers: **prefill** (prompt processing),
**decode** (generation) and **context** size. Write plain numbers and the units are added; text such
as `"~1.8k"` is shown as written; a missing one shows as "—". Everything else can be left out too.

**Where the command lives.** Write it in `command:` as above, or keep it in a file of its own and
point to it with `commandFile:` instead, e.g. a PowerShell script you also run by hand:

```yaml
  - name: "Qwen4 35B A3B"
    machine: desktop
    commandFile: llama-commands/qwen4-35b-a3b.ps1   # path from the repo folder
```

The home page shows the file's contents, and the model test script runs it. Lines starting with `#`
are comments: shown on the page, skipped when running. The highlighting and line-continuation
style come from the extension (`.ps1`, `.sh`, `.cmd`/`.bat`) unless you set `shell:`. Keep the file
inside the repo so GitHub can build the page from it.

Add a setup by copying an entry under `setups:`; add another computer under `machines:`. As on the
Resources page, any text can be one per language. Hide the panel with `homeLlama: false` under
`params` in `config.yml`.

## 6. Model test posts

`tools/model-tests/run_tests.py` tests the setups from `data/llama.yaml` on a set of prompts
(`tools/model-tests/prompts.yaml`) through the pi coding agent, and writes the results into a blog
post: prefill and decode speed, time, settings, and what the model made. Run it from the repo
folder and answer its questions:

```powershell
python tools/model-tests/run_tests.py
```

A new post is made from `tools/model-tests/post-template.md` as a draft, with a section per
prompt. The results appear wherever the post has a `model-tests` shortcode:

```markdown
{{< model-tests summary="true" >}}          a table of all models and prompts
{{< model-tests prompt="pelican-svg" >}}    one prompt: its text and a card per model
```

Each card shows the prefill, decode and time, the SVG as a picture or the HTML scene in a frame
(sandboxed, so model-written code can't reach the site), the answer, a link to the thinking, and
the settings with the full command. Details, options and requirements are in
`tools/model-tests/README.md`.

---

## 7. Editing in Obsidian

The `content/` folder is also an [Obsidian](https://obsidian.md) vault, set up for this site, so you
can write and edit posts there instead of in a text editor.

### Opening it the first time

1. In Obsidian: **Open folder as vault** → choose `C:\projects\AuroralDiffraction.github.io\content`.
2. Obsidian asks whether to trust the vault's plugins. Choose **Trust author and enable plugins**: this
   turns on the vault's own *Hugo site* plugin (in `content/.obsidian/plugins/hugo-site/`, no
   downloads).
3. Optional: install Hugo (`winget install Hugo.Hugo`) and restart Obsidian, for the live preview.

The settings travel with the repo (`content/.obsidian/`), so another computer gets the same setup.
Window layout and open tabs stay local (`.gitignore`).

### Writing

All commands are in the command palette (**Ctrl+P**, type *Hugo*):

| Command | What it does |
|---|---|
| **New blog post** (also the ＋ icon in the left ribbon) | Asks for a title and address, creates `blog/<address>/index.md` from `_templates/Blog post.md` and opens it. Choose 中文 to start with `index.zh.md`. |
| **New interactive post** / **New project** | The same for `interactive/` and `projects/`. |
| **Add translation of this note** | Copies `index.md` to `index.zh.md` (or back), sets `original:`, and opens it beside the original. |
| **Insert 3D model (STL) from this folder** | Adds `{{< stl >}}` for an `.stl` file in the note's folder. |
| **Insert HTML page from this folder** | Adds `{{< embed >}}` for an `.html` file in the note's folder. |
| **Insert callout** | Adds a `> [!note]` box (around the selected text, if any). |
| **Start preview server** / **Open this note on the preview site** | Runs `hugo server -D` in the repo and opens the current note in the browser; the page reloads each time you save. The status bar shows *Hugo ● preview* while it runs; click it to open the current note. **Stop preview server** ends it. |

New pages start as drafts: untick **draft** in the note's properties to publish.

What works the same in Obsidian and on the site:

- **Front matter** is shown as Obsidian *properties* (title, date, draft, tags…).
- **Images**: paste or drag them into a note. They are saved next to the note and published with
  it. Names with spaces are fine.
- **Links between notes**: type `[[`, pick the note, and Obsidian writes a normal Markdown link such
  as `[text](../other-post/index.md)`. On the site it goes to that page (in the reader's language);
  a link to a page that doesn't exist shows a warning when Hugo builds. Renaming or moving a note
  updates the links to it.
- **Callouts**: Obsidian's `> [!note]`, `> [!tip] Own title`, `> [!warning]-` (folded) appear as the
  site's callout boxes. Any Obsidian callout type works; they are drawn as note, tip or warning.
- **Maths** (`$…$`, `$$…$$`), **code**, **tables** and **Mermaid** diagrams.

Things to know:

- **Shortcodes** (`{{< stl >}}`, `{{< embed >}}`, `{{< specs >}}`…) show as plain text in Obsidian; use
  the preview to see them.
- **Use a folder per post** (`blog/my-post/index.md`) when it has images or files. The *New…*
  commands always do this.
- **Comments in front matter** (`# …`) are removed when you change a property in Obsidian's
  property editor. Anything that matters belongs in the text or in this guide, not in YAML comments.
- `_templates/` holds the templates for new notes; edit them to change what new posts start with.
  Hugo ignores that folder (`ignoreFiles` in `config.yml`), and so does Obsidian's search.
- `data/` (Resources links, model setups) is outside the vault; edit those files as before.

---

## Preview on your computer

Install Hugo once. On Windows, in PowerShell:

```powershell
winget install Hugo.Hugo
```

Any version from 0.158 up works. GitHub builds the site with 0.171.1 (`.github/workflows/hugo.yaml`).
Then, in the repo folder:

```powershell
cd C:\projects\AuroralDiffraction.github.io
hugo server -D
```

Open <http://localhost:1313>. `-D` includes drafts. The page reloads by itself every time you save a
file. Stop the server with `Ctrl+C`.

## Publish

```powershell
git add content/
git commit -m "Add post: SAR ADC explorer"
git push
```

The **Actions** tab on GitHub shows the build. When it turns green, the post is live. If it fails,
the log under *Build* names the file and line that caused it.

## Checklist and common problems

| Symptom | Cause |
|---|---|
| Post doesn't appear on the live site | `draft: true` is still set, or `date` is in the future |
| Post shows locally but not live | Not pushed yet, or the GitHub build failed (check Actions) |
| Image is missing | The image isn't in the post's folder, or the file name's capitals differ (`Layout.PNG` ≠ `layout.png`; GitHub is case-sensitive, Windows isn't) |
| Interactive post says “The interactive page for this post is missing” | No `.html` file in the folder, or `html:` names a file that isn't there |
| Interactive page keeps growing, is cut off, or loses its sticky menu | Add `height: screen` (fill the window, page scrolls inside) or `height: 800` to `index.md`; for `embed`, `size="screen"` or `size="l"` |
| An `embed` is empty | The page refuses to be framed (many big sites do), or `src` is misspelt: the build log shows a warning for a missing file |
| Interactive page ignores the site's dark/light switch | Its CSS doesn't style `:root[data-theme="dark"]`. Optional, see above |
| A tag links to a strange address | The tag contains `/`. Use words and spaces only. |
| A translation shows up as a separate post with an **EN**/**中** label | The file names don't match: it must be exactly the original's name plus `.zh` (`bandgap.zh.md` next to `bandgap.md`, `index.zh.md` next to `index.md`) |
| “Originally written in …” has no link | The original isn't published (still a draft, future date) or `original:` names the wrong language |
| Chinese post shows `Analog` and `模拟` as two different tags | Tags were translated. Use the English tags in both versions. |
