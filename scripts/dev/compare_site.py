#!/usr/bin/env python3
"""Compare two builds of the website, for example before and after an update of the site generator.

Usage: python scripts/dev/compare_site.py [--strict] OLD NEW

OLD and NEW are folders with a built site. A page or a heading that is missing in NEW is an error, because
others link to it. All other differences are only shown: titles, text, notes, lists, tables, tabs, code and images.
With --strict they are errors too. Use it if nobody changed the content, for example for a new version of the generator.
"""

import argparse
import difflib
import fnmatch
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

# Differences that are correct, as patterns for the lines of the output, for example "The address /old-page/ is lost"
EXPECTED: list[str] = []
# mkdocs-callouts builds these two kinds of notes with the class of another one
SAME_NOTE = {"important": "tip", "caution": "warning"}
COUNTED = {"ol", "ul", "li", "table", "tr", "td", "pre", "blockquote", "details", "strong", "code"}


class Page(HTMLParser):
    """Collect what a reader sees in the content area of a page."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.title = ""
        self.headings: set[str] = set()
        self.parts: Counter[str] = Counter()
        self.words: list[str] = []
        self.code: list[str] = []
        self.depth = 0  # open <article> elements
        self.skip = ""  # tag of a script, a style or the link sign of a heading, which are no content
        self.in_title = self.in_code = False
        self.feed(path.read_text(encoding="utf-8"))
        if not self.words:
            sys.exit(f"{path} has no content area")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        classes = values.get("class", "").split()
        if tag == "title" and not self.title:
            self.in_title = True
        if not self.depth and not (tag == "article" and "md-content__inner" in classes):
            return
        if tag == "article":
            self.depth += 1
        if not self.skip and (tag in ("script", "style") or "headerlink" in classes):
            self.skip = tag
        if tag == "pre":
            self.in_code = True
            self.code.append("")
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and values.get("id"):
            self.headings.add(values["id"])
        if tag in COUNTED:
            self.parts[tag] += 1
        if tag == "img":
            self.parts[f"image {values.get('src', '').rpartition('/')[2]}"] += 1
        if tag == "a" and values.get("href") and "headerlink" not in classes:
            self.parts[f"link {values['href']}"] += 1
        if "admonition" in classes:
            kind = next((name for name in classes if name != "admonition"), "?")
            self.parts[f"note {SAME_NOTE.get(kind, kind)}"] += 1
        for name in ("tabbed-set", "mermaid"):
            if name in classes:
                self.parts[name] += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if tag == self.skip:
            self.skip = ""
        if tag == "pre":
            self.in_code = False
        if self.depth and tag == "article":
            self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        elif self.depth and not self.skip:
            self.words += data.split()
            if self.in_code:
                self.code[-1] += data


def load(site: Path) -> dict[str, Page]:
    pages = {}
    for path in sorted(site.rglob("index.html")):
        folder = path.parent.relative_to(site).as_posix()
        pages["" if folder == "." else f"{folder}/"] = Page(path)
    if not pages:
        sys.exit(f"{site} has no pages")
    return pages


def compare(old: Page, new: Page) -> list[str]:
    found = []
    if old.title != new.title:
        found.append(f"title: '{old.title}' is now '{new.title}'")
    for part in sorted(old.parts.keys() | new.parts.keys()):
        if old.parts[part] != new.parts[part]:
            found.append(f"{part}: {old.parts[part]} before, {new.parts[part]} now")
    # Compare text without spaces, because the programs break lines at different places
    if "".join(old.words) != "".join(new.words):
        changes = list(difflib.unified_diff(old.words, new.words, lineterm="", n=2))[2:]
        found.append("text: " + " ".join(line.strip() if line[0] == " " else f"[{line}]" for line in changes if line[:2] != "@@"))
    # Spaces matter in a command
    before, now = Counter(map(str.strip, old.code)), Counter(map(str.strip, new.code))
    found += [f"code before: {code!r}" for code in (before - now).elements()]
    found += [f"code now: {code!r}" for code in (now - before).elements()]
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--strict", action="store_true", help="every difference is an error")
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    args = parser.parse_args()

    old, new = load(args.old), load(args.new)
    lost = [name for name in old if name not in new]
    lost += [f"{name}#{heading}" for name in old if name in new for heading in sorted(old[name].headings - new[name].headings)]
    errors = [f"The address /{address} is lost" for address in lost]
    others = [f"/{name}: {text}" for name in old if name in new for text in compare(old[name], new[name])]
    others += [f"/{name}: new page" for name in new if name not in old]
    if args.strict:
        errors, others = errors + others, []
    errors = [line for line in errors if not any(fnmatch.fnmatchcase(line, pattern) for pattern in EXPECTED)]
    for line in others + [f"ERROR: {line}" for line in errors]:
        print(line)
    headings = sum(len(page.headings) for page in old.values())
    print(f"{len(old)} pages and {headings} headings compared: {len(errors)} errors, {len(others)} other differences")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
