import os
from html import escape
from pathlib import Path
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup


if os.environ.get("LOCAL_MACHINE") == "LOCAL_MACHINE":
    proxy = "http://127.0.0.1:54089"
    os.environ["http_proxy"] = proxy
    os.environ["HTTP_PROXY"] = proxy
    os.environ["https_proxy"] = proxy
    os.environ["HTTPS_PROXY"] = proxy


def fetch_recent_blog():
    response = httpx.get("https://ismy.wang", verify=False, follow_redirects=True)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, features="html.parser")

    entries = []
    for post in soup.select(".post-list li", limit=8):
        link = escape(urljoin(str(response.url), post.a["href"].strip()))
        title = escape(post.a.get_text(strip=True))
        date = post.select_one(".post-list-meta").get_text(strip=True)
        entries.append(f'- <a href="{link}">{title}</a> · {date}')

    if not entries:
        raise RuntimeError("No blog posts found")
    return "\n".join(entries)


if __name__ == "__main__":
    template = Path("template.md").read_text(encoding="utf-8")
    readme_path = Path("README.md")
    readme = template.replace("${recent_blogs}", fetch_recent_blog())
    if readme != readme_path.read_text(encoding="utf-8"):
        readme_path.write_text(readme, encoding="utf-8")
