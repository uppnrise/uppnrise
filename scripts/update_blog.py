"""Replace the BLOG-POSTS block in README.md with the latest posts from the blog's Atom feed."""
import re
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://bnacar.dev/feed.xml"
LIMIT = 5
NS = {"a": "http://www.w3.org/2005/Atom"}

with urllib.request.urlopen(FEED, timeout=30) as resp:
    root = ET.fromstring(resp.read())

lines = []
for entry in root.findall("a:entry", NS)[:LIMIT]:
    title = " ".join(entry.findtext("a:title", "", NS).split())
    link = entry.find("a:link[@rel='alternate']", NS).get("href")
    date = entry.findtext("a:published", "", NS)[:10]
    lines.append(f"- [{title}]({link}) · {date}")

if not lines:
    raise SystemExit("feed returned no entries; leaving README untouched")

block = "<!-- BLOG-POSTS:START -->\n" + "\n".join(lines) + "\n<!-- BLOG-POSTS:END -->"
text = open("README.md", encoding="utf-8").read()
new, n = re.subn(r"<!-- BLOG-POSTS:START -->.*?<!-- BLOG-POSTS:END -->", lambda _: block, text, flags=re.S)
if n != 1:
    raise SystemExit("BLOG-POSTS markers not found exactly once")
open("README.md", "w", encoding="utf-8").write(new)
