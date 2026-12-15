import requests
from vector_store import search_contract
from config import LLM_MODEL, OLLAMA_URL

def ask_llm(prompt):

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": LLM_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "seed": 42
                }
            },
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

def answer_from_context(context, question):

    prompt = f"""
    You are a careful contract analysis assistant.

    Your task is to answer the user's question using ONLY
    the information present in the provided contract context.

    You must choose exactly one of these three categories:

    CATEGORY 1: ANSWER

    Use ANSWER only when the context directly provides
    the specific information requested by the user.

    Example:
    Question: How many days of notice are required?
    Context: Either party may terminate with 60 days written notice.
    Response:
    ANSWER: Either party may terminate with 60 days written notice.

    CATEGORY 2: PARTIAL

    Use PARTIAL only when the context provides information
    directly related to the specific subject asked about
    and that information answers at least one part of the
    question, while another requested part remains unanswered.

    Do not use information from a different contract topic
    to justify PARTIAL.

    Include the available relevant information and clearly
    identify what is not specified.

    Example 1:
    Question: What is the penalty for late payment?
    Context: XYZ Solutions must pay INR 50,000 per month.
    Response:
    PARTIAL: XYZ Solutions must pay INR 50,000 per month.
    However, no late payment penalty is specified.

    Example 2:
    Question: What happens if confidentiality is breached?
    Context: Both parties must protect confidential information.
    Response:
    PARTIAL: Both parties must protect confidential information.
    However, the consequences of a breach are not specified.

    Example 3:
    Question: What is the penalty for terminating without notice?
    Context: Either party may terminate with 60 days written notice.
    Response:
    PARTIAL: Either party must provide 60 days written notice.
    However, no penalty for terminating without notice is specified.

    CATEGORY 3: NOT_FOUND

    Use NOT_FOUND when the context contains no relevant information
    that helps answer the specific question.

    Example:
    Question: What is the contract's liability limit?
    Context: Payment, renewal and termination clauses only.
    Response:
    NOT_FOUND

    IMPORTANT DECISION RULES:

    1. First identify exactly what information the question requests.

    2. Check whether that specific information is present
       in the context.

    3. If the requested information is directly present,
       choose ANSWER.

    4. Choose PARTIAL only when information about the same
       subject directly answers at least one part of the
       question, but another requested part is missing.

       Information about unrelated subjects must never
       justify PARTIAL.

    5. If neither the requested information nor relevant
       related information is present, choose NOT_FOUND.

    6. Do not confuse a related clause with an answer to
       the actual question.

    7. A payment amount does not establish a late payment penalty.

    8. A confidentiality obligation does not establish the
       consequences of breaching confidentiality.

    9. A notice requirement does not establish a penalty
       for failing to provide notice.

    10. If a question asks about a penalty for violating a
    contract requirement, and the context contains that
    requirement but does not specify the penalty, choose PARTIAL.

    11. Do not choose NOT_FOUND when relevant information
    about the underlying requirement is available.

    12. Never invent facts, penalties, consequences or conditions.

    13. Preserve exact amounts, numbers and time periods.

    
    14. Your response MUST begin with exactly one of these labels:
        ANSWER:
        PARTIAL:
        NOT_FOUND

    15. Select only ONE category for the entire response.
        Never include another category label anywhere in the response.

    16. For ANSWER, provide only the directly supported answer.

    17. For PARTIAL, provide the relevant available information
        and clearly state what is missing.

    18. For NOT_FOUND, output only:
        NOT_FOUND

    19. Never combine ANSWER and PARTIAL in the same response.
        Never provide multiple alternative classifications.

    
    20. If the context directly answers what the question asks,
        choose ANSWER. Do not demand additional details
        that the question did not request.

    21. A response is PARTIAL only when at least one
        requested piece of information is genuinely missing.

    22. Do not downgrade an answer to PARTIAL because
        the model thinks more detail would be useful.

    23. For questions containing multiple parts:
        - Choose ANSWER if every requested part is answered.
        - Choose PARTIAL if at least one requested part is
          answered and another requested part is missing.
        - Choose NOT_FOUND if no requested part can be answered
          and no relevant information is available.

    24. For confidentiality questions:
        - If asked what the parties must do, state all applicable
          obligations present in the context.
        - If asked whether unauthorized disclosure is allowed,
          clearly state that it is prohibited.
        - If asked whether unrelated use is allowed, clearly state
          that confidential information may only be used for
          purposes related to the agreement.
        - These questions are ANSWER when the relevant
          obligations are present.
        - Do not discuss breach consequences unless asked.

    25. For termination questions:
        - If the context says either party may terminate by giving
          60 days written notice, this directly answers a question
          asking whether either party can terminate the agreement
          or what notice is required.
        - Do not demand additional wording about "early termination"
          when the termination clause already answers the question.
        - If asked about a penalty for terminating without notice,
          choose PARTIAL when the notice requirement exists but
          the penalty is missing.

    26. For renewal questions:
        - "After the initial term" specifies when renewal happens.
        - "For another 12 months" specifies the renewal duration.
        - If the question asks only for duration, answer with
          the renewal duration.
        - If it asks both when renewal happens and how long it
          lasts, use both pieces of information.
        - Do not require an exact calendar date when the context
          specifies renewal after the initial term.

    27. For damages and liability questions:
        - Monthly payment obligations are unrelated to maximum
          damages or liability limits.
        - Do not use payment amounts as partial answers to
          damages or liability questions.
        - If no relevant damages or liability information exists,
          choose NOT_FOUND.
        
    28. Final category decision:
        - Classify only the information explicitly requested
        by the question.
        - Do not mark an answer PARTIAL because additional
        details, explanations, or conditions are absent
        unless those details were requested.
        - Never use unrelated information from the context
        to justify a PARTIAL answer.
        - If no relevant information answers any part of
        the question, choose NOT_FOUND.


    Context:
    {context}

    Question:
    {question}

    Response:
    """

    return ask_llm(prompt)

if __name__ == "__main__":

    question = "How much does XYZ Solutions need to pay?"

    retrieved_chunks, distances = search_contract(
        question,
        user_role="employee"
    )

    context = "\n".join(retrieved_chunks)

    answer = answer_from_context(context, question)

    print("Retrieved distances:", distances)
    print("\nAnswer:")
    print(answer)