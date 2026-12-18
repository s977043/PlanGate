"""Compare broken internal links in two rendered GitHub Pages trees."""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = "https://s977043.github.io"
PREFIX = "/PlanGate/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.targets = set()
        self.links = set()
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.targets.add(values.get("id"))
        if tag == "a":
            self.targets.add(values.get("name"))
        for key in ("href", "src"):
            if values.get(key):
                self.links.add(values[key])


def broken(root):
    pages = {p.relative_to(root).as_posix(): Page(p) for p in root.rglob("*.html")}
    if "index.html" not in pages:
        raise ValueError("missing Pages index.html")
    failures = set()
    for source, page in pages.items():
        for href in page.links:
            url = urlsplit(urljoin(ORIGIN + PREFIX + source, href))
            if url.hostname != "s977043.github.io":
                continue
            path = unquote(url.path)
            if path == PREFIX.rstrip("/"):
                path = PREFIX
            if not path.startswith(PREFIX) or ".." in path.split("/"):
                failures.add((source, href, "outside /PlanGate/"))
                continue
            target = path[len(PREFIX):].lstrip("/")
            if (root / target).is_dir():
                target += ("/" if target and not target.endswith("/") else "") + "index.html"
            if not (root / target).is_file():
                failures.add((source, href, "missing file"))
            elif target in pages and url.fragment and unquote(url.fragment) not in pages[target].targets:
                failures.add((source, href, "missing anchor"))
    return failures


if __name__ == "__main__":
    before, after = map(broken, map(Path, sys.argv[1:]))
    print(f"existing warnings: {len(before & after)}, fixed: {len(before - after)}, new: {len(after - before)}")
    for problem in sorted(before & after)[:10]:
        print("existing:", repr(problem))
    for problem in sorted(after - before):
        print("new:", repr(problem))
    sys.exit(bool(after - before))
