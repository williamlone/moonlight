# Moonlight Blog (English edition)

A Hugo framework for the English version of the Chinese *Yueguang / Moonlight* blog. It keeps the original six-section structure but uses a clean, US-style design: responsive layout, system fonts, card-based listings, accessible navigation, dark mode, and English metadata throughout.

Article translation is still in progress, so the content directory contains a small set of sample posts.

## Quick start

```powershell
# build (portable: one output works at / and /moonlight/)
hugo --cleanDestinationDir

# local preview
hugo server
```

Open <http://localhost:1313/>. `relativeURLs = true` in `hugo.toml` makes internal links and assets page-relative, so the same `public/` directory can be served from the domain root or from a GitHub Pages subpath.

## Structure

```
content/
  _content.gotmpl        # generates main-site category/tag/pagination pages
  archives/              # main blog posts
  {weibo,google,movie,info,apps}/archives/   # the other five sections
  pages/                 # About and Privacy (custom /about/ and /privacy/ URLs)
data/
  sections.yaml          # section names, subtitles and navigation labels
  search.yaml            # search engine for the sidebar box
layouts/                 # custom templates (no external theme)
static/theme/            # style.css and app.js
static/CNAME             # custom domain for GitHub Pages
```

Each section has its own `_content.gotmpl`, so `/cat/`, `/tag/` and paginated archive pages stay scoped to that section instead of using Hugo's global taxonomies. `layouts/partials/terms-data.html` builds the category/tag data from the Markdown front matter at build time, so no generated data file is needed.

## Adding a post

```powershell
hugo new archives/my-new-post.md
```

Set `draft: false`, choose one or more English categories and tags. Categories and tags keep their original letter case in URLs (`Web Design` → `/cat/Web-Design.html`). Navigation items that point to a term with no posts yet are kept as placeholder pages, so no menu link breaks.

## Before publishing

Replace these placeholders:

- `hello@moonlight.example` in `content/pages/about.md` and `content/pages/privacy.md`
- Author name in `hugo.toml` and sample posts

Deployment notes:

- `static/CNAME` declares `www.williamlong.org`; point that domain's DNS at the GitHub Pages site.
- Keep `baseURL` in `hugo.toml` as the canonical domain root. Do not override it with `/moonlight/`; the build is designed to be served from either location.
- The workflow in `.github/workflows/pages.yml` builds once with Hugo 0.165.0 extended and no `SITE_BASEURL` variable.
- Each successful build also publishes `public/` to the `gh-pages` branch. This branch is a mirror of the generated site rather than the Hugo source, so it can be checked out directly as a static web root.

## Mirroring the generated site

To mirror the generated site on another host, check out the `gh-pages` branch into the web root. Once it is set up with `origin/gh-pages` as its upstream, refresh the mirror with:

```bash
cd <web-root> && git pull
```

If the web root is owned by a different user than the one running the update, add that directory to Git's `safe.directory` list first.
