import datetime
import html
import json
import os
import shutil
import sys

MANIFEST_PATH = "drafts/manifest.json"
BLOG_INDEX_PATH = "blog/index.html"
SITEMAP_PATH = "sitemap.xml"
CARD_MARKER = '<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 24px;">'


def build_card(item: dict) -> str:
    slug = item["slug"]
    title = html.escape(item.get("title", slug))
    category = html.escape(item.get("category", "Guide"))
    read_time = html.escape(item.get("readTime", "5 min read"))
    description = html.escape(item.get("description", ""))
    return (
        f"\n            <!-- Article: {title} -->\n"
        '            <article style="background: var(--surface); border: 1px solid var(--border); '
        'border-radius: var(--radius); padding: 28px; display: flex; flex-direction: column; '
        'justify-content: space-between;">\n'
        "                <div>\n"
        '                    <div style="display: flex; align-items: center; '
        'justify-content: space-between; margin-bottom: 14px;">\n'
        f'                        <span class="feature-tag" style="margin-bottom: 0;">{category}</span>\n'
        f'                        <span style="font-size: 12px; font-family: \'JetBrains Mono\', monospace; '
        f'color: var(--text-muted);">{read_time}</span>\n'
        "                    </div>\n"
        '                    <h2 style="font-size: 18.5px; font-weight: 700; color: var(--text); '
        'line-height: 1.35; margin-bottom: 12px; letter-spacing: -0.01em;">\n'
        f'                        <a href="{slug}.html" style="color: var(--text);">{title}</a>\n'
        "                    </h2>\n"
        '                    <p style="font-size: 14px; color: var(--text-muted); line-height: 1.6; '
        'margin-bottom: 20px;">\n'
        f"                        {description}\n"
        "                    </p>\n"
        "                </div>\n"
        f'                <a href="{slug}.html" style="font-size: 13.5px; font-weight: 600; '
        'color: var(--accent-text); display: inline-flex; align-items: center; gap: 6px;">\n'
        "                    Read Article</a>\n"
        "            </article>"
    )


def main() -> int:
    if not os.path.exists(MANIFEST_PATH):
        print("No drafts/manifest.json found. Exiting.")
        return 0

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f)

    today = datetime.date.today().isoformat()
    published = []

    for item in entries:
        slug = item.get("slug")
        pub_date = item.get("publishDate", "9999-12-31")
        approved = item.get("approved") is True

        if not approved or pub_date > today:
            continue

        src = f"drafts/scheduled/{slug}.html"
        dst = f"blog/{slug}.html"

        if os.path.exists(dst):
            print(f"SKIP duplicate: {dst} already exists")
            continue
        if not os.path.exists(src):
            print(f"ERROR missing draft: {src}", file=sys.stderr)
            return 1

        shutil.copyfile(src, dst)

        with open(BLOG_INDEX_PATH, "r", encoding="utf-8") as f:
            idx = f.read()
        if f'href="{slug}.html"' not in idx and CARD_MARKER in idx:
            idx = idx.replace(CARD_MARKER, CARD_MARKER + build_card(item), 1)
            with open(BLOG_INDEX_PATH, "w", encoding="utf-8") as f:
                f.write(idx)

        with open(SITEMAP_PATH, "r", encoding="utf-8") as f:
            sm = f.read()
        loc = f"https://focusport.in/blog/{slug}.html"
        if loc not in sm:
            entry = (
                f"\n  <url>\n"
                f"    <loc>{loc}</loc>\n"
                f"    <lastmod>{today}</lastmod>\n"
                f"    <changefreq>monthly</changefreq>\n"
                f"    <priority>0.8</priority>\n"
                f"  </url>\n"
            )
            sm = sm.replace("</urlset>", entry + "</urlset>", 1)
            with open(SITEMAP_PATH, "w", encoding="utf-8") as f:
                f.write(sm)

        published.append(slug)
        print(f"PUBLISHED: {dst}")

    if not published:
        print("No approved articles due today.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
