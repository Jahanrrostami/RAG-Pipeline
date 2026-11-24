import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from urllib.parse import urlparse

def load_webpage(url: str, timeout: int = 15) -> Dict:
    """
    Fetch a single web page and extract its main text.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; RAG-Loader/1.0)"
    }

    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove script, style, nav, footer, etc.
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()

    # Get text
    text = soup.get_text(separator="\n", strip=True)

    # Basic cleanup: collapse excessive blank lines
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    clean_text = "\n".join(lines)

    # Extract title if available
    title = soup.title.string.strip() if soup.title and soup.title.string else urlparse(url).path

    return {
        "text": clean_text,
        "metadata": {
            "source": url,
            "title": title,
            "file_type": "webpage"
        }
    }

def load_webpages(urls: List[str]) -> List[Dict]:
    """
    Load multiple web pages.
    """
    documents = []
    for url in urls:
        try:
            doc = load_webpage(url)
            if doc["text"]:
                documents.append(doc)
                print(f"Loaded: {url} ({len(doc['text'])} chars)")
            else:
                print(f"Empty content: {url}")
        except Exception as e:
            print(f"Failed to load {url}: {e}")
    return documents