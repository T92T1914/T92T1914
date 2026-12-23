"""Check that every image has alt text that says something.

An image in README.md fails when its alt text is missing, empty or only its file name.
With --kit, the same rule applies to a LinkedIn posts file, where each line that names
an image must be followed by a line that starts with "Alt text:" before the next image
or heading.

--check   read README.md, and the posts file when --kit names one

Exit codes: 0 every image has alt text, 1 at least one does not. The script only reads.
"""

import argparse
import html.parser
from pathlib import Path
import posixpath
import re
import sys
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src><[^>]*>|[^)\s]+)")
REFERENCE = re.compile(r"!\[(?P<alt>[^\]]*)\]\[(?P<label>[^\]]*)\]")
DEFINITION = re.compile(r"(?m)^ {0,3}\[(?P<label>[^\]]+)\]:\s*(?P<src>\S+)")
KIT_IMAGE = re.compile(r"^Image:\s*`(?P<src>[^`]+)`")
IMAGE_FILE = re.compile(r"[\w./-]+\.(?:png|jpe?g|gif|webp|svg)\b", re.IGNORECASE)
ALT_LINE = "Alt text:"


class _Images(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            attrs = dict(attrs)
            self.found.append((attrs.get("src") or "", attrs.get("alt") or ""))


def bare(words):
    """Drop the quoting and emphasis marks and the closing period around a name."""
    return words.replace("\\", "").strip().strip("`*_\"'. ").lower()


def says_nothing(src, alt):
    """True when alt is empty or is only the file name, with or without its ending."""
    path = urllib.parse.unquote(re.split(r"[?#]", src.strip("<>"), maxsplit=1)[0])
    name = posixpath.basename(path)
    words = bare(alt)
    return not words or words in {bare(name), bare(posixpath.splitext(name)[0]), bare(path)}


def readme_images(text):
    """Return (src, alt) for every image outside code blocks and code spans."""
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    text = re.sub(r"`[^`\n]*`", "", text)
    parser = _Images()
    parser.feed(text)
    parser.close()
    found = parser.found + [(m.group("src"), m.group("alt")) for m in MARKDOWN.finditer(text)]
    targets = {m.group("label").lower(): m.group("src") for m in DEFINITION.finditer(text)}
    for m in REFERENCE.finditer(text):
        label = (m.group("label") or m.group("alt")).lower()
        found.append((targets.get(label, label), m.group("alt")))
    return found


def kit_images(text):
    """Return (src, alt) for every image a posts file names."""
    found, current = [], None
    for line in text.splitlines():
        image = KIT_IMAGE.match(line)
        if image or line.startswith("#"):
            if current:
                found.append(tuple(current))
            current = [image.group("src"), ""] if image else None
        elif current and line.startswith(ALT_LINE):
            current[1] = line[len(ALT_LINE):].strip()
    if current:
        found.append(tuple(current))
    return found


def unread_lines(text):
    """Return lines that label an image file in a form kit_images does not read."""
    bad = []
    for line in text.splitlines():
        files = IMAGE_FILE.findall(line)
        if files and re.match(r"\W*images?\b[^:]{0,3}:", line, re.IGNORECASE):
            if not KIT_IMAGE.match(line) or len(files) > 1:
                bad.append(line.strip())
    return bad


def failures(label, images):
    return [f"{label}: no alt text that says something for {src or 'an image with no source'}"
            for src, alt in images if says_nothing(src, alt)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--kit", type=Path, help="a LinkedIn posts file")
    args = parser.parse_args(argv)
    groups = [("README.md", readme_images((args.root / "README.md").read_text(encoding="utf-8")))]
    if args.kit:
        posts = args.kit.read_text(encoding="utf-8")
        groups.append((args.kit.name, kit_images(posts)))
    bad = [line for label, images in groups for line in failures(label, images)]
    if args.kit:
        bad += [f"{args.kit.name}: write one image to a line as Image: `path`, not {line}"
                for line in unread_lines(posts)]
    for label, images in groups:
        if not images:  # an empty read would pass without checking anything
            bad.append(f"{label}: no image found")
    print("\n".join(bad) if bad else
          "Every image has alt text: " + ", ".join(f"{len(i)} in {n}" for n, i in groups))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
