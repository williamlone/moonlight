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

Set `draft: false`, choose one or more English categories and tags. Categories and tags are turned into URLs automatically (`Web Design` → `/cat/web-design.html`). Navigation items that point to a term with no posts yet are kept as placeholder pages, so no menu link breaks.

## Before publishing

Replace these placeholders:

- `hello@moonlight.example` in `content/pages/about.md` and `content/pages/privacy.md`
- Author name in `hugo.toml` and sample posts

Deployment notes:

- `static/CNAME` declares `www.williamlong.org`; point that domain's DNS at the GitHub Pages site.
- Keep `baseURL` in `hugo.toml` as the canonical domain root. Do not override it with `/moonlight/`; the build is designed to be served from either location.
- The workflow in `.github/workflows/pages.yml` builds once with Hugo 0.165.0 extended and no `SITE_BASEURL` variable.
- Each successful build also publishes `public/` to the `gh-pages` branch. That branch is what the server pulls; it is a mirror of the generated site, not the Hugo source.

## Mirroring to server104

`/www/wwwroot/williamlong.org` on `server104` is a git clone of the `gh-pages` branch. To update the live site after pushing to `main`:

```bash
ssh server104
cd /www/wwwroot/williamlong.org && git pull
```

One-time setup if the directory is empty:

```bash
ssh server104
git config --global --add safe.directory /www/wwwroot/williamlong.org
cd /www/wwwroot/williamlong.org
git init -b gh-pages
git remote add origin https://github.com/williamlone/moonlight.git
git fetch origin gh-pages
git reset --hard origin/gh-pages
git branch --set-upstream-to=origin/gh-pages gh-pages
chown -R www:www /www/wwwroot/williamlong.org
```

`safe.directory` is needed because the web root is owned by `www` while deployment is done as `root`.
