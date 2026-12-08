
import json
import re

from vector_store import search_contract
from main import answer_from_context


# Evaluation counters
total_clause_checks = 0
successful_retrievals = 0

total_factual_checks = 0
correct_factual_answers = 0

total_category_checks = 0
correct_categories = 0

category_results = {
    "ANSWER": {"correct": 0, "total": 0},
    "PARTIAL": {"correct": 0, "total": 0},
    "NOT_FOUND": {"correct": 0, "total": 0}
}


# Load test dataset
with open("retrieval_tests.json", "r") as file:
    test_cases = json.load(file)


# Run evaluation
for test in test_cases:

    question = test["question"]
    expected_clause = test["expected_clause"]
    expected_category = test["expected_category"]
    answerable = test["answerable"]
    expected_keywords = test.get("expected_keywords", [])

    print("\n" + "=" * 50)
    print("Question:", question)
    print("Expected category:", expected_category)
    print("Expected clause:", expected_clause)

    # Retrieve relevant chunks
    retrieved_chunks = search_contract(question)
    context = "\n".join(retrieved_chunks)

    # Generate LLM answer
    answer = answer_from_context(context, question)

    print("LLM Answer:", answer)

    answer_upper = answer.strip().upper()

    # --------------------------------
    # 1. Category evaluation
    # --------------------------------

    predicted_category = None

    for category in ["ANSWER", "PARTIAL", "NOT_FOUND"]:

        if re.search(
            r"\b" + category + r"\b",
            answer_upper
        ):
            predicted_category = category
            break

    total_category_checks += 1
    category_results[expected_category]["total"] += 1

    if predicted_category == expected_category:

        correct_categories += 1
        category_results[expected_category]["correct"] += 1

        print("Category evaluation: Correct")

    else:

        print("Category evaluation: Incorrect")
        print("Predicted category:", predicted_category)


    # --------------------------------
    # 2. Factual answer evaluation
    # --------------------------------

    if expected_category == "ANSWER":

        total_factual_checks += 1

        answer_lower = answer.lower()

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


    # --------------------------------
    # 3. Retrieval evaluation
    # --------------------------------

    print("\nRetrieved chunks:")

    for chunk in retrieved_chunks:
        print("-", chunk)

    if expected_clause is not None:

        combined_text = " ".join(retrieved_chunks)

        clause_found = (
            expected_clause.lower() in combined_text.lower()
        )

        total_clause_checks += 1

        if clause_found:
            successful_retrievals += 1

        print("Expected clause found:", clause_found)


# --------------------------------
# Final evaluation summary
# --------------------------------

print("\n" + "=" * 50)
print("EVALUATION SUMMARY")
print("=" * 50)

print("Total questions:", len(test_cases))


print("\n--- Retrieval ---")

print("Total clause checks:", total_clause_checks)
print("Successful retrievals:", successful_retrievals)

if total_clause_checks > 0:

    retrieval_rate = (
        successful_retrievals / total_clause_checks
    ) * 100

    print(f"Expected clause hit rate: {retrieval_rate:.2f}%")


print("\n--- Factual Accuracy ---")

print("Correct factual answers:", correct_factual_answers)
print("Total factual checks:", total_factual_checks)

if total_factual_checks > 0:

    factual_rate = (
        correct_factual_answers / total_factual_checks
    ) * 100

    print(f"Factual answer accuracy: {factual_rate:.2f}%")


print("\n--- Category Accuracy ---")

print("Correct categories:", correct_categories)
print("Total category checks:", total_category_checks)

if total_category_checks > 0:

    category_rate = (
        correct_categories / total_category_checks
    ) * 100

    print(f"Category accuracy: {category_rate:.2f}%")


print("\n--- Category-wise Results ---")

for category, result in category_results.items():

    correct = result["correct"]
    total = result["total"]

    if total > 0:

        rate = (correct / total) * 100

        print(
            f"{category}: {correct}/{total} ({rate:.2f}%)"
        )
