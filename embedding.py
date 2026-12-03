
import requests


def get_embedding(text, task="search_document"): 

    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "nomic-embed-text",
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
