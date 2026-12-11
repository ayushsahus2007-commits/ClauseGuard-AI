import pymupdf
from config import CHUNK_SIZE, CHUNK_OVERLAP
from chunk_text import create_chunks

pdf = pymupdf.open("sample_contract.pdf")

full_text = ""

for page in pdf:
    text = page.get_text()
    full_text += text

pdf.close()

ACCESS_LEVEL = "public"
DEPARTMENT = "general"

chunks = create_chunks(
    full_text,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

chunk_metadata = []

for index in range(len(chunks)):
    chunk_metadata.append({
        "access_level": ACCESS_LEVEL,
        "department": DEPARTMENT
    })
if __name__ == "__main__":
    for index, chunk in enumerate(chunks):
        print(f"\nCHUNK {index + 1}")
        print(chunk)