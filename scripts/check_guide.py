#!/usr/bin/env python3
"""Check that the guide still matches the Unraid templates and current releases.

Usage: python scripts/check_guide.py [--site site] [--site-only] [--templates-ref main]
       python scripts/check_guide.py --live <commit>

The checks cover problems that broke the guide in the past: renamed containers,
dead links to templates and icons, a database path that the database rejects,
and new major versions of Immich or PhotoMigrator.
"""

import argparse
import html
import json
import os
import re
import sys
import textwrap
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RAW = "https://raw.githubusercontent.com"
TEMPLATES = f"{RAW}/rorar/unraid-templates"
UBLOCK = f"{RAW}/uBlockOrigin/uAssets/master/filters/filters-general.txt"
GUIDE = f"{RAW}/rorar/immich-unraid-manual/main/"
LIVE = "https://rorar.github.io/immich-unraid-manual/"
# Pages and headings that forum posts and issues link to. Links in the templates, README.md and scripts are found automatically.
LINKED_ELSEWHERE = {
    "create-docker-network/",
    "setup-immich-server/",
    "unraid-create-immich-shares/",
    "faq/#q-why-does-a-container-fail-with-an-etclocaltime-error",
    "faq/#q-do-i-need-to-set-ports-while-using-immich_internal",
}
# Template variables that contain the name of another container
HOST_VARIABLES = {"DB_HOSTNAME", "DB_HOST", "REDIS_HOSTNAME", "IMMICH_URL"}
# Immich looks up this name by default, without a template variable
DEFAULT_HOSTS = {"immich-machine-learning"}
# Pages that install a container, with the start of the template file names they cover
INSTALL_PAGES = {
    "setup-postgresql.md": "immich-postgres",
    "setup-valkey.md": "immich-valkey",
    "setup-machine-learning.md": "immich-machine-learning",
    "setup-immich-server.md": "immich-server",
    "google-takeout-import-with-photomigrator.md": "photomigrator",
    "immich-power-tools.md": "immich-power-tools",
}
STORE_TAB = "Option A: Community Apps"
TERMINAL_TAB = "Option B: Terminal"

errors: list[str] = []


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "guide-check"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        request.add_header("Authorization", f"Bearer {token}")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except OSError as error:
            # Try again if the server or the connection has a short problem, but not if the file is missing
            if attempt == 3 or getattr(error, "code", 500) < 500:
                raise
            time.sleep(5 * (attempt + 1))


def latest_release(repo: str) -> str:
    return json.loads(fetch(f"https://api.github.com/repos/{repo}/releases/latest"))["tag_name"]


def major(version: str) -> int:
    return int(re.search(r"\d+", version)[0])


def load_linked_files(docs: str, ref: str) -> dict[str, ET.Element]:
    """Open every raw GitHub link in the guide and return the templates."""
    templates = {}
    for url in sorted(set(re.findall(rf"{re.escape(RAW)}/[^\s)`>\"]+", docs))):
        if url.startswith(GUIDE):
            # Files of this repository: check the local copy, because a new file is not on main yet
            if not Path(url.removeprefix(GUIDE)).is_file():
                errors.append(f"Dead link to a file of this repository: {url}")
            continue
        try:
            content = fetch(url.replace(f"{TEMPLATES}/main/", f"{TEMPLATES}/{ref}/"))
        except urllib.error.HTTPError as error:
            errors.append(f"Dead link (HTTP {error.code}): {url}")
            continue
        if url.startswith(TEMPLATES) and url.endswith(".xml"):
            templates[url.rsplit("/", 1)[1]] = ET.fromstring(content)
    return templates


def check_container_names(docs: str, templates: dict[str, ET.Element]) -> None:
    """Every host name in a template must be a name that the reader really uses."""
    documented = set(re.findall(r"\*\*Name:\*\* `([^`]+)`", docs))
    names = documented | {template.findtext("Name") for template in templates.values()}
    needed = {host: "the Immich server" for host in DEFAULT_HOSTS}
    for file, template in templates.items():
        for config in template.findall("Config"):
            if config.get("Target") in HOST_VARIABLES:
                value = config.text or config.get("Default") or ""
                host = urllib.parse.urlsplit(value).hostname if "://" in value else value
                needed[host] = f"{file} ({config.get('Target')})"
    for host, user in sorted(needed.items()):
        if host not in names:
            errors.append(
                f"Container name '{host}' is needed by {user}, but no template creates it "
                "and no page tells the reader to set it"
            )


