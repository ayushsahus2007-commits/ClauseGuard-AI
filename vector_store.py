from embedding import get_embedding
from read_pdf import chunks
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    name="contracts",
    metadata={"hnsw:space": "l2"}
)

def store_chunks():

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

    print("Distances:", retrieved_distances)
    return retrieved_chunks

if __name__ == "__main__":

    store_chunks()

    question = "What is the penalty for terminating the agreement without notice?"

    retrieved_chunks = search_contract(question)

    for chunk in retrieved_chunks:
        print("Retrieved:", chunk)

    print("Total records:", collection.count())