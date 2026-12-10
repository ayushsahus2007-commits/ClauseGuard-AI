
from chunk_text import create_chunks

with open("legal_contract.txt", "r") as file:
    full_text = file.read()

ACCESS_LEVEL = "legal"
DEPARTMENT = "legal"

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20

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
