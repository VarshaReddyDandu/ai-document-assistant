from pypdf import PdfReader


def load_pdfs(uploaded_files):
    pages = []

    for file in uploaded_files:
        reader = PdfReader(file)

        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text()
            if text and text.strip():
                pages.append(
                    {
                        "source": file.name,
                        "page": page_num,
                        "text": text.strip(),
                    }
                )

    return pages