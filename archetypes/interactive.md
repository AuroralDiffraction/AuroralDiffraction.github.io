---
title: "{{ replace .File.ContentBaseName "-" " " | title }}"
date: {{ .Date }}
draft: true             # set to false (or delete this line) to publish
description: ""         # one-line summary shown in lists, search and link previews
tags: []
html: "page.html"       # the HTML file in this folder to show; put it next to this index.md
fullpage: true          # full page under the site header; false = framed inside the post layout
# original: en          # on a translation (index.zh.md): language of the original
# height: 900           # fixed height in px, or "screen" to fill the window; leave out to grow to fit
---

<!-- Optional: anything written here (Markdown) appears below the interactive page,
     e.g. notes, a download link, or references with [@key] citations. Leave empty for none. -->
