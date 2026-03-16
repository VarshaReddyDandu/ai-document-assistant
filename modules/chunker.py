def chunk_pages(pages, chunk_size=800, overlap=200):

    chunks = []

    for page in pages:

        text = page["text"]
        source = page["source"]
        page_num = page["page"]

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk_text = text[start:end]

            chunks.append({
                "text": chunk_text,
                "source": source,
                "page": page_num
            })

            start += chunk_size - overlap

    return chunks