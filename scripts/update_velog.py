"""Write the latest velog posts into README.md between the velog markers."""

import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = "https://v2.velog.io/rss/albe_lang"
README = Path(__file__).resolve().parent.parent / "README.md"
LIMIT = 5


def fetch_posts():
    req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        root = ET.fromstring(res.read())
    posts = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip().replace("|", "\\|")
        link = (item.findtext("link") or "").strip()
        date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d")
        if title and link:
            posts.append(f"- [{title}]({link}) — {date}")
    return posts[:LIMIT]


def main():
    posts = fetch_posts()
    if not posts:
        return
    text = README.read_text(encoding="utf-8")
    block = "<!-- velog starts -->\n" + "\n".join(posts) + "\n<!-- velog ends -->"
    new = re.sub(r"<!-- velog starts -->.*?<!-- velog ends -->", block, text, flags=re.S)
    if new != text:
        README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
