"""
Clean Document Loader for RAG – Web Pages
Paste URLs and get clean extracted text + metadata.
"""

import sys
from typing import List, Dict
import trafilatura
import requests
from urllib.parse import urlparse

def extract_with_trafilatura(url: str) -> Dict:
    """Best-quality extraction using trafilatura."""
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return None

        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=True,
            include_links=False,
            favor_precision=True,
        )

        if not text or len(text.strip()) < 50:
            return None

        # Try to get title
        metadata = trafilatura.extract_metadata(downloaded)
        title = metadata.title if metadata and metadata.title else urlparse(url).path

        return {
            "text": text.strip(),
            "metadata": {
                "source": url,
                "title": title,
                "file_type": "webpage",
                "extractor": "trafilatura"
            }
        }
    except Exception as e:
        print(f"  Error with trafilatura: {e}")
        return None

def extract_with_beautifulsoup(url: str) -> Dict:
    """Fallback extractor."""
    try:
        from bs4 import BeautifulSoup
        headers = {"User-Agent": "Mozilla/5.0 (compatible; RAG-Loader/1.0)"}
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_text = "\n".join(lines)

        title = soup.title.string.strip() if soup.title and soup.title.string else url

        return {
            "text": clean_text,
            "metadata": {
                "source": url,
                "title": title,
                "file_type": "webpage",
                "extractor": "beautifulsoup"
            }
        }
    except Exception as e:
        print(f"  Fallback also failed: {e}")
        return None

def load_url(url: str) -> Dict:
    """Try trafilatura first, fall back to BeautifulSoup."""
    print(f"\nLoading: {url}")
    doc = extract_with_trafilatura(url)
    if doc:
        print(f"  ✓ trafilatura ({len(doc['text'])} chars)")
        return doc

    print("  → falling back to BeautifulSoup...")
    doc = extract_with_beautifulsoup(url)
    if doc:
        print(f"  ✓ BeautifulSoup ({len(doc['text'])} chars)")
    return doc

def main():
    print("=" * 60)
    print("  RAG Document Loader – Web Pages")
    print("=" * 60)
    print("Paste one or more URLs (one per line).")
    print("Press Enter on an empty line when finished.\n")

    urls = []
    while True:
        try:
            line = input("URL: ").strip()
        except EOFError:
            break
        if not line:
            break
        if line.startswith("http://") or line.startswith("https://"):
            urls.append(line)
        else:
            print("  (skipped – must start with http:// or https://)")

    if not urls:
        print("\nNo valid URLs provided. Exiting.")
        return

    print(f"\nLoading {len(urls)} page(s)...\n")
    documents = []
    for url in urls:
        doc = load_url(url)
        if doc and doc["text"]:
            documents.append(doc)
        else:
            print(f"  ✗ Failed to extract content from {url}")

    print("\n" + "=" * 60)
    print(f"Successfully loaded {len(documents)} document(s)")
    print("=" * 60)

    for i, doc in enumerate(documents, 1):
        print(f"\n[{i}] {doc['metadata']['title']}")
        print(f"    Source: {doc['metadata']['source']}")
        print(f"    Extractor: {doc['metadata']['extractor']}")
        print(f"    Length: {len(doc['text'])} characters")
        print(f"    Preview:\n{doc['text'][:400]}...")
        print("-" * 40)

    # Optional: save to a simple JSON for the next pipeline stage
    if documents:
        import json
        out_path = "/workspace/artifacts/loaded_documents.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(documents, f, indent=2, ensure_ascii=False)
        print(f"\nSaved all documents to: {out_path}")
        print("You can use this file in the next step (chunking).")

if __name__ == "__main__":
    main()
