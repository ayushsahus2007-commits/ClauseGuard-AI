import requests
from vector_store import search_contract

def ask_llm(prompt):

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.1:8b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["response"]

    except requests.exceptions.RequestException as error:
        return f"API Error: {error}"

    except (ValueError, KeyError):
        return "Error: Invalid response received from Ollama."

def answer_from_context(context, question):

    prompt = f"""
    Answer the question using only the context below.
    Include all important conditions, limitations, and time periods mentioned in the context.

    Context:
    {context}

    Question:
    {question}

    If the answer is not present in the context, say you don't know.
    """

    return ask_llm(prompt)

if __name__ == "__main__":

    question = "What is the penalty if XYZ Solutions pays late?"

    retrieved_chunks = search_contract(question)

    context = "\n".join(retrieved_chunks)

    answer = answer_from_context(context, question)

    print(answer)