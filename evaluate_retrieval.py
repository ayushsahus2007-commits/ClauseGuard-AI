import re
import json
from vector_store import search_contract
from main import answer_from_context

total_clause_checks = 0
successful_retrievals = 0
correct_behaviour = 0
total_factual_checks = 0
correct_factual_answers = 0
total_answerable = 0
total_unanswerable = 0

with open("retrieval_tests.json", "r") as file:
    test_cases = json.load(file)

for test in test_cases:

    question = test["question"]
    expected_clause = test["expected_clause"]
    answerable = test["answerable"]
    expected_keywords = test.get("expected_keywords", [])

    print("Answerable:", answerable)

    if answerable:
        total_answerable += 1
    else:
        total_unanswerable += 1

    print("\nQuestion:", question)
    print("Expected clause:", expected_clause)

    retrieved_chunks = search_contract(question)
    context = "\n".join(retrieved_chunks)

    answer = answer_from_context(context, question)
    print("LLM Answer:", answer)

    answer_lower = answer.lower()

    # Factual answer evaluation
    if answerable:
        total_factual_checks += 1

        if len(expected_keywords) == 0:
            print("WARNING: Answerable question has no expected_keywords.")
            keywords_found = False
        else:
            keywords_found = all(
                re.search(
                    r"(?<!\w)" + re.escape(keyword.lower()) + r"(?!\w)",
                    answer_lower
                )
                for keyword in expected_keywords
            )

        if keywords_found:
            correct_factual_answers += 1
            print("Factual answer: Correct")
        else:
            print("Factual answer: Incorrect")

    # Refusal evaluation
    refused = any(
        phrase in answer_lower
        for phrase in ["i don't know", "don't know", "do not know"]
    )

    print("LLM refused:", refused)

    if answerable and not refused:
        correct_behaviour += 1
    elif not answerable and refused:
        correct_behaviour += 1

    print("Retrieved chunks:")

    for chunk in retrieved_chunks:
        print("-", chunk)

    # Retrieval evaluation
    if expected_clause is not None:
        combined_text = " ".join(retrieved_chunks)

        clause_found = (
            expected_clause.lower() in combined_text.lower()
        )

        total_clause_checks += 1

        if clause_found:
            successful_retrievals += 1

        print("Expected clause found:", clause_found)


print("\n--- Evaluation Summary ---")

print("Total clause checks:", total_clause_checks)
print("Answerable questions:", total_answerable)
print("Unanswerable questions:", total_unanswerable)
print("Successful retrievals:", successful_retrievals)

print("Correct LLM behaviours:", correct_behaviour)
print("Total questions:", len(test_cases))

print("Correct factual answers:", correct_factual_answers)
print("Total factual checks:", total_factual_checks)

if total_factual_checks > 0:
    factual_rate = (
        correct_factual_answers / total_factual_checks
    ) * 100

    print(f"Factual answer accuracy: {factual_rate:.2f}%")

behaviour_rate = (
    correct_behaviour / len(test_cases)
) * 100

print(f"Answerability handling rate: {behaviour_rate:.2f}%")

if total_clause_checks > 0:
    retrieval_rate = (
        successful_retrievals / total_clause_checks
    ) * 100

    print(f"Expected clause hit rate: {retrieval_rate:.2f}%")
