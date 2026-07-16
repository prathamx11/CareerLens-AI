def create_chunks(
    pages_data: list,
    chunk_size: int = 500,
    chunk_overlap: int = 100
):
    if chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    chunks = []

    for page_data in pages_data:
                                     #Read the page information one at a time
        text = page_data["text"]  
        source = page_data["source"]
        page_number = page_data["page"]

        start = 0
        chunk_number = 1

        while start < len(text):

            end = start + chunk_size

            chunk_text = text[start:end].strip()

            if chunk_text:

                chunks.append(
                    {
                        "text": chunk_text,
                        "source": source,
                        "page": page_number,
                        "chunk": chunk_number
                    }
                )

                chunk_number += 1

            start += chunk_size - chunk_overlap

    return chunks