def check_field_names(docs: str, templates: dict[str, ET.Element]) -> None:
    """Bold names such as **DB_PORT** are fields that readers look for in the Unraid form."""
    fields = {c.get(key) for t in templates.values() for c in t.findall("Config") for key in ("Name", "Target")}
    for name in sorted(set(re.findall(r"\*\*([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+):?\*\*", docs)) - fields):
        errors.append(f"The guide names the field {name}, but no template has it")


def check_template_names(page: str, templates: dict[str, ET.Element]) -> None:
    """The table on the download page must use the names that the app store shows."""
    names = {template.findtext("Name") for template in templates.values()}
    for name in sorted(set(re.findall(r"^\| [^|`]+ \| `((?:immich|photomigrator)[a-z-]*)`", page, re.MULTILINE)) - names):
        errors.append(f"The guide names the template {name}, but no linked template has this name")


def check_install_tabs(docs: Path, templates: dict[str, ET.Element]) -> None:
    """Each install page must cover both ways to get a template, with the name that Unraid shows there."""
    for file in templates:
        if not file.startswith(tuple(INSTALL_PAGES.values())):
            errors.append(f"The guide links to {file}, but no install page covers it")
    for name, prefix in INSTALL_PAGES.items():
        text = (docs / name).read_text(encoding="utf-8")
        tabs = dict(re.findall(r'^=== "([^"]+)"\n((?:\n| {4}.*\n)+)', text, re.MULTILINE))
        for label in (STORE_TAB, TERMINAL_TAB):
            if label not in tabs:
                errors.append(f"{name} has no tab '{label}'")
            elif "`Custom : immich_internal`" not in tabs[label]:
                errors.append(f"{name} does not tell the reader to check the network in the tab '{label}'")
        for file, template in templates.items():
            if not file.startswith(prefix):
                continue
            # The store shows the name inside the template, the template list shows the file name
            for label, shown in ((STORE_TAB, template.findtext("Name")), (TERMINAL_TAB, file.removesuffix(".xml"))):
                if label in tabs and f"`{shown}`" not in tabs[label]:
                    errors.append(f"{name} does not name the template '{shown}' in the tab '{label}'")


def check_buttons(docs: Path) -> None:
    """Show a button as an image if the guide has an image of it."""
    pages = {path: path.read_text(encoding="utf-8") for path in sorted(docs.glob("*.md"))}
    buttons = {name for text in pages.values() for name in re.findall(r"!\[([^\]]+)\]\([^)]+\)\{: \.inline-button", text)}
    for path, text in pages.items():
        for number, line in enumerate(text.splitlines(), 1):
            # A name after an arrow is a menu item, for example Settings -> Docker
            for name in re.findall(r"(?<!\u2192 )\*\*([^*]+)\*\*", line):
                if name in buttons:
                    errors.append(f"{path}:{number} shows the button '{name}' as text, but there is an image of it")


