#!/usr/bin/env python3
"""Add a live visitor counter to the footer of every page after the MyST build.

The counter image is added in the visitor's browser (not at build time), so each
page visit is counted. Counts are kept by https://hits.sh.

Usage: python inject_visitors.py   (run after `myst build --html`)
"""

from pathlib import Path

COUNTER_URL = (
    "https://hits.sh/desmond-lartey.github.io/Portfolio-Website.svg"
    "?label=visitors&color=blue&labelColor=gray"
)
STATS_URL = "https://hits.sh/desmond-lartey.github.io/Portfolio-Website/"

SNIPPET = """
<script>
(function () {
  var box = document.createElement('div');
  box.id = 'visitor-counter';
  box.style.cssText = 'text-align:center;padding-top:1rem;';
  var img = document.createElement('img');
  img.src = '%s';
  img.alt = 'Visitors';
  img.style.cssText = 'display:inline-block;height:20px;';
  var link = document.createElement('a');
  link.href = '%s';
  link.target = '_blank';
  link.rel = 'noopener';
  link.appendChild(img);
  box.appendChild(link);

  function place() {
    if (document.getElementById('visitor-counter')) return;
    var footer = document.querySelector('.article.footer.article-grid');
    if (footer) footer.appendChild(box);
  }
  // The page is re-rendered when navigating, so put the counter back when needed.
  // The same <img> is reused, so a visit is only counted once per page load.
  window.addEventListener('load', place);
  new MutationObserver(place).observe(document.documentElement, { childList: true, subtree: true });
})();
</script>
""" % (COUNTER_URL, STATS_URL)


def main():
    build_dir = Path("_build/html")
    pages = list(build_dir.rglob("*.html"))
    count = 0
    for page in pages:
        content = page.read_text(encoding="utf-8")
        if "visitor-counter" in content or "</body>" not in content:
            continue
        page.write_text(content.replace("</body>", SNIPPET + "\n</body>"), encoding="utf-8")
        count += 1
    print(f"Visitor counter added to {count} pages")


if __name__ == "__main__":
    main()
