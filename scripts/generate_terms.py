#!/usr/bin/env python3
"""Build data/terms.json from the English Markdown content.

Why this exists
---------------
The original Chinese site kept a hand-maintained term map generated from
Access databases. The English edition is much simpler: every category and
tag name is slugified automatically (lower case, hyphens), so the map can be
rebuilt from the Markdown front matter with the Python standard library only.

Run from anywhere:

    python scripts/generate_terms.py

The file is consumed by layouts/partials/content-adapter-terms.html, which
creates section-scoped /cat/, /tag/ and paginated archive pages.
"""

import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE_SIZE = 10

# section key -> directory with the Markdown posts (relative to content/)
SECTION_DIRS = {
    "main": "archives",
    "weibo": os.path.join("weibo", "archives"),
    "google": os.path.join("google", "archives"),
    "movie": os.path.join("movie", "archives"),
    "info": os.path.join("info", "archives"),
    "apps": os.path.join("apps", "archives"),
}


def slugify(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or "term"


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_front_matter(path):
    """Minimal YAML front matter reader for the fields we actually use.

    Avoids a PyYAML dependency; handles scalar values and simple
    `- item` lists under categories/tags, which is what archetypes emit.
    """
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}

    data = {}
    current_list = None
    for raw_line in parts[1].splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"^(categories|tags|draft|slug|date|title)\s*:\s*(.*)$", line)
        if match:
            key, value = match.group(1), match.group(2).strip()
            if key in ("categories", "tags"):
                if value.startswith("[") and value.endswith("]"):
                    data[key] = [unquote(v) for v in value[1:-1].split(",") if v.strip()]
                    current_list = None
                elif value:
                    data[key] = [unquote(value)]
                    current_list = None
                else:
                    data[key] = []
                    current_list = key
            elif key == "draft":
                data[key] = value.lower() == "true"
                current_list = None
            else:
                data[key] = unquote(value)
                current_list = None
            continue
        if line.startswith("- ") and current_list:
            data[current_list].append(unquote(line[2:]))
    return data


def collect_section(directory):
    if not os.path.isdir(directory):
        return []

    posts = []
    for filename in os.listdir(directory):
        if not filename.lower().endswith(".md"):
            continue
        path = os.path.join(directory, filename)
        front_matter = parse_front_matter(path)
        if front_matter.get("draft", False):
            continue
        posts.append(front_matter)
    return posts


def build_groups(posts, field):
    mapping = {}
    grouped = {}

    for post in posts:
        names = post.get(field) or []
        if isinstance(names, str):
            names = [names]
        for name in names:
            name = str(name).strip()
            if not name:
                continue
            slug = slugify(name)
            mapping[name] = slug
            group = grouped.setdefault(slug, {"names": set(), "posts": set()})
            group["names"].add(name)
            group["posts"].add(id(post))

    pages = []
    for slug, group in grouped.items():
        names = sorted(group["names"], key=lambda value: (value.lower(), value))
        count = len(group["posts"])
        pages.append(
            {
                "slug": slug,
                "title": names[0],
                "names": names,
                "article_count": count,
                "page_count": max(1, math.ceil(count / PAGE_SIZE)),
            }
        )
    pages.sort(key=lambda item: (-item["article_count"], item["title"].lower()))
    return mapping, pages, [page["title"] for page in pages]


def ensure_nav_terms(result):
    """Create placeholder term pages for nav links that have no posts yet.

    This keeps every menu item resolvable while translations are still in
    progress. Once a post uses the term, the placeholder is merged into the
    generated group.
    """
    sections_path = os.path.join(ROOT, "data", "sections.yaml")
    with open(sections_path, encoding="utf-8") as handle:
        text = handle.read()

    nav_pattern = re.compile(r"\{\s*label:\s*([^,}]+?)\s*,\s*url:\s*([^,}]+?)\s*\}")
    term_pattern = re.compile(r"^/?(?:([a-z]+)/)?(cat|tag)/([a-z0-9-]+)\.html$")

    for label, url in nav_pattern.findall(text):
        match = term_pattern.match(url.strip().strip("'\""))
        if not match:
            continue
        prefix, segment, slug = match.groups()
        key = prefix if prefix in SECTION_DIRS else "main"
        title = label.strip().strip("'\"")
        field = "cats" if segment == "cat" else "tags"
        pages_key = "cat_pages" if segment == "cat" else "tag_pages"
        order_key = "cat_order" if segment == "cat" else "tag_order"
        section = result[key]

        if slug in section[field]:
            continue
        section[field][title] = slug
        section[pages_key].append(
            {
                "slug": slug,
                "title": title,
                "names": [title],
                "article_count": 0,
                "page_count": 1,
            }
        )
        section[pages_key].sort(key=lambda item: (-item["article_count"], item["title"].lower()))
        if title not in section[order_key]:
            section[order_key].append(title)


def main():
    result = {}

    for key, relative_dir in SECTION_DIRS.items():
        posts = collect_section(os.path.join(ROOT, "content", relative_dir))
        cats, cat_pages, cat_order = build_groups(posts, "categories")
        tags, tag_pages, tag_order = build_groups(posts, "tags")
        result[key] = {
            "article_count": len(posts),
            "list_page_count": max(1, math.ceil(len(posts) / PAGE_SIZE)),
            "tags": dict(sorted(tags.items())),
            "tag_pages": tag_pages,
            "tag_order": tag_order,
            "cats": dict(sorted(cats.items())),
            "cat_pages": cat_pages,
            "cat_order": cat_order,
        }

    ensure_nav_terms(result)

    output = os.path.join(ROOT, "data", "terms.json")
    with open(output, "w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    for key, data in result.items():
        print(
            f"{key:7s} {data['article_count']:3d} posts, "
            f"{len(data['cat_pages'])} categories, {len(data['tag_pages'])} tags"
        )
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
