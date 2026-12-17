
def create_chunks(text, chunk_size=100, overlap=20):

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks

def merge_chunks(chunks, overlap=20):

    if not chunks:
        return ""

    merged_text = chunks[0]

    for chunk in chunks[1:]:
        words = chunk.split()
        merged_text += " " + " ".join(words[overlap:])

    return merged_text

if __name__ == "__main__":
    sample_chunks = create_chunks(
        "ClauseGuard AI is learning how to split documents into smaller chunks for reliable retrieval and accurate contract analysis.",
        10,
        3
    )

    print("Original chunks:")
    for chunk in sample_chunks:
        print(chunk)

    merged_text = merge_chunks(sample_chunks, overlap=3)

    print("\nMerged text:")
    print(merged_text)