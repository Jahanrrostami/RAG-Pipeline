import json
import chromadb

def build_vector_store(embedded_path: str = "Chunking/embedded_documents.json"):
    print("Loading embedded documents...")
    with open(embedded_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    client = chromadb.PersistentClient(path="./chroma_db")

    # Create or get collection
    collection = client.get_or_create_collection(
        name="rag_collection",
        metadata={"hnsw:space": "cosine"}
    )

    # Prepare data
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    documents = [chunk["text"] for chunk in chunks]
    embeddings = [chunk["embedding"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    # Add to collection only if empty
    if collection.count() == 0:
        print(f"Adding {len(chunks)} chunks to Chroma...")
        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )
    else:
        print(f"Collection already has {collection.count()} items. Skipping add.")

    return collection

def query(collection, question: str, n_results: int = 4):
    results = collection.query(
        query_texts=[question],
        n_results=n_results
    )
    return results

if __name__ == "__main__":
    collection = build_vector_store()

    # Test query
    question = "What is retrieval-augmented generation?"
    print(f"\nQuery: {question}\n")
    results = query(collection, question)

    print(f"Found {len(results['documents'][0])} results:\n")
    for i, (doc, meta) in enumerate(zip(results["documents"][0], results["metadatas"][0])):
        print(f"--- Result {i+1} ---")
        print(f"Source: {meta.get('title', 'Unknown')}")
        print(f"Chunk: {doc[:400]}...\n")