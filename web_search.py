"""Search independent public sources; never load benchmark answer databases."""
import os
from urllib.parse import urlparse

BLOCK = ("gaia benchmark", "gaia answers", "gaia-benchmark", "/gaia", "gaia_benchmark",
         "assignment-huggingface-agents-course", "agents-course-unit4-scoring")


def allowed_source(url, title=""):
    p = urlparse(url)
    return (p.scheme in ("http", "https") and bool(p.hostname)
            and p.hostname not in ("weel.co.jp", "www.weel.co.jp")
            and not any(s in (url + " " + title).lower() for s in BLOCK))


def web_search(query):
    import requests
    from config import TIMEOUT
    key = os.getenv("TAVILY_API_KEY")
    errors = []
    if key:
        try:
            r = requests.post("https://api.tavily.com/search",
                headers={"Authorization": "Bearer " + key},
                json={"query": query, "max_results": 5, "search_depth": "advanced",
                      "include_answer": False, "exclude_domains": ["weel.co.jp"]},
                timeout=min(TIMEOUT, 25))
            r.raise_for_status()
            found = r.json().get("results", [])
            rows = [f"{x.get('title','')}\n{x['url']}\n{x.get('content','')[:1800]}"
                    for x in found if allowed_source(x["url"], x.get("title",""))]
            if rows:
                return "\n\n".join(rows)
        except Exception as e:
            errors.append(type(e).__name__)
    try:
        from ddgs import DDGS
        found = DDGS(timeout=15).text(query, max_results=6)
        rows = [f"{x.get('title','')}\n{x['href']}\n{x.get('body','')[:1500]}"
                for x in found if allowed_source(x["href"], x.get("title",""))]
        if rows:
            return "\n\n".join(rows)
    except Exception as e:
        errors.append(type(e).__name__)
    raise RuntimeError("No independent web results. " + ", ".join(errors))


def read_webpage(url, query, *, full=False):
    import requests
    from config import TIMEOUT
    if not allowed_source(url):
        raise ValueError("URL is not a suitable independent source.")
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        raise RuntimeError("TAVILY_API_KEY is required for webpage extraction.")
    options = {"urls": [url], "extract_depth": "basic", "timeout": 15}
    if not full:
        options.update(query=query, chunks_per_source=3)
    r = requests.post("https://api.tavily.com/extract",
        headers={"Authorization": "Bearer " + key},
        json=options,
        timeout=min(TIMEOUT, 25))
    r.raise_for_status()
    rows = r.json().get("results", [])
    if not rows:
        raise RuntimeError("No readable content returned for this URL.")
    content = rows[0]["raw_content"]
    if full:
        import re
        lines = [re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
                 for line in content.splitlines() if line.count("|") >= 3]
        if len(lines) >= 3:
            content = "\n".join(lines)
    return f"Source: {url}\n" + content[:14000]
