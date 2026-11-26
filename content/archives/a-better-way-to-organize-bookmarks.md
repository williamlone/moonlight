---
title: "A Better Way to Organize Bookmarks"
date: 2026-11-12T14:05:00-05:00
draft: false
categories:
  - Software
tags:
  - Productivity
  - Open Source
description: "Folders are fine. A small text file is better."
---

I kept every interesting link in a bookmark manager for years. The collection grew, the folders multiplied, and I stopped finding anything.

The replacement is deliberately low-tech: one Markdown file, one heading per topic, one line per link with a sentence about why it matters.

```markdown
## Search
- [A field guide to relevance](https://example.com/relevance) — clear explanation of ranking signals.
```

Three reasons this works:

- It is plain text, so it survives every app migration.
- Writing the one-line note forces me to decide whether the link is worth keeping.
- Searching a text file with `grep` is faster than clicking through folders.

Tools come and go. A habit that fits in a text editor tends to stick around.
