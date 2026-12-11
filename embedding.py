
import requests
from config import EMBEDDING_MODEL, OLLAMA_URL

def get_embedding(text, task="search_document"): 

    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={
            "model": EMBEDDING_MODEL,
            "input": task + ": " + text
        },
        timeout=120
    )

    response.raise_for_status()

    embedding = response.json()["embeddings"][0]

    return embedding


if __name__ == "__main__":

    embedding = get_embedding(
        "XYZ Solutions must pay ₹50,000 monthly."
    )

    print("Embedding generated successfully!")
    print("Number of dimensions:", len(embedding))
