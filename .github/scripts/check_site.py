#!/usr/bin/env python3
"""Checks that the site can be deployed. Run it from anywhere: python3 .github/scripts/check_site.py

--built DIR instead checks that a GitHub Pages build in DIR contains every site file unchanged.
"""
import argparse
import filecmp
import hashlib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
FOLDERS = ("artifacts", "icons", "images", "script", "style")
VOID = {"base", "br", "hr", "img", "input", "link", "meta"}
MAX_FILE = 100 * 1024 ** 2  # GitHub rejects larger files
MAX_SITE = 1024 ** 3  # GitHub Pages limit for a published site


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.open_tags, self.ids, self.links, self.errors = [], set(), [], []
        self.noindex = False
        self.rows, self.row, self.in_code = [], None, False
        self.feed(text)
        self.close()
        self.errors += [f"<{tag}> is never closed" for tag in self.open_tags]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in VOID:
            self.open_tags.append(tag)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        self.links += [attrs[name] for name in ("href", "src") if attrs.get(name) and tag != "base"]
        if tag == "meta" and attrs.get("name") == "robots" and "noindex" in attrs.get("content", ""):
            self.noindex = True
        if tag == "li" and attrs.get("class") == "file":
            self.row = {"jar": None, "md5": ""}
            self.rows.append(self.row)
        if self.row is not None:
            self.in_code = self.in_code or tag == "code"
            if tag == "a" and "download" in attrs:
                self.row["jar"] = attrs.get("href")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        opened = self.open_tags.pop() if self.open_tags else None
        if opened != tag:
            self.errors.append(f"line {self.getpos()[0]}: </{tag}> does not match <{opened}>")
        if tag == "code":
            self.in_code = False
        if tag == "li":
            self.row = None

    def handle_data(self, data):
        if self.row is not None and self.in_code:
            self.row["md5"] += data.strip()


def site_files():
    files = set(ROOT.glob("*.html"))
    for folder in FOLDERS:
        files.update(p for p in (ROOT / folder).rglob("*") if p.is_file() and p.name != ".DS_Store")
    return {p.relative_to(ROOT).as_posix() for p in files}


def check_source(files):
    errors = [f"{name} is missing" for name in ("index.html", "404.html") if name not in files]
    pages = {name: Page((ROOT / name).read_text("utf-8")) for name in sorted(files) if name.endswith(".html")}
    listed = set()

    for name, page in pages.items():
        errors += [f"{name}: {error}" for error in page.errors]
        if not page.noindex:
            errors.append(f"{name}: the noindex tag is missing")
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = unquote(url.path) or name
            if target not in files:  # exact comparison: GitHub Pages is case-sensitive
                errors.append(f"{name}: {link} does not exist")
            elif url.fragment and target in pages and url.fragment not in pages[target].ids:
                errors.append(f"{name}: {link} points to a missing section")
        for row in page.rows:
            jar = unquote(row["jar"] or "")
            if jar not in files:
                continue  # a link to Modrinth or Spigot, or already reported above
            listed.add(jar)
            actual = hashlib.md5((ROOT / jar).read_bytes()).hexdigest()
            if row["md5"] != actual:
                errors.append(f"{name}: MD5 of {jar} is {actual}, the page says {row['md5'] or 'nothing'}")

    errors += [f"{jar} is not listed on any page" for jar in sorted(files - listed) if jar.startswith("artifacts/")]

    sizes = {name: (ROOT / name).stat().st_size for name in files}
    errors += [f"{name} is larger than 100 MB" for name, size in sorted(sizes.items()) if size > MAX_FILE]
    if sum(sizes.values()) > MAX_SITE:
        errors.append("the site is larger than the 1 GB GitHub Pages limit")
    return errors, f"{len(pages)} pages and {len(listed)} archived files are fine"


def check_built(files, built):
    errors = []
    for name in sorted(files):
        if not (built / name).is_file():
            errors.append(f"{name} is missing from the build")
        elif not filecmp.cmp(ROOT / name, built / name, shallow=False):
            errors.append(f"{name} was changed by the build")
    return errors, f"all {len(files)} files are in the build"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--built", type=Path)
    args = parser.parse_args()
    files = site_files()
    errors, summary = check_built(files, args.built) if args.built else check_source(files)
    for error in errors:
        print(f"::error::{error}")
    if errors:
        sys.exit(f"{len(errors)} problem(s) found")
    print(f"OK: {summary}")


if __name__ == "__main__":
    main()
