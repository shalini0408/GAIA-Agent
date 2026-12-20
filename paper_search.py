"""Crossref publication metadata and arXiv abstracts, independent of benchmark solutions."""
import re
import xml.etree.ElementTree as ET


def paper_search(query):
    import requests
    from config import TIMEOUT
    timeout = min(TIMEOUT, 20)
    results = []
    try:
        r = requests.get("https://api.crossref.org/works",
                         params={"query.bibliographic": query, "rows": 5},
                         timeout=timeout)
        r.raise_for_status()
        for x in r.json()["message"]["items"]:
            title = " ".join(x.get("title", []))
            authors = ", ".join(a.get("family", "") for a in x.get("author", [])[:6])
            abstract = re.sub("<[^>]+>", " ", x.get("abstract", ""))
            results.append(f"{title} | authors: {authors}\n{x.get('URL','')}\n{abstract[:1400]}")
    except Exception as e:
        results.append(f"Crossref unavailable: {type(e).__name__}")
    try:
        r = requests.get("https://export.arxiv.org/api/query",
                         params={"search_query": "all:" + '"' + query.replace('"', '') + '"',
                                 "max_results": 4}, timeout=timeout)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for x in root.findall("a:entry", ns):
            results.append("\n".join(x.findtext(f"a:{k}", "", ns).strip()[:1600]
                                     for k in ("title", "id", "summary")))
    except Exception as e:
        results.append(f"arXiv unavailable: {type(e).__name__}")
    if not results:
        raise RuntimeError("No papers found.")
    return "\n\n".join(results)
