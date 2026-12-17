"""Check every relative link in the portfolio's Markdown and HTML files.

A link that points at a missing file, or at a heading anchor that no longer
exists, is a broken promise to the reader; this script finds both. It walks
every tracked and untracked (but not ignored) .md and .html file, resolves
each relative link against the file that holds it, and, for links into a
Markdown file, checks the anchor against GitHub's heading slugs.

Run from the repo root:
    python3 06-check_links.py              relative links and anchors only
    python3 06-check_links.py --external   also request every http(s) link

The exit code is 0 when every link resolves and 1 otherwise. Links inside
code blocks and inline code are ignored, since they are examples rather than
navigation.
"""

import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BT = chr(96)

MD_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_AUTO = re.compile(r"<(https?://[^>\s]+)>")
HTML_LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)


def repo_files():
    out = subprocess.check_output(
        ["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT
    ).decode()
    return [ROOT / f for f in out.splitlines() if f]


def strip_code(text):
    fence = BT * 3
    text = re.sub(re.escape(fence) + r".*?" + re.escape(fence), "", text, flags=re.S)
    return re.sub(BT + r"[^" + BT + r"\n]*" + BT, "", text)


def slug(heading):
    h = heading.strip().lower()
    h = re.sub(r"<[^>]+>", "", h)
    h = h.replace("*", "").replace(BT, "")
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def anchors(md_path, cache={}):
    if md_path not in cache:
        seen = {}
        found = set()
        for line in strip_code(md_path.read_text(encoding="utf-8")).splitlines():
            m = re.match(r"^#{1,6}\s+(.*)$", line)
            if not m:
                continue
            s = slug(m.group(1))
            n = seen.get(s, 0)
            found.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
        cache[md_path] = found
    return cache[md_path]


def html_ids(path, cache={}):
    if path not in cache:
        cache[path] = set(re.findall(r"""id\s*=\s*["']([^"']+)["']""", path.read_text(encoding="utf-8")))
    return cache[path]


def check_external(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "link-check"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status < 400
    except Exception:
        return False


def main():
    external = "--external" in sys.argv
    broken, checked, ext = [], 0, set()
    for f in repo_files():
        if f.suffix not in (".md", ".html") or not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        if f.suffix == ".md":
            body = strip_code(text)
            links = MD_LINK.findall(body) + MD_AUTO.findall(body) + HTML_LINK.findall(body)
        else:
            body = re.sub(r"(?is)<script.*?<\/script>", "", text)
            links = HTML_LINK.findall(body)
        for link in links:
            if "{" in link or link.startswith(("mailto:", "data:", "javascript:")):
                continue
            checked += 1
            if link.startswith(("http://", "https://")):
                ext.add(link)
                continue
            target, _, frag = link.partition("#")
            dest = (f.parent / urllib.parse.unquote(target)).resolve() if target else f
            rel = f.relative_to(ROOT)
            if not dest.exists():
                broken.append(f"{rel}: missing file {link}")
                continue
            if frag:
                if dest.suffix == ".md" and frag not in anchors(dest):
                    broken.append(f"{rel}: missing anchor {link}")
                elif dest.suffix == ".html" and frag not in html_ids(dest):
                    broken.append(f"{rel}: missing anchor {link}")
    if external:
        for url in sorted(ext):
            if not check_external(url):
                broken.append(f"external link failed: {url}")
    print(f"checked {checked} links ({len(ext)} distinct external, {'requested' if external else 'not requested'})")
    for b in broken:
        print("BROKEN", b)
    print("OK" if not broken else f"{len(broken)} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
