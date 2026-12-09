import pymupdf
from chunk_text import create_chunks

pdf = pymupdf.open("sample_contract.pdf")

full_text = ""

for page in pdf:
    text = page.get_text()
    full_text += text

pdf.close()

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20

chunks = create_chunks(
    full_text,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

if __name__ == "__main__":
    for index, chunk in enumerate(chunks):
        print(f"\nCHUNK {index + 1}")
        print(chunk)