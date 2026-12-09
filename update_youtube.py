#!/usr/bin/env python3
"""Write the current YouTube subscriber count into the badge on index.md.

shields.io no longer provides YouTube badges, so this runs before each build
(the site rebuilds daily) and replaces the badge with a static one showing the count.

Uses the YouTube Data API if the YOUTUBE_API_KEY secret is set; otherwise reads the
public channel page. If both fail, the badge simply says "subscribe".

Usage: python update_youtube.py   (run before `myst build --html`)
"""

import json
import os
import re
import urllib.request
from pathlib import Path

HANDLE = "@desmondlartey31"
CHANNEL_URL = f"https://www.youtube.com/{HANDLE}/about"
BADGE_PATTERN = re.compile(r"https://img\.shields\.io/(?:badge/YouTube-[^)\s]*|youtube/channel/subscribers/[^)\s]*)")


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "ignore")


def from_api():
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        return None
    data = json.loads(fetch(
        f"https://www.googleapis.com/youtube/v3/channels?part=statistics&forHandle={HANDLE}&key={key}"))
    n = int(data["items"][0]["statistics"]["subscriberCount"])
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def from_page():
    html = fetch(CHANNEL_URL)
    m = re.search(r'"(?:content|simpleText)":"([\d.,]+[KkMm]?) subscribers"', html) \
        or re.search(r"([\d.,]+[KkMm]?) subscribers", html)
    return m.group(1) if m else None


def main():
    count = None
    for source in (from_api, from_page):
        try:
            count = source()
        except Exception as e:  # network or format change: try the next source
            print(f"{source.__name__} failed: {e}")
        if count:
            break

    message = f"{count}%20subscribers" if count else "subscribe"
    badge = f"https://img.shields.io/badge/YouTube-{message}-c4302b?logo=youtube"
    index = Path("index.md")
    text = index.read_text(encoding="utf-8")
    index.write_text(BADGE_PATTERN.sub(badge, text, count=1), encoding="utf-8")
    print(f"YouTube badge: {count or 'subscribe'}")


if __name__ == "__main__":
    main()
