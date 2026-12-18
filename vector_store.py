from embedding import get_embedding
from read_pdf import chunks, chunk_metadata
from config import TOP_K, CHUNK_OVERLAP
from chunk_text import merge_chunks
import chromadb
from read_legal_document import (
    chunks as legal_chunks,
    chunk_metadata as legal_chunk_metadata
)

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    name="contracts",
    metadata={"hnsw:space": "l2"}
)

def merge_retrieved_records(records):

    if not records:
        return []

    groups = []
    current_group = [records[0]]

    for record in records[1:]:

        previous = current_group[-1]

        same_document = (
            record["document_id"] == previous["document_id"]
        )

        consecutive = (
            record["chunk_index"] == previous["chunk_index"] + 1
        )

        if same_document and consecutive:
            current_group.append(record)

        else:
            groups.append(current_group)
            current_group = [record]

    groups.append(current_group)

    merged_records = []

    for group in groups:

        merged_text = merge_chunks(
            [record["text"] for record in group],
            overlap=CHUNK_OVERLAP
        )

        merged_records.append({
            "text": merged_text,
            "document_id": group[0]["document_id"],
            "chunk_indices": [
                record["chunk_index"] for record in group
            ],
            "distances": [
                record["distance"] for record in group
            ]
        })

    return merged_records


def store_chunks():
    existing_ids = collection.get()["ids"]

    if existing_ids:
        collection.delete(ids=existing_ids)

    all_chunks = chunks + legal_chunks
    all_metadata = chunk_metadata + legal_chunk_metadata

    for index, metadata in enumerate(all_metadata):
        metadata["chunk_index"] = index

        if index < len(chunks):
            metadata["document_id"] = "public_contract"
        else:
            metadata["document_id"] = "legal_contract"

    for index, chunk in enumerate(all_chunks):

        embedding = get_embedding(chunk)

        collection.upsert(
            ids=[f"contract_chunk_{index}"],
            documents=[chunk],
            embeddings=[embedding],
            metadatas=[all_metadata[index]]
        )

    print("All contract chunks stored successfully!")


def search_contract(question, user_role, n_results=TOP_K):

    if user_role == "employee":
        access_filter = {
            "access_level": "public"
        }

    elif user_role == "legal_counsel":
        access_filter = {
            "$or": [
                {"access_level": "public"},
                {"access_level": "legal"}
            ]
        }

    else:
        raise ValueError("Invalid user role")

    query_embedding = get_embedding(
        question,
        task="search_query"
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=access_filter
    )

    
    retrieved_chunks = results["documents"][0]
    retrieved_distances = results["distances"][0]
    retrieved_metadata = results["metadatas"][0]

    retrieved_records = []

    for index in range(len(retrieved_chunks)):
        retrieved_records.append({
            "text": retrieved_chunks[index],
            "distance": retrieved_distances[index],
            "document_id": retrieved_metadata[index]["document_id"],
            "chunk_index": retrieved_metadata[index]["chunk_index"]
        })

    retrieved_records.sort(
        key=lambda record: (
            record["document_id"],
            record["chunk_index"]
        )
    )

    print("\nRetrieved records:")

    for record in retrieved_records:
        print({
            "document_id": record["document_id"],
            "chunk_index": record["chunk_index"],
            "distance": record["distance"]
        })

    retrieved_chunks = [
        record["text"] for record in retrieved_records
    ]

    retrieved_distances = [
        record["distance"] for record in retrieved_records
    ]

    return retrieved_chunks, retrieved_distances


if __name__ == "__main__":

    store_chunks()

    question = "What is the maximum liability limit?"

    retrieved_chunks, retrieved_distances = search_contract(
        question,
        user_role="legal_counsel"
    )

    for chunk in retrieved_chunks:
        print("Retrieved:", chunk)

    print("Total records:", collection.count())

    stored_data = collection.get()

    print("\nStored metadata:")

    for metadata in stored_data["metadatas"]:
        print(metadata)
