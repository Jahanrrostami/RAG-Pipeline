import json
from sentence_transformers import SentenceTransformer

def embed_documents(
    input_path: str = "Chunking/chunked_documents.json",
    output_path: str = "Chunking/embedded_documents.json",
    model_name: str = "all-MiniLM-L6-v2"   # change to "BAAI/bge-small-en-v1.5" for better quality
):
    print(f"Loading model: {model_name}")
    model = SentenceTransformer(model_name)

    print(f"Reading chunks from {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    texts = [chunk["text"] for chunk in chunks]
    print(f"Embedding {len(texts)} chunks...")

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding.tolist()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(chunks)} embedded chunks to {output_path}")
    print(f"Embedding dimension: {len(embeddings[0])}")

if __name__ == "__main__":
    embed_documents()