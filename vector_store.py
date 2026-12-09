from embedding import get_embedding
from read_pdf import chunks
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    name="contracts",
    metadata={"hnsw:space": "l2"}
)

def store_chunks():
    existing_ids = collection.get()["ids"]

    if existing_ids:
        collection.delete(ids=existing_ids)

    for index, chunk in enumerate(chunks):

        embedding = get_embedding(chunk)

        collection.upsert(
            ids=[f"contract_chunk_{index}"],
            documents=[chunk],
            embeddings=[embedding]
        )

    print("All contract chunks stored successfully!")


def search_contract(question, n_results=2):

    query_embedding = get_embedding(
        question,
        task="search_query"
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    retrieved_chunks = results["documents"][0]
    retrieved_distances = results["distances"][0]

    return retrieved_chunks, retrieved_distances

if __name__ == "__main__":

    store_chunks()

    question = "How much does XYZ Solutions need to pay?"

    retrieved_chunks = search_contract(question)

    for chunk in retrieved_chunks:
        print("Retrieved:", chunk)

    print("Total records:", collection.count())