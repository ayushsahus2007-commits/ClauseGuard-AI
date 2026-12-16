import requests
import json
from vector_store import search_contract
from config import LLM_MODEL, OLLAMA_URL

EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "extracted_sentences": {
            "type": "array",
            "items": {"type": "string"}
        },
        "extraction_note": {
            "type": "string"
        }
    },
    "required": [
        "extracted_sentences",
        "extraction_note"
    ]
}

def ask_llm(prompt, output_format=None):

    try:
        payload = {
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0,
                "seed": 42
            }
        }

        if output_format is not None:
            payload["format"] = output_format

        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        print("Model:", data.get("model"))
        print("Done:", data.get("done"))
        print("Done reason:", data.get("done_reason"))
        print("Prompt eval count:", data.get("prompt_eval_count"))

        return data["response"]

    except requests.exceptions.RequestException as error:
        return f"API Error: {error}"

    except (ValueError, KeyError):
        return "Error: Invalid response received from Ollama."

def extract_sentences(context):
    sentences = context.replace("\n", " ").split(". ")

    unique_sentences = []

    for sentence in sentences:
        sentence = sentence.strip()

        if sentence and sentence not in unique_sentences:
            unique_sentences.append(sentence)

    return unique_sentences

def answer_from_context(context, question):
    sentences = extract_sentences(context)

    print("\nPython Extracted Sentences:")
    for sentence in sentences:
        print("-", sentence)
    prompt = f"""
    You are a contract text extractor.

    Given a contract context and a question, extract all sentences
    that could help a reader understand or answer the question.

    Include supporting information such as obligations, amounts,
    deadlines, conditions, and procedures, even when a sentence
    does not directly answer the question.

    Do not exclude a sentence merely because it does not mention
    the exact words used in the question.

    Include supporting information such as obligations, amounts,
    deadlines, conditions, and procedures, even when a sentence
    does not directly answer the question.

    Do not exclude a sentence merely because it does not mention
    the exact words used in the question.

    Do not judge whether the sentences answer the question.
    Do not rewrite, summarize, or invent information.
    Copy the exact sentences from the context.

    If no sentence is topically related, return an empty list.

    Do not rely only on exact word matches.
    Include sentences that express the same concept using
    different words, synonyms, or related contractual terms.
    Consider the meaning of the question, not just its keywords.

    CONTEXT:
    {context}

    QUESTION:
    {question}
    """

    raw_response = ask_llm(
        prompt,
        output_format=EXTRACTION_SCHEMA
    )

    try:
        result = json.loads(raw_response)

        sentences = result["extracted_sentences"]
        note = result["extraction_note"]

        print("Extracted sentences:", sentences)
        print("Extraction note:", note)

        if not sentences:
            return "NOT_FOUND"

        return "EXTRACTED: " + " | ".join(sentences)

    except (ValueError, KeyError, TypeError):
        return "ERROR: Invalid extraction response."

if __name__ == "__main__":

    question = "What is the penalty for late payment?"

    retrieved_chunks, distances = search_contract(
        question,
        user_role="employee"
    )

    context = "\n".join(retrieved_chunks)
    print("\nRetrieved Context:")
    print(context)
    answer = answer_from_context(context, question)

    print("Retrieved distances:", distances)
    print("\nAnswer:")
    print(answer)