import json
from typing import List, Dict

def clean_text(text: str) -> str:
    """Light cleaning of extracted text."""
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)

def recursive_chunk(text: str, chunk_size: int = 900, overlap: int = 150) -> List[str]:
    """Split text into overlapping chunks, preferring natural break points."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = start + chunk_size

        if end < text_len:
            # Prefer paragraph, then sentence, then space
            break_point = text.rfind("\n\n", start, end)
            if break_point == -1:
                break_point = text.rfind(". ", start, end)
            if break_point == -1:
                break_point = text.rfind(" ", start, end)
            if break_point != -1 and break_point > start + chunk_size // 2:
                end = break_point + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - overlap
        if start >= text_len:
            break

    return chunks

def process_documents(
    input_path: str = "loaded_documents.json",
    output_path: str = "chunked_documents.json",
    chunk_size: int = 900,
    overlap: int = 150
):
    with open(input_path, "r", encoding="utf-8") as f:
        documents = json.load(f)

    all_chunks = []

    for doc in documents:
        cleaned = clean_text(doc["text"])
        chunks = recursive_chunk(cleaned, chunk_size=chunk_size, overlap=overlap)

        for i, chunk_text in enumerate(chunks):
            all_chunks.append({
                "text": chunk_text,
                "metadata": {
                    **doc["metadata"],
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
            })

        title = doc["metadata"].get("title", "Untitled")
        print(f"{title}: {len(chunks)} chunks")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(all_chunks)} chunks to {output_path}")

if __name__ == "__main__":
    process_documents()