def check_downloads(docs: Path) -> None:
    """Without -N, wget keeps an older template and saves the new one as .xml.1."""
    for path in sorted(docs.glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.search(r"^\s*wget .*/dockerMan/templates/", line) and " -N " not in line:
                errors.append(f"{path}: this download does not replace an older template, add -N: {line.strip()[:120]}")


def check_copy_commands(docs: Path) -> None:
    """uBlock Origin blocks the copy button for commands that look like an attack, such as 'wget ... | bash'."""
    rule = re.search(
        r"^\*,.*?prevent-clipboard-write, /(.+)/msi, domAlert.*?excludeMatches, /(.+)/i\)", fetch(UBLOCK).decode(), re.MULTILINE
    )
    if not rule:
        print("NOTE: The clipboard rule of uBlock Origin was not found, so the copy buttons were not checked")
        return
    blocked, allowed = re.compile(rule[1], re.M | re.S | re.I), re.compile(rule[2], re.I)
    for path in sorted(docs.glob("*.md")):
        for block in re.finditer(r"^( *)```\w*\n(.*?)^\1```", path.read_text(encoding="utf-8"), re.M | re.S):
            command = textwrap.dedent(block[2]).strip()
            if blocked.search(command) and not allowed.search(command):
                errors.append(f"{path}: uBlock Origin blocks the copy button for this command: {command[:120]}")


def check_database(templates: dict[str, ET.Element], immich: str) -> None:
    compose = fetch(f"{RAW}/immich-app/immich/{immich}/docker/docker-compose.yml").decode()
    expected = re.search(r"image: (ghcr\.io/immich-app/postgres:[^\s@]+)", compose)[1]
    template = templates.get("immich-postgres-official.xml")
    if template is None:
        return
    image = template.findtext("Repository")
    if image != expected:
        errors.append(f"Database image is {image}, but Immich {immich} uses {expected}")
    for config in template.findall("Config"):
        path = config.text or config.get("Default") or ""
        if config.get("Target") == "/var/lib/postgresql" and path.startswith("/mnt/user/"):
            errors.append(f"Database path {path} is on a user share, where the database does not start")


def check_version(name: str, pattern: str, docs: str, latest: str) -> None:
    match = re.search(pattern, docs)
    if not match:
        errors.append(f"The guide does not name a tested {name} version")
    elif major(match[1]) != major(latest):
        errors.append(f"The guide was tested with {name} {match[1]}, but {latest} is available")
    else:
        print(f"{name}: tested with {match[1]}, latest is {latest}")


def guide_links(text: str) -> set[str]:
    """Return the pages and headings of this guide that a text links to."""
    return {link.rstrip(".,;:") for link in re.findall(rf"{re.escape(LIVE)}([^\s\"'<>()|`*]*)", text)}


def check_nav(docs: Path) -> None:
    """Zensical does not report a menu entry without a page, and no program reports a page without a menu entry."""
    nav = re.search(r"^nav:\n((?:[ #-].*(?:\n|\Z)|\n)+)", Path("mkdocs.yml").read_text(encoding="utf-8"), re.MULTILINE)
    entries = set(re.findall(r"^ *- (?:.*: +)?[\"']?([^\"':#]+\.md)[\"']?\s*(?:#.*)?$", nav[1] if nav else "", re.MULTILINE))
    pages = {str(path.relative_to(docs)) for path in docs.rglob("*.md")}
    for page in sorted(entries - pages):
        errors.append(f"The menu links to {page}, but this page does not exist")
    for page in sorted(pages - entries):
        errors.append(f"{page} is not in the menu (nav in mkdocs.yml)")


def check_site(site: Path, docs: Path, required: set[str]) -> None:
    """Check the built pages: addresses, links, images, scripts, the IP field, diagrams and the search."""
    root = site.resolve()
    pages = {path.parent.resolve(): path.read_text(encoding="utf-8") for path in site.rglob("index.html")}
    ids = {folder: set(re.findall(r'\sid="([^"]+)"', text)) for folder, text in pages.items()}
    for name in ("404.html", "sitemap.xml"):
        if not (site / name).is_file():
            errors.append(f"The site has no {name}")
    for link in sorted(required):
        address, _, anchor = link.partition("#")
        folder = (root / address).resolve()
        if folder not in pages and not folder.is_file():
            errors.append(f"Others link to the page '{address}', but the site does not have it")
        elif anchor and anchor not in ids.get(folder, ()):
            errors.append(f"Others link to the heading '{link}', but the page does not have it")
    for path in sorted(docs.rglob("*.md")):
        name = path.relative_to(docs).with_suffix("")
        folder = root / (name.parent if name.name == "index" else name)
        if folder not in pages:
            errors.append(f"The site has no page for {path}")
        elif "```mermaid" in path.read_text(encoding="utf-8") and 'class="mermaid"' not in pages[folder]:
            errors.append(f"The diagram of {path} is missing in the built page")
    for folder, text in pages.items():
        page = folder.relative_to(root)
        if 'id="ip-input"' not in text:
            errors.append(f"Page '{page}' has no field for the IP address")
        for link in map(html.unescape, re.findall(r'<a [^>]*?href="([^"]+)"', text)):
            parts = urllib.parse.urlsplit(link)
            if parts.scheme or parts.netloc:
                continue
            linked = (folder / urllib.parse.unquote(parts.path)).resolve()
            if linked not in pages and not linked.is_file():
                errors.append(f"Page '{page}' links to a missing page: {link}")
            elif parts.fragment and linked in ids and urllib.parse.unquote(parts.fragment) not in ids[linked]:
                errors.append(f"Page '{page}' links to a missing heading: {link}")
        files = re.findall(r'<(?:img|script) [^>]*?src="([^"]+)"', text) + re.findall(r'<link [^>]*?href="([^"]+\.css(?:\?[^"]*)?)"', text)
        # Badges are images from another server, but nothing else may be: it would see the address of every reader
        others = re.findall(r'<script [^>]*?src="((?:https?:)?//[^"]+)"', text)
        others += re.findall(r'<link (?=[^>]*rel="(?:stylesheet|preconnect|preload)")[^>]*?href="((?:https?:)?//[^"]+)"', text)
        for source in others:
            errors.append(f"Page '{page}' loads a file from another server: {source}")
        if 'class="mermaid"' in text:
            check_mermaid(site, str(page), text)
        for source in map(html.unescape, files):
            parts = urllib.parse.urlsplit(source)
            if not parts.netloc and parts.scheme != "data" and not (folder / urllib.parse.unquote(parts.path)).exists():
                errors.append(f"Page '{page}' uses a missing file: {source}")
    for path in site.glob("stylesheets/*.css"):
        for source in re.findall(r'url\("([^"]+)"\)', path.read_text(encoding="utf-8")):
            if not (path.parent / source).is_file():
                errors.append(f"{path.name} uses a missing file: {source}")
    check_search(site, {str(folder.relative_to(root)) for folder in pages})


def check_mermaid(site: Path, page: str, text: str) -> None:
    """The theme needs a certain major version of Mermaid. Without our own copy, it loads that version from another server."""
    own = re.search(r'src="[^"]*/mermaid-tiny-(\d+)[\d.]*\.js"', text)
    bundles = "".join(path.read_text(encoding="utf-8") for path in site.glob("assets/javascripts/bundle*.js"))
    needed = re.search(r"/mermaid@(\d+)", bundles)
    if not own:
        errors.append(f"Page '{page}' has a diagram, but does not load Mermaid from this website")
    elif not needed or needed[1] != own[1]:
        errors.append(f"This website has Mermaid {own[1]}, but the theme needs {needed[1] if needed else 'an unknown version'}")


def check_search(site: Path, pages: set[str]) -> None:
    """Every page must be in the search index."""
    # Zensical and MkDocs use different places and names
    for file, key in ((site / "search.json", "items"), (site / "search/search_index.json", "docs")):
        if file.is_file():
            entries = json.loads(file.read_text(encoding="utf-8"))[key]
            found = {entry["location"].partition("#")[0].rstrip("/") or "." for entry in entries}
            for page in sorted(pages - found):
                errors.append(f"The search does not know the page '{page}'")
            return
    errors.append("The site has no search index")


def check_content(docs_dir: Path, ref: str) -> dict[str, ET.Element]:
    """Compare the text of the guide with the templates and the current releases."""
    docs = "\n".join(path.read_text(encoding="utf-8") for path in sorted(docs_dir.glob("*.md")))
    immich = latest_release("immich-app/immich")
    templates = load_linked_files(docs, ref)
    check_container_names(docs, templates)
    check_field_names(docs, templates)
    check_template_names((docs_dir / "download-docker-templates.md").read_text(encoding="utf-8"), templates)
    check_install_tabs(docs_dir, templates)
    check_buttons(docs_dir)
    check_copy_commands(docs_dir)
    check_downloads(docs_dir)
    check_database(templates, immich)
    check_version("Immich", r"Immich-(v\d+[\d.]*)", docs, immich)
    check_version("PhotoMigrator", r"PhotoMigrator (\d+[\d.]*\d)", docs, latest_release("jaimetur/PhotoMigrator"))
    return templates


def check_live(required: set[str], commit: str) -> None:
    """Check that the website shows this version, and that all addresses that others link to work."""
    # A new version needs some seconds to reach all servers, and GitHub can keep an old answer for 10 minutes
    for _ in range(22):
        try:
            if fetch(f"{LIVE}version.txt").decode().strip() == commit:
                break
        except OSError:
            pass
        time.sleep(30)
    else:
        errors.append(f"The website does not show the version {commit}")
    for link in sorted(required):
        address, _, anchor = link.partition("#")
        try:
            text = fetch(f"{LIVE}{address}").decode()
        except OSError as error:
            errors.append(f"The page '{address}' does not open: {error}")
            continue
        if anchor and f'id="{anchor}"' not in text:
            errors.append(f"Others link to the heading '{link}', but the live page does not have it")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--docs", type=Path, default=Path("docs"))
    parser.add_argument("--site", type=Path, help="folder with the built site")
    parser.add_argument("--site-only", action="store_true", help="check only the built site, without a network connection")
    parser.add_argument("--live", metavar="COMMIT", help="check only the live website, which must show this version")
    parser.add_argument("--templates-ref", default="main", help="branch or commit of rorar/unraid-templates")
    args = parser.parse_args()
    if args.site_only and not args.site:
        parser.error("--site-only needs --site")

    required = set(LINKED_ELSEWHERE)
    for path in (Path("README.md"), *sorted(Path("scripts").rglob("*.sh"))):
        required |= guide_links(path.read_text(encoding="utf-8"))
    summary = "Site checked"
    if args.live:
        check_live(required, args.live)
    else:
        check_nav(args.docs)
    if not args.site_only and not args.live:
        templates = check_content(args.docs, args.templates_ref)
        required |= {link for template in templates.values() for link in guide_links(html.unescape(ET.tostring(template, "unicode")))}
        summary = f"{len(templates)} templates checked"
    if args.site:
        check_site(args.site, args.docs, required)

    for error in errors:
        print(f"::error::{error}" if os.environ.get("GITHUB_ACTIONS") else f"ERROR: {error}")
    print(f"{summary}, {len(errors)} problems found")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
